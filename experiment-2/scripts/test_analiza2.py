"""Teste pentru regulile de decizie ale experimentului 2 (PROTOCOL 8, 9.4), pe date sintetice.

Ruleaza (din radacina repo-ului): python -m unittest discover -s experiment-2/scripts -p "test_*.py"
"""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analiza2 as A  # noqa: E402

CELULE = A.CELULE
IT = 2000          # mai putine iteratii in teste; regulile sunt aceleasi


def ag_sintetic(reusite: dict, timp: dict | None = None, continut: dict | None = None,
                n_sarcini: int = 25, rep: int = 3) -> dict:
    """reusite[(m,h)] = functie(i) -> reusite din `rep`; continut implicit = reusite; timp = secunde pe rulare."""
    timp = timp or {c: 10.0 for c in CELULE}
    continut = continut or reusite
    return {f"S{i:02d}": {c: [rep, reusite[c](i), continut[c](i), rep * timp[c]] for c in CELULE}
            for i in range(n_sarcini)}


def toate(f):
    return {c: f for c in CELULE}


def verdicte(ag: dict) -> dict:
    st = A.statistici(ag, sorted(ag))
    m = A.masuri(st)
    bs = A.bootstrap(ag, IT)
    out = {k: A.verdict_diferenta(k, m[k], bs[k])[0] for k in ("D", "Dc", "E")}
    out["R"] = A.verdict_timp(m["R"], bs["R"])[0]
    out["_m"], out["_bs"] = m, bs
    return out


class TestMasuri(unittest.TestCase):
    def test_definitii(self):
        r = toate(lambda i: 0)
        r[("4B", "hf")] = lambda i: 3
        r[("9B", "h0")] = lambda i: 1 if i < 15 else 0
        r[("4B", "hv")] = lambda i: 1
        st = A.statistici(ag_sintetic(r), [f"S{i:02d}" for i in range(25)])
        m = A.masuri(st)
        self.assertAlmostEqual(m["D"], 100 - 20)
        self.assertAlmostEqual(m["E"], 100 - 100 / 3)
        self.assertAlmostEqual(m["efect_F_4B"], 100)

    def test_celula_neobservata(self):
        ag = {"S": {c: [0, 0, 0, 0.0] if c == ("9B", "h0") else [3, 1, 1, 30.0] for c in CELULE}}
        st = A.statistici(ag, ["S"])
        self.assertTrue(math.isnan(st["p"][("9B", "h0")]))
        self.assertTrue(math.isnan(A.masuri(st)["D"]))


class TestSimetrie(unittest.TestCase):
    def test_D_in_oglinda(self):
        r = toate(lambda i: 0)
        r[("4B", "hf")] = lambda i: 3 if i % 5 else 1
        v1 = verdicte(ag_sintetic(r))
        r = toate(lambda i: 0)
        r[("9B", "h0")] = lambda i: 3 if i % 5 else 1
        v2 = verdicte(ag_sintetic(r))
        self.assertEqual(v1["D"], "verificarea formatului castiga")
        self.assertEqual(v2["D"], "modelul mai mare castiga")
        lo1, hi1 = v1["_bs"]["D"]["ic"]
        lo2, hi2 = v2["_bs"]["D"]["ic"]
        self.assertAlmostEqual(lo1, -hi2, places=6)
        self.assertAlmostEqual(hi1, -lo2, places=6)

    def test_E_in_oglinda(self):
        r = toate(lambda i: 0)
        r[("4B", "hf")] = lambda i: 3
        self.assertEqual(verdicte(ag_sintetic(r))["E"], "verificarea formatului castiga")
        r = toate(lambda i: 0)
        r[("4B", "hv")] = lambda i: 3
        self.assertEqual(verdicte(ag_sintetic(r))["E"], "verificarea prin LLM castiga")

    def test_echivalenta_si_neconcludent(self):
        r = toate(lambda i: 1)
        v = verdicte(ag_sintetic(r))
        self.assertTrue(v["D"].startswith("practic echivalente: verificarea formatului inchide diferenta"))
        # Diferente mari, de semn opus, pe sarcini diferite: IC lat in jurul lui 0.
        r = toate(lambda i: 0)
        r[("4B", "hf")] = lambda i: 3 if i % 2 else 0
        r[("9B", "h0")] = lambda i: 0 if i % 2 else 3
        v = verdicte(ag_sintetic(r))
        self.assertEqual(v["D"], "neconcludent")

    def test_Dc_foloseste_scorarea_pe_continut(self):
        r = toate(lambda i: 0)                       # principal: nimic
        c = toate(lambda i: 0)
        c[("4B", "hf")] = lambda i: 3                # pe continut, 4B-HF reuseste mereu
        v = verdicte(ag_sintetic(r, continut=c))
        self.assertTrue(v["D"].startswith("practic echivalente"))
        self.assertEqual(v["Dc"], "4B cu verificarea formatului castiga pe continut")

    def test_timp_in_oglinda(self):
        r = toate(lambda i: 1)
        t = {c: 10.0 for c in CELULE}
        t[("4B", "hf")] = 5.0
        self.assertEqual(verdicte(ag_sintetic(r, timp=t))["R"], "verificarea formatului este mai ieftina pe reusita")
        t = {c: 10.0 for c in CELULE}
        t[("9B", "h0")] = 5.0
        self.assertEqual(verdicte(ag_sintetic(r, timp=t))["R"], "modelul mai mare este mai ieftin pe reusita")

    def test_concluzie_practica(self):
        self.assertIn("verificarea formatului", A.concluzie_practica("verificarea formatului castiga", "neconcludent"))
        self.assertIn("modelul mai mare", A.concluzie_practica("modelul mai mare castiga", "neconcludent"))
        self.assertIn("cost mai mic", A.concluzie_practica("practic echivalente: verificarea formatului inchide diferenta",
                                                           "verificarea formatului este mai ieftina pe reusita"))
        self.assertTrue(A.concluzie_practica("neconcludent", "x").startswith("Fara recomandare"))


