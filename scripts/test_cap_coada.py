"""Test cap-coada cu un model SIMULAT (fara LM Studio): plan, pilot, inghetare, rulare principala cu
intreruperi si reluare, o eroare de infrastructura, integritate, analiza. Lucreaza pe o copie temporara a
repo-ului, deci nu atinge datele reale.

Ruleaza: python -m unittest scripts/test_cap_coada.py
"""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def model_simulat(sarcini_pe_intrebare: dict, agent_h):
    """Un 'model' scriptat: listeaza, citeste toate fisierele, raspunde; greseste uneori (dupa seed)."""
    deja_invalid = set()
    ceas = {"t": 0.0}

    class TimpSimulat:  # ceas simulat: 4B = 2 s pe apel, 9B = 5 s pe apel
        @staticmethod
        def perf_counter():
            return ceas["t"]

    agent_h.time = TimpSimulat

    def apel(messages, model_id, seed, schema):
        ceas["t"] += 5.0 if model_id == "qwen3.5-9b" else 2.0
        if model_id == "qwen3.5-9b" and seed % 10_000 == 2 and (seed // 10_000) % 9 == 4 and seed not in deja_invalid:
            deja_invalid.add(seed)
            raise agent_h.EroareInfrastructura("simulare: conexiune pierduta")
        if schema["json_schema"]["name"] == "verificare":
            corect = (seed // 10_000) % 2 == 0
            return {"continut": json.dumps({"corect": corect, "problema": "" if corect else "verifica din nou"}),
                    "tokeni_prompt": 100, "tokeni_completare": 10}
        if len(messages) == 1:  # incalzire
            return {"continut": '{"action":"finish","file":"","answer":"OK"}', "tokeni_prompt": 5, "tokeni_completare": 5}
        candidati = sarcini_pe_intrebare[messages[1]["content"]]
        # C04 si C05 au aceeasi intrebare: se alege sarcina dupa continutul fisierelor deja citite.
        text_citit = " ".join(m["content"] for m in messages if m["role"] == "user")
        s = max(candidati, key=lambda c: sum(linie in text_citit for linie in c["_linii"]))
        citite, lista = set(), None
        for m in messages:
            if m["role"] == "user" and m["content"].startswith("REZULTAT INSTRUMENT list_files"):
                lista = json.loads(m["content"].split(": ", 1)[1].split("\n")[0])["files"]
            if m["role"] == "user" and m["content"].startswith("REZULTAT INSTRUMENT read_file"):
                citite.add(json.loads(m["content"].split(": ", 1)[1].split("\nAcum")[0])["file"])
        if lista is None:
            act = {"action": "list_files", "file": "", "answer": ""}
        elif set(lista) - citite:
            act = {"action": "read_file", "file": sorted(set(lista) - citite)[0], "answer": ""}
        else:
            reincercare = any(m["role"] == "user" and m["content"].startswith("Verificarea a gasit") for m in messages)
            if s["linii_cheie"]:
                f, l = s["linii_cheie"][0]
            else:
                f, l = s["fisiere"][0], 1
            gresit = (seed // 10_000) % 3 == 0 and not reincercare
            valoare = "valoare gresita 999" if gresit else s["raspuns"]
            act = {"action": "finish", "file": "", "answer": f"RASPUNS: {valoare} [{f}:L{l}]"}
        return {"continut": json.dumps(act, ensure_ascii=False), "tokeni_prompt": 200, "tokeni_completare": 30}

    return apel


class TestCapCoada(unittest.TestCase):
    def test_flux_complet(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            dest = tmp / "repo"
            shutil.copytree(REPO, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", "rezultate",
                                                                        "*.jsonl", "SHA256SUMS"))
            (dest / "rezultate").mkdir()
            sys.path.insert(0, str(dest / "scripts"))
            for mod in ("agent_v0_1_original", "oracol", "verifica", "agent_h", "ruleaza", "analiza",
                        "plan", "construieste_sarcini"):
                sys.modules.pop(mod, None)
            cs = importlib.import_module("construieste_sarcini")
            plan = importlib.import_module("plan")
            with contextlib.redirect_stdout(io.StringIO()):
                cs.construieste()
                plan.main()
            agent_h = importlib.import_module("agent_h")
            ruleaza = importlib.import_module("ruleaza")
            verifica = importlib.import_module("verifica")
            analiza = importlib.import_module("analiza")
            sarcini = json.loads((dest / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]
            pe_intrebare: dict = {}
            for s in sarcini:
                s["_linii"] = [l for f in s["fisiere"] for l in
                               (dest / "data" / "sarcini" / s["id"] / f).read_text(encoding="utf-8").splitlines()]
                pe_intrebare.setdefault(s["intrebare"], []).append(s)
            self.assertEqual(len(pe_intrebare["".join(s["intrebare"] for s in sarcini if s["id"] == "C04")]), 2)
            apel = model_simulat(pe_intrebare, agent_h)
            modele = lambda: ["qwen3-4b-instruct-2507", "qwen3.5-9b"]  # noqa: E731
            da = lambda _p: "da"  # noqa: E731
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                # Pilot (neinghetat): permis, cu avertisment.
                ruleaza.ruleaza_sesiune("pilot", None, apel=apel, intrare=da, modele_disponibile=modele)
                self.assertEqual(analiza.pilot(), 0)
                # Principal fara inghetare: refuzat.
                self.assertEqual(ruleaza.ruleaza_sesiune("principal", None, apel=apel, intrare=da,
                                                         modele_disponibile=modele), 2)
                verifica.scrie_sums()
                # Sesiuni scurte, cu reluare.
                for _ in range(20):
                    ruleaza.ruleaza_sesiune("principal", 17, apel=apel, intrare=da, modele_disponibile=modele)
                    st = verifica.stare_plan("principal")
                    if all(v in ("valida", "invalida_definitiv") for v in st.values()):
                        break
                # Analiza: o singura data.
                self.assertEqual(analiza.principal(False), 0)
                self.assertEqual(analiza.principal(False), 2)
                # Un fisier modificat dupa inghetare blocheaza rularea.
                p = dest / "scripts" / "oracol.py"
                p.write_text(p.read_text(encoding="utf-8") + "\n# modificare\n", encoding="utf-8")
                self.assertEqual(ruleaza.ruleaza_sesiune("principal", 1, apel=apel, intrare=da,
                                                         modele_disponibile=modele), 2)
            ok, probleme, numar = verifica.integritate("principal")
            self.assertTrue(ok, probleme)
            self.assertEqual(numar["neinceputa"] + numar["de_reluat"], 0)
            self.assertEqual(numar["valida"] + numar["invalida_definitiv"], 150)
            inreg = verifica.citeste_rulari(dest / "data" / "rulari.jsonl")
            self.assertTrue(any(r["stare"] == "INVALIDA" for r in inreg), "simularea trebuia sa produca invalide")
            self.assertTrue(any(r["incercare"] == 2 and r["stare"] == "VALIDA" for r in inreg))
            rez = json.loads((dest / "rezultate" / "rezultate.json").read_text(encoding="utf-8"))
            self.assertIn(rez["verdict_reusita"].split(" (")[0],
                          {"verificarea castiga", "modelul mai mare castiga", "practic echivalente", "neconcludent"})
            self.assertIsNotNone(rez["masuri"]["R"])
            self.assertLess(rez["masuri"]["R"], 1.0)   # 4B simulat e mai rapid
            # H1 a reparat raspunsuri gresite in simulare.
            self.assertGreater(rez["verificator"]["4B"]["reparate (esec->reusita)"], 0)
            sesiuni = verifica.citeste_rulari(dest / "data" / "sesiuni.jsonl")
            self.assertTrue(all("sha256_rulari" in s and "octeti_rulari" in s for s in sesiuni))
            # Simulatorul alege corect intre C04 (12 bucati -> DA) si C05 (10 bucati -> NU) pe traseul corect.
            for r in inreg:
                if r["stare"] == "VALIDA" and r["sarcina"] in ("C04", "C05") and r["rezultat"]["h1"]["raspuns"]:
                    asteptat = "DA" if r["sarcina"] == "C04" else "NU"
                    if "999" not in r["rezultat"]["h1"]["raspuns"]:
                        self.assertIn(asteptat, r["rezultat"]["h1"]["raspuns"])
            jurnal = dest / "data" / "rulari.jsonl"
            original = jurnal.read_bytes()
            # A10: un timp modificat dupa ultima sesiune este detectat.
            jurnal.write_bytes(original.replace(b'"timp_s": ', b'"timp_s": 1', 1))
            self.assertTrue(verifica.verifica_checkpoint("principal", exact=True))
            self.assertTrue(verifica.verifica_checkpoint("principal", exact=False))
            # A11: o ultima linie incompleta este mutata intr-un fragment, iar jurnalul ramane citibil.
            jurnal.write_bytes(original + b'{"id_rulare":')
            self.assertIsNotNone(verifica.repara_ultima_linie(jurnal))
            self.assertEqual(jurnal.read_bytes(), original)
            self.assertEqual(verifica.verifica_checkpoint("principal", exact=True), [])
            # A09: o a doua incercare VALIDA dupa una VALIDA este respinsa de integritate.
            prima = next(json.loads(l) for l in original.decode("utf-8").splitlines()
                         if json.loads(l)["stare"] == "VALIDA" and json.loads(l)["incercare"] == 1)
            prima["incercare"] = 2
            jurnal.write_bytes(original + (json.dumps(prima, ensure_ascii=False) + "\n").encode("utf-8"))
            ok2, probleme2, _ = verifica.integritate("principal")
            self.assertFalse(ok2)
            self.assertTrue(any("secventa" in x for x in probleme2))
            # A09: un model_id diferit de plan este respins.
            alta = dict(prima, incercare=1, model_id="alt-model")
            linii = original.decode("utf-8").splitlines()
            idx = next(i for i, l in enumerate(linii) if json.loads(l)["id_rulare"] == prima["id_rulare"])
            linii[idx] = json.dumps(alta, ensure_ascii=False)
            jurnal.write_text("\n".join(linii) + "\n", encoding="utf-8")
            self.assertFalse(verifica.integritate("principal")[0])
            jurnal.write_bytes(original)
        finally:
            sys.path.remove(str(tmp / "repo" / "scripts")) if str(tmp / "repo" / "scripts") in sys.path else None
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
