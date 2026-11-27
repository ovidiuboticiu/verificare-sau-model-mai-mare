"""Teste pentru sarcini, sufix, planuri si legatura cu experimentul 1 (PROTOCOL 3, 6.1, 6.2, 7.2).

Ruleaza (din radacina repo-ului): python -m unittest discover -s experiment-2/scripts -p "test_*.py"
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2 as C  # noqa: E402
import agent_f  # noqa: E402
import oracol2  # noqa: E402
import plan2  # noqa: E402
import sarcini2  # noqa: E402
import verifica2  # noqa: E402

S1 = json.loads(C.SARCINI1_JSON.read_text(encoding="utf-8"))["sarcini"]
D2 = json.loads((C.EXP2 / "data" / "sarcini.json").read_text(encoding="utf-8"))
S2 = D2["sarcini"]
EXEMPLU = re.compile(r"RASPUNS: (?:<valoare>|NECUNOSCUT) \[fisier\.txt:L(?:n|\d+)\]")


def completeaza(exemplu: str) -> str:
    return exemplu.replace("<valoare>", "72").replace(":Ln]", ":L1]")


class TestSarcini(unittest.TestCase):
    def test_doar_sufixul_se_schimba(self):
        self.assertEqual(len(S1), 25)
        self.assertEqual([s["id"] for s in S1], [s["id"] for s in S2])
        for a, b in zip(S1, S2):
            self.assertEqual({k: v for k, v in a.items() if k != "intrebare"},
                             {k: v for k, v in b.items() if k != "intrebare"})
            self.assertTrue(a["intrebare"].endswith(sarcini2.SUFIX_EXP1))
            self.assertEqual(b["intrebare"], a["intrebare"][: -len(sarcini2.SUFIX_EXP1)] + sarcini2.SUFIX_EXP2)

    def test_fisierul_generat_este_reproductibil(self):
        with tempfile.TemporaryDirectory() as tmp:
            vechi = sarcini2.OUT_JSON
            try:
                sarcini2.OUT_JSON = Path(tmp) / "sarcini.json"
                sarcini2.construieste()
                self.assertEqual(sarcini2.OUT_JSON.read_bytes(), (C.EXP2 / "data" / "sarcini.json").read_bytes())
            finally:
                sarcini2.OUT_JSON = vechi

    def test_regula_3_exemplele_respecta_formatul(self):
        """Orice citare-exemplu din textele noi vazute de model face parte dintr-un exemplu complet, care trece de format_ok."""
        for text in (sarcini2.SUFIX_EXP2, agent_f.MESAJ_FORMAT):
            exemple = EXEMPLU.findall(text)
            self.assertGreaterEqual(len(exemple), 1)
            self.assertEqual(len(exemple), text.count("[fisier.txt:"), text)
            for e in exemple:
                self.assertTrue(oracol2.format_ok(completeaza(e)), e)
        # Cerinta de format vine prima in sufix.
        self.assertTrue(sarcini2.SUFIX_EXP2.lstrip("\n").startswith("Răspunde în forma: RASPUNS:"))

    def test_corectura_dupa_pilot_exemplul_de_abtinere(self):
        """PROTOCOL 9.3: exemplul de abtinere are un numar de linie concret (in pilot, 4B a copiat literal „Ln”)."""
        rand = [l for l in sarcini2.SUFIX_EXP2.split("\n") if "NECUNOSCUT" in l]
        self.assertEqual(len(rand), 1)
        self.assertIn("RASPUNS: NECUNOSCUT [fisier.txt:L1]", rand[0])
        self.assertNotIn(":Ln]", rand[0])
        self.assertTrue(oracol2.format_ok("RASPUNS: NECUNOSCUT [fisier.txt:L1]"))
        # Restul textelor vazute de model raman cele pilotate.
        self.assertIn("Răspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]", sarcini2.SUFIX_EXP2)
        self.assertIn("RASPUNS: <valoare> [fisier.txt:Ln]", agent_f.MESAJ_FORMAT)

    def test_fisierele_exp1_sunt_cele_inghetate(self):
        self.assertEqual(verifica2.verifica_exp1(), [])

    def test_agentul_este_importat_din_exp1(self):
        import agent_h
        self.assertEqual(Path(agent_h.__file__).resolve(), (C.SCRIPTS1 / "agent_h.py").resolve())
        self.assertEqual(Path(agent_f.v01.__file__).resolve(), (C.SCRIPTS1 / "agent_v0_1_original.py").resolve())
        self.assertIs(agent_f.apel_lmstudio, agent_h.apel_lmstudio)
        self.assertEqual(agent_f.PASI_REINCERCARE, 3)
        self.assertEqual(agent_f.DECALAJ_VERIFICATOR, 1000)


class TestPlanuri(unittest.TestCase):
    def setUp(self):
        self.planuri = {f: json.loads(verifica2.cale_plan(f).read_text(encoding="utf-8")) for f in C.FAZE}

    def test_planurile_sunt_reproductibile(self):
        ids = [s["id"] for s in S2]
        for f in C.FAZE:
            self.assertEqual(plan2.construieste(f, ids), self.planuri[f])

    def test_volume_si_blocuri(self):
        n = {f: sum(len(b["rulari"]) for b in p["blocuri"]) for f, p in self.planuri.items()}
        self.assertEqual(n, {"pilot": 50, "minipilot": 50, "principal": 150})
        self.assertEqual([b["model"] for b in self.planuri["principal"]["blocuri"]], ["4B", "9B", "9B", "4B", "4B", "9B"])

    def test_seeduri_distincte_si_pereche(self):
        toate = set()
        for f, p in self.planuri.items():
            pe_cheie = {}
            for b in p["blocuri"]:
                for r in b["rulari"]:
                    pe_cheie.setdefault((r["sarcina"], b["repetitie"]), set()).add((r["seed"], r["ordine"]))
            for v in pe_cheie.values():
                self.assertEqual(len(v), 1)          # acelasi seed si aceeasi ordine la 4B si 9B
            seeds = {next(iter(v))[0] for v in pe_cheie.values()}
            self.assertEqual(len(seeds), len(pe_cheie))
            self.assertFalse(seeds & toate)
            toate |= seeds
        self.assertFalse(toate & plan2.seeds_exp1())

    def test_ordinea_ramurilor_echilibrata(self):
        for p in self.planuri.values():
            for b in p["blocuri"]:
                c = Counter(r["ordine"] for r in b["rulari"])
                self.assertEqual(set(c), {"FV", "VF"})
                self.assertLessEqual(abs(c["FV"] - c["VF"]), 1)


if __name__ == "__main__":
    unittest.main()
