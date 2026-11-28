"""Teste: dependentele inghetate, cele doua sufixe, planurile si seed-urile experimentului 3 (PROTOCOL 2-5, 9).

Ruleaza (din radacina repo-ului): python -m unittest discover -s experiment-3/scripts -p "test_*.py"
"""
from __future__ import annotations

import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun3 as C  # noqa: E402
import agent3  # noqa: E402
import plan3  # noqa: E402
import sarcini2  # noqa: E402
import verifica3  # noqa: E402


class TestDependente(unittest.TestCase):
    def test_experimentele_1_si_2_sunt_cele_inghetate(self):
        self.assertEqual(verifica3.verifica_dependente(), [])

    def test_manifestele_fixate(self):
        self.assertEqual(C.sha256(C.SUMS1), C.SHA_SUMS1)
        self.assertEqual(C.sha256(C.SUMS2), C.SHA_SUMS2)

    def test_codul_este_importat_nu_copiat(self):
        self.assertEqual(Path(agent3.agent_h.__file__).resolve(), (C.SCRIPTS1 / "agent_h.py").resolve())
        self.assertEqual(Path(agent3.v01.__file__).resolve(), (C.SCRIPTS1 / "agent_v0_1_original.py").resolve())
        self.assertEqual(Path(sarcini2.__file__).resolve(), (C.SCRIPTS2 / "sarcini2.py").resolve())
        self.assertEqual(agent3.v01.MAX_STEPS, 6)

    def test_promptul_de_sistem_neschimbat(self):
        # PROTOCOL 3: exemplul de citare fara prefix din promptul v0.1 ramane, identic in ambele conditii.
        self.assertIn("citeaza dovezile in forma [nume.txt:L2]", agent3.v01.SYSTEM)


class TestSufixe(unittest.TestCase):
    """Regula 3 a listei de verificare: exceptie declarata. Sufixele se folosesc exact cum au fost in experimentele
    1 si 2 (sunt obiectul testului); testul verifica identitatea lor octet cu octet, nu forma exemplelor."""

    def setUp(self):
        self.S = C.sarcini()

    def test_sarcinile_difera_doar_prin_sufix(self):
        self.assertEqual(verifica3.verifica_sarcini(), [])

    def test_sufixele_octet_cu_octet(self):
        h1 = hashlib.sha256(sarcini2.SUFIX_EXP1.encode("utf-8")).hexdigest()
        h2 = hashlib.sha256(sarcini2.SUFIX_EXP2.encode("utf-8")).hexdigest()
        self.assertNotEqual(h1, h2)
        for sid in self.S["S1"]:
            self.assertTrue(verifica3.intrebare("S1", sid, self.S).endswith(sarcini2.SUFIX_EXP1))
            self.assertTrue(verifica3.intrebare("S2", sid, self.S).endswith(sarcini2.SUFIX_EXP2))

    def test_exceptia_declarata_este_reala(self):
        # S1 contine exemplul de citare fara prefix; S2 are fiecare exemplu in forma completa.
        self.assertIn("de exemplu [fisier.txt:L1]", sarcini2.SUFIX_EXP1)
        self.assertIn("RASPUNS: NECUNOSCUT [fisier.txt:L1]", sarcini2.SUFIX_EXP2)

    def test_defect_detectat(self):
        S = C.sarcini()
        S["S1"]["C01"] = dict(S["S1"]["C01"], intrebare=S["S1"]["C01"]["intrebare"].replace("?", " ?", 1))
        orig = C.sarcini
        try:
            C.sarcini = lambda: S
            self.assertTrue(any("C01" in p for p in verifica3.verifica_sarcini()))
        finally:
            C.sarcini = orig


class TestPlan(unittest.TestCase):
    def setUp(self):
        self.planuri = {f: json.loads(verifica3.cale_plan(f).read_text(encoding="utf-8")) for f in C.FAZE}

    def test_planurile_sunt_reproductibile(self):
        ocupate = plan3.seeds_anterioare()
        sarcini = sorted(C.sarcini()["S2"])
        for f in C.FAZE:
            self.assertEqual(plan3.construieste(f, sarcini, ocupate), self.planuri[f])

    def test_volume_si_blocuri(self):
        p = self.planuri["principal"]
        self.assertEqual([b["repetitie"] for b in p["blocuri"]], [1, 2, 3])
        self.assertEqual(sum(len(b["rulari"]) for b in p["blocuri"]), 150)
        self.assertEqual(sum(len(b["rulari"]) for b in self.planuri["pilot"]["blocuri"]), 50)
        for f, pl in self.planuri.items():
            for b in pl["blocuri"]:
                self.assertEqual(b["model_id"], "qwen3-4b-instruct-2507")
                # fiecare (sarcina, sufix) exact o data in fiecare bloc
                perechi = [(r["sarcina"], r["sufix"]) for r in b["rulari"]]
                self.assertEqual(len(perechi), len(set(perechi)))
                self.assertEqual(len(perechi), 50)

    def test_sufixele_amestecate_in_bloc(self):
        for b in self.planuri["principal"]["blocuri"]:
            ordine = [r["sufix"] for r in b["rulari"]]
            self.assertEqual(ordine.count("S1"), 25)
            self.assertNotEqual(ordine[:25], ["S1"] * 25)
            self.assertNotEqual(ordine[:25], ["S2"] * 25)

    def test_seeduri_pereche_si_noi(self):
        self.assertEqual(plan3.verifica_seeduri(self.planuri), [])
        vechi = plan3.seeds_anterioare()
        self.assertEqual(len(vechi), 225)        # exp. 1: 75 + 25; exp. 2: 75 + 25 + 25 (seed pe sarcina si repetitie)
        for pl in self.planuri.values():
            for b in pl["blocuri"]:
                for r in b["rulari"]:
                    self.assertEqual(r["seed"] % 10_000, 0)
                    self.assertNotIn(r["seed"], vechi)


if __name__ == "__main__":
    unittest.main()
