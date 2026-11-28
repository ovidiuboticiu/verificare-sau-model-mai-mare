"""Teste pentru masuri si regulile de decizie ale experimentului 3 (PROTOCOL 8), pe date sintetice.

Ruleaza (din radacina repo-ului): python -m unittest discover -s experiment-3/scripts -p "test_*.py"
"""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analiza3 as A  # noqa: E402

IT = 2000          # mai putine iteratii in teste; regulile sunt aceleasi


def ag_sintetic(omis1, omis2, cont1=None, cont2=None, n_sarcini: int = 25, rep: int = 3) -> dict:
    """omisX(i) = omisiuni din `rep` pentru sarcina i; contX(i) = reusite pe continut (implicit 1)."""
    cont1 = cont1 or (lambda i: 1)
    cont2 = cont2 or (lambda i: 1)
    return {f"T{i:02d}": {"S1": {"n": rep, "omis": omis1(i), "cu_raspuns": rep, "reusita": 0, "continut": cont1(i)},
                          "S2": {"n": rep, "omis": omis2(i), "cu_raspuns": rep, "reusita": 0, "continut": cont2(i)}}
            for i in range(n_sarcini)}


def oglinda(ag: dict) -> dict:
    return {s: {"S1": d["S2"], "S2": d["S1"]} for s, d in ag.items()}


def verdicte(ag: dict) -> dict:
    m = A.masuri(A.statistici(ag, sorted(ag)))
    bs = A.bootstrap(ag, IT)
    return {k: A.verdict_diferenta(k, m[k], bs[k], IT)[0] for k in ("dO", "dC")} | {"_m": m, "_bs": bs}


class TestMasuri(unittest.TestCase):
    def test_omisiunea_definitie(self):
        self.assertFalse(A.omis(None))                          # limita de pasi: nu este omisiune
        self.assertTrue(A.omis("12 lei [cos.txt:L2]"))
        self.assertFalse(A.omis("RASPUNS: 12 lei [cos.txt:L2]"))
        self.assertFalse(A.omis("Pretul este... RĂSPUNS: 12 [cos.txt:L2]"))   # marcajul oriunde, ca in oracol
        self.assertFalse(A.omis("raspuns: 12 [cos.txt:L2]"))

    def test_definitii(self):
        ag = ag_sintetic(lambda i: 3 if i < 10 else 0, lambda i: 1 if i < 3 else 0,
                         lambda i: 1, lambda i: 2)
        m = A.masuri(A.statistici(ag, sorted(ag)))
        self.assertAlmostEqual(m["O_S1"], 40.0)
        self.assertAlmostEqual(m["O_S2"], 4.0)
        self.assertAlmostEqual(m["dO"], 36.0)
        self.assertAlmostEqual(m["dC"], 100 / 3 - 200 / 3)

    def test_numitorul_include_rularile_fara_raspuns(self):
        ag = {"T": {"S1": {"n": 3, "omis": 1, "cu_raspuns": 2, "reusita": 0, "continut": 0},
                    "S2": {"n": 3, "omis": 0, "cu_raspuns": 3, "reusita": 0, "continut": 0}}}
        m = A.masuri(A.statistici(ag, ["T"]))
        self.assertAlmostEqual(m["O_S1"], 100 / 3)
        self.assertAlmostEqual(m["dO_cu_raspuns"], 50.0)

    def test_sufix_neobservat(self):
        ag = {"T": {"S1": dict.fromkeys(A.CHEI, 0), "S2": {"n": 3, "omis": 0, "cu_raspuns": 3, "reusita": 0, "continut": 0}}}
        self.assertTrue(math.isnan(A.masuri(A.statistici(ag, ["T"]))["dO"]))


