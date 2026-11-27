"""Teste pentru regulile de decizie din analiza (PROTOCOL 7.2-7.3), pe date sintetice.

Ruleaza: python -m unittest discover -s scripts -p "test_*.py"
"""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analiza as A  # noqa: E402

CELULE = A.CELULE


def ag_sintetic(reusite: dict, timp: dict, n_sarcini: int = 25, rep: int = 3) -> dict:
    """reusite[(model,h)] = functie(sarcina_index) -> nr. reusite din `rep`; timp[(model,h)] = secunde pe rulare."""
    ag = {}
    for i in range(n_sarcini):
        ag[f"S{i:02d}"] = {c: [rep, reusite[c](i), rep * timp[c]] for c in CELULE}
    return ag


def verdicte(ag: dict) -> tuple[str, str, dict]:
    st = A.statistici(ag, sorted(ag))
    m = A.masuri(st)
    bs = A.bootstrap(ag)
    return A.verdict_reusita(m["D"], bs["D"])[0], A.verdict_timp(m["R"], bs["R"])[0], bs


TIMP = {("4B", "h0"): 5.0, ("4B", "h1"): 5.0, ("9B", "h0"): 10.0, ("9B", "h1"): 10.0}


class TestRaport(unittest.TestCase):
    def test_conventii_scala_extinsa(self):
        inf = float("inf")
        self.assertEqual(A.raport(2.0, 4.0), 0.5)
        self.assertEqual(A.raport(2.0, inf), 0.0)
        self.assertEqual(A.raport(inf, 2.0), inf)
        self.assertTrue(math.isnan(A.raport(inf, inf)))
        self.assertTrue(math.isnan(A.raport(float("nan"), 2.0)))

    def test_celula_neobservata_este_nedefinita(self):
        st = A.statistici({"S": {c: [0, 0, 0.0] if c == ("9B", "h0") else [3, 1, 30.0] for c in CELULE}}, ["S"])
        self.assertTrue(math.isnan(st["p"][("9B", "h0")]))
        self.assertTrue(math.isnan(st["T"][("9B", "h0")]))
        self.assertEqual(st["T"][("4B", "h1")], 30.0)


class TestA01Simetrie(unittest.TestCase):
    """Zero reusite intr-o celula: verdictul de timp trebuie sa fie in oglinda la inversarea celulelor."""

    def test_oglinda(self):
        r = {c: (lambda i: 0) for c in CELULE}
        r[("9B", "h0")] = lambda i: 3                       # 9B reuseste mereu, 4B-H1 niciodata
        _, vt1, _ = verdicte(ag_sintetic(r, TIMP))
        r = {c: (lambda i: 0) for c in CELULE}
        r[("4B", "h1")] = lambda i: 3                       # invers
        _, vt2, _ = verdicte(ag_sintetic(r, TIMP))
        self.assertTrue(vt1.startswith("modelul mai mare este mai ieftin"), vt1)
        self.assertTrue(vt2.startswith("verificarea este mai ieftina"), vt2)


class TestA02ExtrageriNedefinite(unittest.TestCase):
    """Ambele celule reusesc doar la aceeasi sarcina: o parte din extrageri dau inf/inf -> verdict neconcludent."""

    def test_neconcludent(self):
        r = {c: (lambda i: 0) for c in CELULE}
        r[("4B", "h1")] = lambda i: 3 if i == 0 else 0
        r[("9B", "h0")] = lambda i: 3 if i == 0 else 0
        _, vt, bs = verdicte(ag_sintetic(r, TIMP))
        self.assertGreater(bs["R"]["nedefinite"], 0)
        self.assertTrue(vt.startswith("neconcludent"), vt)
        self.assertTrue(all(math.isnan(x) for x in bs["R"]["ic"]))


class TestVerdictReusita(unittest.TestCase):
    def test_directii_simetrice(self):
        sus = {c: (lambda i: 1) for c in CELULE}
        sus[("4B", "h1")] = lambda i: 3                     # 4B-H1 100%, 9B-H0 33%
        jos = {c: (lambda i: 1) for c in CELULE}
        jos[("9B", "h0")] = lambda i: 3
        self.assertEqual(verdicte(ag_sintetic(sus, TIMP))[0], "verificarea castiga")
        self.assertEqual(verdicte(ag_sintetic(jos, TIMP))[0], "modelul mai mare castiga")

    def test_echivalente(self):
        r = {c: (lambda i: 2) for c in CELULE}
        self.assertTrue(verdicte(ag_sintetic(r, TIMP))[0].startswith("practic echivalente"))

    def test_estimare_sarcini(self):
        self.assertEqual(A.sarcini_necesare(2.0, [-12.0, 16.0], 25), math.ceil(25 * (14 / 8) ** 2))
        self.assertIsNone(A.sarcini_necesare(float("nan"), [0.0, 1.0], 25))


if __name__ == "__main__":
    unittest.main()
