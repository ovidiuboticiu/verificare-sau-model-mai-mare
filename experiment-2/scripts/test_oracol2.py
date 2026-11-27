"""Teste pentru scorarile experimentului 2 (PROTOCOL 4, 6.3, 6.4).

Ruleaza (din radacina repo-ului): python -m unittest discover -s experiment-2/scripts -p "test_*.py"
"""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2 as C  # noqa: E402
import oracol2 as O  # noqa: E402
import test_oracol as T1  # noqa: E402  (cazurile scrise de mana ale experimentului 1, inghetate)

SARCINI = {s["id"]: s for s in json.loads((C.EXP2 / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}
PRE = re.compile(r"\s*R[AĂ]SPUNS\s*:", re.IGNORECASE)


def rulari_exp1(nume: str) -> list[dict]:
    p = C.ROOT / "data" / nume
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


class TestFormat(unittest.TestCase):
    def test_cazuri(self):
        corecte = ["RASPUNS: 72 [preturi.txt:L1]", "RĂSPUNS: 72 lei [preturi.txt:L1-L2]", "raspuns: DA [a.txt:L3]",
                   "RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1]", "RASPUNS: 4310 [instalare.txt:L1], [profile.txt:L2]",
                   "Conform fisierului, RASPUNS: 72 [preturi.txt:L1]"]
        gresite = [None, "", "72 [preturi.txt:L1]", "RAL 7016 [paleta.txt:L2]", "RASPUNS: 72", "RASPUNS: [preturi.txt:L1]",
                   "RASPUNS:  . [preturi.txt:L1]", "RASPUNS:\n72 [preturi.txt:L1]", "Raspunsul: 72 [preturi.txt:L1]",
                   "RASPUNS: 72 (preturi.txt:L1)"]
        for a in corecte:
            self.assertTrue(O.format_ok(a), a)
        for a in gresite:
            self.assertFalse(O.format_ok(a), a)


class TestScorari(unittest.TestCase):
    def test_principala_este_oracolul_exp1(self):
        import oracol
        for sid, cazuri in T1.CAZURI.items():
            for raspuns, _ in cazuri:
                self.assertEqual(O.evalueaza_principal(SARCINI[sid], raspuns), oracol.evalueaza(SARCINI[sid], raspuns))

    def test_continut_fara_prefix(self):
        """Fiecare raspuns corect scris de mana in exp. 1, fara prefix: reusita pe continut, esec principal."""
        n = 0
        for sid, cazuri in T1.CAZURI.items():
            for raspuns, ok in cazuri:
                m = PRE.match(raspuns)
                if not (ok and m):
                    continue
                fara = raspuns[m.end():].strip()
                self.assertTrue(O.evalueaza_continut(SARCINI[sid], fara)["reusita"], (sid, fara))
                self.assertFalse(O.evalueaza_principal(SARCINI[sid], fara)["reusita"], (sid, fara))
                self.assertFalse(O.format_ok(fara), (sid, fara))
                n += 1
        self.assertGreaterEqual(n, 25)

    def test_identitate_pe_datele_exp1(self):
        """Reusita principala = format_ok si reusita pe continut, pe toate raspunsurile experimentului 1."""
        n = 0
        for r in rulari_exp1("rulari.jsonl") + rulari_exp1("pilot_rulari.jsonl"):
            if r["stare"] != "VALIDA":
                continue
            for h in ("h0", "h1"):
                a = r["rezultat"][h]["raspuns"]
                s = SARCINI[r["sarcina"]]
                e = O.evalueaza(s, a)
                self.assertEqual(e["reusita"], e["format_ok"] and e["reusita_continut"], a)
                n += 1
        if n == 0:
            self.skipTest("datele experimentului 1 lipsesc")

    def test_continut_reproduce_sensibilitatea_exp1(self):
        """Pe datele exp. 1, scorarea pe continut da 31/36/28/29 (rezultate/sensibilitate/sensibilitate.md)."""
        rulari = [r for r in rulari_exp1("rulari.jsonl") if r["stare"] == "VALIDA"]
        if not rulari:
            self.skipTest("datele experimentului 1 lipsesc")
        numar = {}
        for m in ("4B", "9B"):
            for h in ("h0", "h1"):
                numar[(m, h)] = sum(O.evalueaza_continut(SARCINI[r["sarcina"]], r["rezultat"][h]["raspuns"])["reusita"]
                                    for r in rulari if r["model"] == m)
        self.assertEqual(numar, {("4B", "h0"): 31, ("4B", "h1"): 36, ("9B", "h0"): 28, ("9B", "h1"): 29})


class TestTipuriEsec(unittest.TestCase):
    def test_tipuri(self):
        c01, q05 = SARCINI["C01"], SARCINI["Q05"]
        self.assertEqual(O.tip_esec(c01, None), ("fara_raspuns", "limita_pasi"))
        self.assertEqual(O.tip_esec(c01, "RASPUNS: 72 [preturi.txt:L1]"), ("corect", "corect"))
        self.assertEqual(O.tip_esec(c01, "72 lei [preturi.txt:L1]"), ("gresit", "corect"))
        self.assertEqual(O.tip_esec(c01, "RASPUNS: 60 [preturi.txt:L1]"), ("corect", "valoare"))
        self.assertEqual(O.tip_esec(c01, "RASPUNS: 72 [cos.txt:L1]"), ("corect", "citare"))
        self.assertEqual(O.tip_esec(c01, "RASPUNS: NECUNOSCUT [preturi.txt:L1]"), ("corect", "abtinere"))
        self.assertEqual(O.tip_esec(q05, "RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1]"), ("corect", "corect"))
        self.assertEqual(O.tip_esec(q05, "RASPUNS: 12 kg [fisa_tehnica.txt:L1]"), ("corect", "valoare"))
        # Audit, I3: abtinere doar daca primul cuvant este exact „necunoscut”.
        self.assertEqual(O.tip_esec(c01, "RASPUNS: NECUNOSCUTA [preturi.txt:L1]"), ("corect", "valoare"))
        self.assertEqual(O.tip_esec(c01, "RASPUNS: necunoscut. [preturi.txt:L1]"), ("corect", "abtinere"))
        self.assertEqual(O.tip_esec(c01, "NECUNOSCUT [preturi.txt:L1]"), ("gresit", "abtinere"))
        self.assertFalse(O.evalueaza(c01, "72 [preturi.txt:L1]")["are_marcaj"])
        self.assertTrue(O.evalueaza(c01, "RASPUNS: [preturi.txt:L1]")["are_marcaj"])   # marcaj, dar format gresit
        self.assertFalse(O.evalueaza(c01, "RASPUNS: [preturi.txt:L1]")["format_ok"])


if __name__ == "__main__":
    unittest.main()