class TestReguli(unittest.TestCase):
    def test_creste_si_oglinda(self):
        ag = ag_sintetic(lambda i: 3 if i < 12 else 0, lambda i: 3 if i < 2 else 0)
        v = verdicte(ag)
        self.assertEqual(v["dO"], A.ETICHETE["dO"][0])
        w = verdicte(oglinda(ag))
        self.assertEqual(w["dO"], A.ETICHETE["dO"][1])
        self.assertAlmostEqual(v["_m"]["dO"], -w["_m"]["dO"])

    def test_fara_efect(self):
        # omisiuni identice la ambele sufixe, pe aceleasi sarcini -> IC degenerat [0, 0] -> practic fara efect
        v = verdicte(ag_sintetic(lambda i: 3 if i < 5 else 0, lambda i: 3 if i < 5 else 0))
        self.assertTrue(v["dO"].startswith("practic fara efect"))

    def test_neconcludent(self):
        # efect mic, zgomotos: IC contine 0 si iese din (-10, +10)
        v = verdicte(ag_sintetic(lambda i: 3 if i in (0, 1, 2) else 0, lambda i: 3 if i in (3, 4) else 0))
        self.assertEqual(v["dO"], "neconcludent")

    def test_prag(self):
        b = lambda lo, hi: {"ic": [lo, hi], "nedefinite": 0}  # noqa: E731
        self.assertTrue(A.verdict_diferenta("dO", 0, b(-9.9, 9.9))[0].startswith("practic fara efect"))
        self.assertIn("IC exclude 0", A.verdict_diferenta("dO", 5, b(1, 9))[0])
        self.assertEqual(A.verdict_diferenta("dO", 5, b(-10, 9))[0], "neconcludent")
        self.assertEqual(A.verdict_diferenta("dO", 20, b(0.1, 30))[0], A.ETICHETE["dO"][0])
        self.assertEqual(A.verdict_diferenta("dO", -20, b(-30, -0.1))[0], A.ETICHETE["dO"][1])
        self.assertEqual(A.verdict_diferenta("dO", 20, b(0, 30))[0], "neconcludent")
        self.assertTrue(A.verdict_diferenta("dO", 5, {"ic": [math.nan, math.nan], "nedefinite": 3})[0]
                        .startswith("neconcludent"))

    def test_textul_verdictului_opus(self):
        b = {"ic": [12.0, 40.0], "nedefinite": 0}
        v, opus = A.verdict_diferenta("dO", 26.0, b)
        self.assertEqual(v, A.ETICHETE["dO"][0])
        self.assertIn("limita superioara < 0", opus)
        self.assertIn("IC complet in (-10, +10)", opus)
        self.assertIn("contine 0", opus)

    def test_dC_foloseste_continutul(self):
        ag = ag_sintetic(lambda i: 0, lambda i: 0, lambda i: 3, lambda i: 0)
        v = verdicte(ag)
        self.assertEqual(v["dC"], A.ETICHETE["dC"][0])
        self.assertTrue(v["dO"].startswith("practic fara efect"))

    def test_sarcina_fara_observatii_ramane_in_bootstrap(self):
        ag = ag_sintetic(lambda i: 3 if i < 12 else 0, lambda i: 0)
        ag["T99"] = {x: dict.fromkeys(A.CHEI, 0) for x in A.SUFIXE}
        ps = A.pe_sarcini(ag)
        self.assertEqual(ps["T99"]["fara_observatii"], ["S1", "S2"])
        self.assertFalse(ps["T99"]["neinformativa"])
        self.assertTrue(ps["T20"]["neinformativa"])          # 0% la ambele sufixe
        bs = A.bootstrap(ag, 500)
        self.assertEqual(bs["dO"]["nedefinite"], 0)        # o sarcina fara observatii nu face dO nedefinit

    def test_M3_ratele_conditionate(self):
        ag = {"T": {"S1": {"n": 5, "omis": 2, "cu_raspuns": 4, "reusita": 0, "continut": 0},
                    "S2": {"n": 5, "omis": 1, "cu_raspuns": 4, "reusita": 0, "continut": 0}}}
        m = A.masuri(A.statistici(ag, ["T"]))
        self.assertAlmostEqual(m["O_cu_raspuns_S1"], 50.0)
        self.assertAlmostEqual(m["O_cu_raspuns_S2"], 25.0)
        self.assertAlmostEqual(m["dO_cu_raspuns"], 25.0)
        ag["T"]["S2"] = {"n": 5, "omis": 0, "cu_raspuns": 0, "reusita": 0, "continut": 0}     # niciun raspuns la S2
        m = A.masuri(A.statistici(ag, ["T"]))
        self.assertTrue(math.isnan(m["O_cu_raspuns_S2"]))
        self.assertTrue(math.isnan(m["dO_cu_raspuns"]))
        self.assertAlmostEqual(m["dO"], 40.0)              # masura principala ramane definita

    def test_M4_explicatia_cand_IC_este_nedefinit(self):
        v, opus = A.verdict_diferenta("dO", 5.0, {"ic": [math.nan, math.nan], "nedefinite": 1}, 1000)
        self.assertTrue(v.startswith("neconcludent"))
        self.assertIn("IC complet in (-10, +10)", opus)
        self.assertIn("limita inferioara > 0", opus)
        self.assertIn("limita superioara < 0", opus)
        self.assertIn("fara observatii", opus)

    def test_M7_copieri_literale(self):
        for t in ("NECUNOSCUT [fisier.txt:L1]", "12 lei [cos.txt:Ln]", "RASPUNS: <valoare> [a.txt:L2]",
                  "12 [cos.txt:LnX]"):
            self.assertTrue(A.COPIERE.search(t), t)
        for t in ("NECUNOSCUT [FISIER.TXT:L1]", "12 lei [cos.txt:ln]", "RASPUNS: 12 [cos.txt:L2]",
                  "RASPUNS: <VALOARE> [a.txt:L2]"):
            self.assertIsNone(A.COPIERE.search(t), t)

    def test_I3_concordanta_perfecta_da_IC_zero(self):
        # Perechi perfect concordante (acelasi rezultat la S1 si S2, pe fiecare sarcina): IC [0, 0].
        ag = ag_sintetic(lambda i: i % 4, lambda i: i % 4)
        bs = A.bootstrap(ag, 500)
        self.assertEqual(bs["dO"]["ic"], [0.0, 0.0])

    def test_sarcini_necesare(self):
        self.assertEqual(A.sarcini_necesare(0.0, [-15.0, 15.0], 25), math.ceil(25 * (15 / 10) ** 2))


if __name__ == "__main__":
    unittest.main()
