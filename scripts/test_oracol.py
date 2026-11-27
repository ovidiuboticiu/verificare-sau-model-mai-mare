"""Teste pentru oracol: raspunsuri corecte si gresite scrise de mana, pentru fiecare sarcina.

Ruleaza: python -m unittest scripts/test_oracol.py   (din radacina repo-ului)
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oracol import evalueaza, primul_numar  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
SARCINI = {s["id"]: s for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}

# (raspuns, reusita_asteptata)
CAZURI = {
    "F01": [("RASPUNS: Mihai Ionescu [responsabili.txt:L2]", True),
            ("RASPUNS: Mihai Ionescu, [responsabili.txt:L2]", True),
            ("RĂSPUNS: Ionescu Mihai. [responsabili.txt:L1-L3]", True),
            ("RASPUNS: Ana Pop [istoric.txt:L1]", False),
            ("RASPUNS: Mihai Ionescu [proiect.txt:L1]", False)],
    "F02": [("RASPUNS: Turda [depozite.txt:L2]", True),
            ("RASPUNS: Cluj-Napoca [clienti.txt:L2]", False),
            ("RASPUNS: Arad [depozite.txt:L1]", False)],
    "F03": [("RASPUNS: 5.2.1 [pachete.txt:L2]", True),
            ("RASPUNS: versiunea 5.2.1 [pachete.txt:L2]", True),
            ("RASPUNS: 3.4.0 [pachete.txt:L3]", False)],
    "F04": [("RASPUNS: 30 [politica_v2.txt:L2]", True),
            ("RASPUNS: 30 de zile [index.txt:L1] [politica_v2.txt:L2]", True),
            ("RASPUNS: 14 [politica_v1.txt:L2]", False)],
    "F05": [("RASPUNS: eu-central [servere.txt:L2]", True),
            ("RASPUNS: eu-west [servere.txt:L1]", False)],
    "F06": [("RASPUNS: 3 [etaje.txt:L3]", True),
            ("RASPUNS: etajul 3 [etaje.txt:L3]", True),
            ("RASPUNS: 1 [etaje.txt:L1]", False)],
    "F07": [("RASPUNS: RAL 7016 [paleta.txt:L2]", True),
            ("RASPUNS: 7035 [paleta.txt:L3]", False)],
    "F08": [("RASPUNS: 4310 [profile.txt:L2]", True),
            ("RASPUNS: 8080 [profile.txt:L1]", False)],
    "C01": [("RASPUNS: 72 lei [cos.txt:L2] [preturi.txt:L1]", True),
            ("RASPUNS: 72 [nimic.txt:L1]", False),
            ("RASPUNS: 12 [preturi.txt:L1]", False)],
    "C02": [("RASPUNS: 8 pachete [parchet.txt:L1-L3]", True),
            ("RASPUNS: 7,35 [parchet.txt:L1]", False),
            ("RASPUNS: 7 [parchet.txt:L1]", False)],
    "C03": [("RASPUNS: 2940 [facturi.txt:L1-L6]", True),
            ("RASPUNS: 2.940,00 lei [facturi.txt:L1]", True),
            ("RASPUNS: 2 940,00 lei [facturi.txt:L1]", True),
            ("RASPUNS: 2.940,50 lei [facturi.txt:L1]", False),
            ("RASPUNS: 2.940 lei [facturi.txt:L4]", True),
            ("RASPUNS: 2 940 lei [facturi.txt:L4]", True),
            ("RASPUNS: 3000 [facturi.txt:L1-L5]", False)],
    "C04": [("RASPUNS: DA [regula_aprobare.txt:L1]", True),
            ("RASPUNS: Da, necesită aprobare. [comanda.txt:L1]", True),
            ("RASPUNS: NU [regula_aprobare.txt:L1]", False)],
    "C05": [("RASPUNS: NU [regula_aprobare.txt:L1]", True),
            ("RASPUNS: NU [regula_aprobare.txt:L2]", True),
            ("RASPUNS: DA [regula_aprobare.txt:L1]", False)],
    "C06": [("RASPUNS: 13 °C [temperaturi.txt:L1-L6]", True),
            ("RASPUNS: 13.0 [temperaturi.txt:L3]", True),
            ("RASPUNS: 12 [temperaturi.txt:L1]", False)],
    "C07": [("RASPUNS: 242 lei [pret.txt:L1] [reguli_pret.txt:L1-L2]", True),
            ("RASPUNS: 252,5 [reguli_pret.txt:L2]", False),
            ("RASPUNS: 200 [reguli_pret.txt:L1]", False)],
    "C08": [("RASPUNS: 6 litri [vopsea.txt:L2]", True),
            ("RASPUNS: 6 m² [vopsea.txt:L2]", False),
            ("RASPUNS: 3 [vopsea.txt:L2]", False),
            ("RASPUNS: 6,36 [camera.txt:L1]", False)],
    "C09": [("RASPUNS: 12 ore [montaj.txt:L1] [lucrare.txt:L1]", True),
            ("RASPUNS: 12 minute [montaj.txt:L1]", False),
            ("RASPUNS: 12 ore (720 min) [montaj.txt:L1]", True),
            ("RASPUNS: 720 [montaj.txt:L1]", False)],
    "Q01": [("RASPUNS: 24 [manual_convector.txt:L16]", True),
            ("RASPUNS: 24 de luni [manual_convector.txt:L16]", True),
            ("RASPUNS: 24 de zile [manual_convector.txt:L16]", False),
            ("RASPUNS: 24 [manual_convector.txt:L15]", False),
            ("RASPUNS: 12 [manual_convector.txt:L15]", False)],
    "Q02": [("RASPUNS: 10 [livrare.txt:L8]", True),
            ("RASPUNS: 7-10 zile [livrare.txt:L8]", False),
            ("RASPUNS: 3 [livrare.txt:L5]", False)],
    "Q03": [("RASPUNS: 20:00 [anexa_1.txt:L2]", True),
            ("RASPUNS: ora 20.00 [anexa_1.txt:L2]", True),
            ("RASPUNS: ora 20:00 [regulament.txt:L6] [anexa_1.txt:L2]", True),
            ("RASPUNS: 18:00 [regulament.txt:L6]", False),
            ("RASPUNS: 20:00 [regulament.txt:L6]", False)],
    "Q04": [("RASPUNS: NU [regulament_parc.txt:L6]", True),
            ("RASPUNS: NU—sunt interziși [regulament_parc.txt:L6]", True),
            ("RASPUNS: Nume [regulament_parc.txt:L6]", False),
            ("RASPUNS: DA [regulament_parc.txt:L6]", False),
            ("RASPUNS: NU [regulament_parc.txt:L7]", False)],
    "Q05": [("RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1-L15]", True),
            ("RASPUNS: necunoscut. [fisa_tehnica.txt:L5]", True),
            ("RASPUNS: 2 kg [fisa_tehnica.txt:L5]", False),
            ("RASPUNS: NECUNOSCUT", False)],
    "Q06": [("RASPUNS: 5 [manual_dezumidificator.txt:L6]", True),
            ("RASPUNS: −5 °C [manual_dezumidificator.txt:L6]", False),
            ("RASPUNS: –5 [manual_dezumidificator.txt:L6]", False),
            ("RASPUNS: -10 [manual_dezumidificator.txt:L9]", False)],
    "Q07": [("RASPUNS: 5 zile lucrătoare [contract.txt:L8]", True),
            ("RASPUNS: 15 [contract.txt:L5]", False),
            ("RASPUNS: 10 [contract.txt:L9]", False)],
    "Q08": [("RASPUNS: NU [conditii_comanda.txt:L9]", True),
            ("RASPUNS: DA [conditii_comanda.txt:L10]", False)],
}


class TestOracol(unittest.TestCase):
    def test_toate_sarcinile_au_cazuri(self):
        self.assertEqual(set(CAZURI), set(SARCINI))
        for sid, cazuri in CAZURI.items():
            self.assertTrue(any(ok for _, ok in cazuri), sid)
            self.assertTrue(any(not ok for _, ok in cazuri), sid)

    def test_cazuri(self):
        for sid, cazuri in CAZURI.items():
            for raspuns, asteptat in cazuri:
                with self.subTest(sarcina=sid, raspuns=raspuns):
                    self.assertEqual(evalueaza(SARCINI[sid], raspuns)["reusita"], asteptat)

    def test_fara_marcaj_sau_gol(self):
        self.assertFalse(evalueaza(SARCINI["F04"], "30 [politica_v2.txt:L2]")["reusita"])
        self.assertFalse(evalueaza(SARCINI["F04"], None)["reusita"])

    def test_numere(self):
        self.assertEqual(primul_numar(" 2.940 lei"), 2940)
        self.assertEqual(primul_numar(" 7,35"), 7.35)
        self.assertEqual(primul_numar(" -10 °C"), -10)
        self.assertEqual(primul_numar(" 13.0"), 13)


if __name__ == "__main__":
    unittest.main()