class TestMinipilot(unittest.TestCase):
    def test_prag(self):
        baza = {m: {"format_gresit": 2, "fara_marcaj": 2, "valoare": 8, "citare": 1, "abtinere": 3, "limita_pasi": 1}
                for m in ("4B", "9B")}
        sub = {m: dict(v) for m, v in baza.items()}
        sub["4B"]["format_gresit"] = 6                  # +4: sub prag
        self.assertFalse(A.compara_minipilot(baza, sub)[0])
        sub["4B"]["format_gresit"] = 7                  # +5: peste prag (cazul exp. 1: 2 -> ~12)
        self.assertTrue(A.compara_minipilot(baza, sub)[0])
        sub = {m: dict(v) for m, v in baza.items()}
        sub["9B"]["abtinere"] = 0                       # -3
        sub["9B"]["valoare"] = 3                        # -5: peste prag, in ambele sensuri
        self.assertTrue(A.compara_minipilot(baza, sub)[0])
        sub = {m: dict(v) for m, v in baza.items()}
        sub["4B"]["fara_marcaj"] = 20                   # contor informativ: nu intra in prag
        self.assertFalse(A.compara_minipilot(baza, sub)[0])


class TestAudit(unittest.TestCase):
    def test_B2_sarcina_fara_observatii_ramane_in_bootstrap(self):
        """O sarcina din plan fara nicio rulare valida ramane in lista de reesantionare si apare in raport."""
        ids = [f"S{i:02d}" for i in range(2)]
        obs = [{"sarcina": "S00", "model": m, **{f"reusita_{h}": True for h in A.HS},
                **{f"continut_{h}": True for h in A.HS}, **{f"timp_{h}": 1.0 for h in A.HS}} for m in ("4B", "9B")]
        ag = A.agrega_pe_sarcina(obs, ids)
        self.assertEqual(sorted(ag), ids)
        bs = A.bootstrap(ag, 100)
        self.assertGreater(bs["D"]["nedefinite"], 0)
        self.assertTrue(A.verdict_diferenta("D", 0.0, bs["D"])[0].startswith("neconcludent"))
        ps = A.pe_sarcini(ag)
        self.assertEqual(len(ps["S01"]["fara_observatii"]), 6)
        self.assertFalse(ps["S01"]["neinformativa"])        # lipsa observatiilor nu inseamna 0% reusite

    def test_I4_textul_verdictului_opus(self):
        v, opus = A.verdict_diferenta("D", 4.0, {"ic": [2.0, 6.0], "nedefinite": 0})
        self.assertTrue(v.startswith("practic echivalente"))
        self.assertIn("limita superioara >= +10", opus)       # victoria HF ar fi cerut si iesirea din echivalenta
        self.assertIn("limita inferioara <= -10", opus)
        self.assertNotIn("'practic echivalente: verificarea formatului inchide diferenta' ar fi cerut", opus)
        _, opus_r = A.verdict_timp(float("nan"), {"ic": [float("nan")] * 2, "nedefinite": 3})
        self.assertIn("ambele celule", opus_r)


if __name__ == "__main__":
    unittest.main()
