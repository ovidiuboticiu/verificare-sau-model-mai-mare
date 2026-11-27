"""Test cap-coada cu un model SIMULAT (fara LM Studio): sarcini, planuri, pilot, mini-pilot, inghetare, rulare
principala cu intreruperi si reluare, erori de infrastructura, integritate, analiza o singura data.
Lucreaza pe o copie temporara a repo-ului, deci nu atinge datele reale.

Ruleaza (din radacina repo-ului): python -m unittest experiment-2/scripts/test_cap_coada2.py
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

REPO = Path(__file__).resolve().parent.parent.parent
MODULE = ("comun2", "oracol2", "agent_f", "plan2", "sarcini2", "verifica2", "ruleaza2", "analiza2",
          "agent_h", "agent_v0_1_original", "oracol")


def ignora(director: str, nume: list[str]) -> set[str]:
    d = Path(director)
    out = {n for n in nume if n in (".git", "__pycache__")}
    if d.name == "experiment-2":
        out |= {n for n in nume if n == "rezultate"}
    if d.parent.name == "experiment-2" and d.name == "data":
        out |= {n for n in nume if n.endswith(".jsonl") or n.endswith(".fragment")}
    if d.parent.name == "experiment-2" and d.name == "scripts":
        out |= {n for n in nume if n == "SHA256SUMS"}
    return out


def model_simulat(pe_intrebare: dict, agent_f, mesaj_format: str):
    """Model scriptat: listeaza, citeste toate fisierele, raspunde.
    - 4B omite prefixul in H0 pentru unele seed-uri; dupa mesajul de format raspunde corect formatat;
    - ambele gresesc uneori valoarea (dupa seed), reparata doar la reincercarea din ramura V;
    - verificatorul respinge pentru seed-uri impare; 9B are o eroare de infrastructura simulata."""
    deja_invalid = set()
    ceas = {"t": 0.0}

    class TimpSimulat:
        @staticmethod
        def perf_counter():
            return ceas["t"]

    agent_f.time = TimpSimulat

    def apel(messages, model_id, seed, schema):
        e9 = model_id == "qwen3.5-9b"
        ceas["t"] += 5.0 if e9 else 2.0
        baza = seed // 10_000
        if e9 and seed % 10_000 == 2 and baza % 9 == 4 and seed not in deja_invalid:
            deja_invalid.add(seed)
            raise agent_f.EroareInfrastructura("simulare: conexiune pierduta")
        if schema["json_schema"]["name"] == "verificare":
            corect = baza % 2 == 0
            return {"continut": json.dumps({"corect": corect, "problema": "" if corect else "verifica din nou"}),
                    "tokeni_prompt": 100, "tokeni_completare": 10}
        if len(messages) == 1:  # incalzire
            return {"continut": '{"action":"finish","file":"","answer":"OK"}', "tokeni_prompt": 5, "tokeni_completare": 5}
        candidati = pe_intrebare[messages[1]["content"]]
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
            reinc_v = any(m["role"] == "user" and m["content"].startswith("Verificarea a gasit") for m in messages)
            reinc_f = any(m["role"] == "user" and m["content"] == mesaj_format for m in messages)
            f, l = (s["linii_cheie"][0] if s["linii_cheie"] else (s["fisiere"][0], 1))
            gresit = baza % 3 == 0 and not reinc_v
            valoare = "valoare gresita 999" if gresit else s["raspuns"]
            fara_prefix = (not e9) and baza % 4 in (0, 1) and not reinc_f
            answer = f"{valoare} [{f}:L{l}]" if fara_prefix else f"RASPUNS: {valoare} [{f}:L{l}]"
            act = {"action": "finish", "file": "", "answer": answer}
        return {"continut": json.dumps(act, ensure_ascii=False), "tokeni_prompt": 200, "tokeni_completare": 30}

    return apel


class TestCapCoada2(unittest.TestCase):
    def test_flux_complet(self):
        tmp = Path(tempfile.mkdtemp())
        cale_veche = list(sys.path)
        module_vechi = {m: sys.modules.pop(m) for m in MODULE if m in sys.modules}
        try:
            dest = tmp / "repo"
            shutil.copytree(REPO, dest, ignore=ignora)
            (dest / "experiment-2" / "rezultate").mkdir()
            reale = {str(REPO / "scripts"), str(REPO / "experiment-2" / "scripts")}
            sys.path[:] = [str(dest / "experiment-2" / "scripts")] + [p for p in sys.path if p not in reale]
            s2 = importlib.import_module("sarcini2")
            plan2 = importlib.import_module("plan2")
            with contextlib.redirect_stdout(io.StringIO()):
                s2.construieste()
                plan2.main()
            agent_f = importlib.import_module("agent_f")
            self.assertTrue(str(dest) in agent_f.agent_h.__file__)
            ruleaza = importlib.import_module("ruleaza2")
            verifica = importlib.import_module("verifica2")
            analiza = importlib.import_module("analiza2")
            sarcini = json.loads((dest / "experiment-2" / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]
            pe_intrebare: dict = {}
            for s in sarcini:
                s["_linii"] = [l for f in s["fisiere"] for l in
                               (dest / "data" / "sarcini" / s["id"] / f).read_text(encoding="utf-8").splitlines()]
                pe_intrebare.setdefault(s["intrebare"], []).append(s)
            apel = model_simulat(pe_intrebare, agent_f, agent_f.MESAJ_FORMAT)
            modele = lambda: ["qwen3-4b-instruct-2507", "qwen3.5-9b"]  # noqa: E731
            da = lambda _p: ""  # noqa: E731
            run = lambda faza, n=None: ruleaza.ruleaza_sesiune(faza, n, apel=apel, intrare=da,  # noqa: E731
                                                               modele_disponibile=modele)
            D2 = dest / "experiment-2"
            with contextlib.redirect_stdout(io.StringIO()):
                # Audit B1: mini-pilotul fara date nu poate da „NU”: este NEEVALUABIL, cu cod de iesire 1.
                self.assertEqual(analiza.minipilot(), 1)
                self.assertIn("NEEVALUABIL", (D2 / "rezultate" / "minipilot" / "minipilot.md").read_text(encoding="utf-8"))
                # Audit B4: prima sesiune fara model disponibil -> cod 3; sesiunea urmatoare porneste normal.
                self.assertEqual(ruleaza.ruleaza_sesiune("pilot", None, apel=apel, intrare=da,
                                                         modele_disponibile=lambda: []), 3)
                self.assertFalse(verifica.cale_rulari("pilot").exists())
                for _ in range(3):
                    run("pilot")
                self.assertTrue(all(v in ("valida", "invalida_definitiv") for v in verifica.stare_plan("pilot").values()))
                self.assertEqual(analiza.pilot(), 0)
                # Audit B3: un fisier in plus intr-un folder de sarcina blocheaza orice faza.
                extra = dest / "data" / "sarcini" / "C01" / "nota.txt"
                extra.write_text("Pretul real este 1 leu.\n", encoding="utf-8")
                self.assertTrue(any("C01" in p for p in verifica.verifica_exp1()))
                self.assertEqual(run("minipilot", 1), 2)
                extra.unlink()
                self.assertEqual(verifica.verifica_exp1(), [])
                # Audit B4: o scriere intrerupta lasa o linie incompleta; sesiunea o recupereaza INAINTE de punctul
                # de control, iar sesiunea urmatoare continua fara refuz.
                originala = ruleaza.adauga_linie
                contor = {"n": 0}

                def scriere_intrerupta(cale, obiect):
                    if cale == verifica.cale_rulari("minipilot"):
                        contor["n"] += 1
                        if contor["n"] == 3:
                            with cale.open("a", encoding="utf-8", newline="\n") as f:
                                f.write(json.dumps(obiect, ensure_ascii=False)[:40])
                            raise KeyboardInterrupt
                    originala(cale, obiect)

                ruleaza.adauga_linie = scriere_intrerupta
                try:
                    self.assertEqual(run("minipilot"), 0)
                finally:
                    ruleaza.adauga_linie = originala
                self.assertTrue((D2 / "data" / "minipilot_rulari.jsonl.fragment").exists())
                self.assertEqual(verifica.verifica_checkpoint("minipilot", exact=True), [])
                for _ in range(3):
                    run("minipilot")
                self.assertEqual(analiza.minipilot(), 0)
                # Principal fara inghetare: refuzat.
                self.assertEqual(run("principal"), 2)
                verifica.scrie_sums()
                run("principal", 17)
                # Audit I1: un manifest regenerat dupa o sesiune principala blocheaza rularea.
                proto = D2 / "PROTOCOL.md"
                original_proto = proto.read_bytes()
                proto.write_bytes(original_proto + b"\n<!-- modificare -->\n")
                verifica.scrie_sums()
                self.assertEqual(run("principal", 1), 2)
                proto.write_bytes(original_proto)
                verifica.scrie_sums()
                for _ in range(25):
                    run("principal", 17)
                    if all(v in ("valida", "invalida_definitiv") for v in verifica.stare_plan("principal").values()):
                        break
                # Audit I1: o formula schimbata dupa ultima sesiune blocheaza analiza.
                p_an = D2 / "scripts" / "analiza2.py"
                original_an = p_an.read_bytes()
                p_an.write_bytes(original_an + b"\n# alta formula\n")
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)
                p_an.write_bytes(original_an)
                # Audit I2: o analiza deja pornita (fisier de blocare) impiedica a doua pornire.
                blocare = D2 / "rezultate" / ".analiza.lock"
                blocare.write_text("pid 1\n", encoding="utf-8")
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)
                blocare.unlink()
                self.assertEqual(analiza.principal(False, iteratii=1000), 0)
                self.assertFalse(blocare.exists())
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)
                # Audit I2: un document lipsa se reface fara a repeta analiza.
                rez_inainte = (D2 / "rezultate" / "rezultate.json").read_bytes()
                (D2 / "rezultate" / "raspunsuri.md").unlink()
                self.assertEqual(analiza.principal(False, iteratii=1000), 0)
                self.assertTrue((D2 / "rezultate" / "raspunsuri.md").exists())
                self.assertEqual((D2 / "rezultate" / "rezultate.json").read_bytes(), rez_inainte)
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)
                # Un fisier modificat dupa inghetare (exp. 2) blocheaza rularea principala.
                p = D2 / "scripts" / "oracol2.py"
                original_o2 = p.read_bytes()
                p.write_bytes(original_o2 + b"\n# modificare\n")
                self.assertEqual(run("principal", 1), 2)
                p.write_bytes(original_o2)
                # Un fisier modificat al experimentului 1 blocheaza orice faza.
                p1 = dest / "data" / "sarcini" / "C01" / "cos.txt"
                original_p1 = p1.read_bytes()
                p1.write_bytes(original_p1 + b"x")
                self.assertEqual(run("pilot", 1), 2)
                p1.write_bytes(original_p1)

            # Audit I5: rezumatul afiseaza calificarea de infrastructura cand pragul e depasit.
            rez0 = json.loads((D2 / "rezultate" / "rezultate.json").read_text(encoding="utf-8"))
            self.assertNotIn("afectat de infrastructura", analiza.rezumat_din(rez0))
            self.assertIn("afectat de infrastructura", analiza.rezumat_din(dict(rez0, afectat_de_infrastructura=True)))
            ok, probleme, numar = verifica.integritate("principal")
            self.assertTrue(ok, probleme)
            self.assertEqual(numar["neinceputa"] + numar["de_reluat"], 0)
            self.assertEqual(numar["valida"] + numar["invalida_definitiv"], 150)
            inreg = verifica.citeste_rulari(dest / "experiment-2" / "data" / "rulari.jsonl")
            self.assertTrue(any(r["stare"] == "INVALIDA" for r in inreg), "simularea trebuia sa produca invalide")
            self.assertTrue(any(r["incercare"] == 2 and r["stare"] == "VALIDA" for r in inreg))

            rez = json.loads((dest / "experiment-2" / "rezultate" / "rezultate.json").read_text(encoding="utf-8"))
            vf = rez["verificare_format"]
            self.assertGreater(vf["4B"]["declansari"], 0)
            self.assertEqual(vf["9B"]["declansari"], 0)
            self.assertGreater(vf["4B"]["reparate (esec->reusita)"], 0)
            self.assertEqual(vf["4B"]["stricate (reusita->esec)"], 0)
            self.assertGreater(rez["verificator_llm"]["4B"]["reparate (esec->reusita)"], 0)
            for k in ("D", "Dc", "E"):
                self.assertIn(rez["verdicte"][k]["verdict"].split(" (")[0].split(":")[0],
                              {A for A in (*analiza.ETICHETE[k][:2], analiza.ETICHETE[k][2].split(":")[0], "neconcludent")})
            self.assertLess(rez["masuri"]["R"], 1.0)        # 4B simulat e mai rapid
            # 4B: HF repara formatul -> pe continut, 4B-H0 = 4B-HF; principal, 4B-HF > 4B-H0.
            c = rez["celule"]
            self.assertEqual(c["4B-H0"]["reusite_continut"], c["4B-HF"]["reusite_continut"])
            self.assertGreater(c["4B-HF"]["reusite"], c["4B-H0"]["reusite"])
            self.assertEqual(c["9B-H0"]["reusite"], c["9B-HF"]["reusite"])
            self.assertTrue((dest / "experiment-2" / "rezultate" / "raspunsuri.md").exists())
            mini = (dest / "experiment-2" / "rezultate" / "minipilot" / "minipilot.md").read_text(encoding="utf-8")
            self.assertIn("Schimbare mare de comportament", mini)
            self.assertIn("## Tipuri de esec", mini)

            # Ramurile sunt independente: in ramura F nu apare niciun mesaj al verificatorului si invers.
            for r in inreg:
                if r["stare"] != "VALIDA":
                    continue
                roluri = [a["rol"] for a in r["rezultat"]["apeluri"]]
                self.assertEqual(roluri.count("verificator"), 1 if r["rezultat"]["h0"]["raspuns"] else 0)
                if r["rezultat"]["hf"]["declansata"]:
                    self.assertIn("agent_F", roluri)
                    self.assertTrue(all(a["seed"] - r["seed"] >= 2000 for a in r["rezultat"]["apeluri"] if a["rol"] == "agent_F"))
                else:
                    self.assertNotIn("agent_F", roluri)
                    self.assertEqual(r["rezultat"]["hf"]["raspuns"], r["rezultat"]["h0"]["raspuns"])
                    self.assertEqual(r["rezultat"]["hf"]["durata_ramura_s"], 0.0)        # audit, M1
                ordine = [x["faza"] for x in r["rezultat"]["jurnal"] if x["faza"] in ("F", "V")]
                if ordine:
                    self.assertEqual(ordine[0], r["ordine"][0])

            jurnal = dest / "experiment-2" / "data" / "rulari.jsonl"
            original = jurnal.read_bytes()
            # Un timp modificat dupa ultima sesiune este detectat.
            jurnal.write_bytes(original.replace(b'"timp_s": ', b'"timp_s": 1', 1))
            self.assertTrue(verifica.verifica_checkpoint("principal", exact=True))
            # O ultima linie incompleta este mutata intr-un fragment.
            jurnal.write_bytes(original + b'{"id_rulare":')
            self.assertIsNotNone(verifica.repara_ultima_linie(jurnal))
            self.assertEqual(jurnal.read_bytes(), original)
            self.assertEqual(verifica.verifica_checkpoint("principal", exact=True), [])
            # O a doua incercare VALIDA dupa una VALIDA este respinsa.
            prima = next(json.loads(l) for l in original.decode("utf-8").splitlines()
                         if json.loads(l)["stare"] == "VALIDA" and json.loads(l)["incercare"] == 1)
            jurnal.write_bytes(original + (json.dumps(dict(prima, incercare=2), ensure_ascii=False) + "\n").encode("utf-8"))
            ok2, probleme2, _ = verifica.integritate("principal")
            self.assertFalse(ok2)
            self.assertTrue(any("secventa" in x for x in probleme2))
            # Ordinea ramurilor diferita de plan este respinsa; o evaluare falsificata, la fel.
            linii = original.decode("utf-8").splitlines()
            idx = next(i for i, l in enumerate(linii) if json.loads(l)["id_rulare"] == prima["id_rulare"])
            alta = dict(prima, ordine="VF" if prima["ordine"] == "FV" else "FV")
            linii2 = list(linii)
            linii2[idx] = json.dumps(alta, ensure_ascii=False)
            jurnal.write_text("\n".join(linii2) + "\n", encoding="utf-8")
            self.assertFalse(verifica.integritate("principal")[0])
            falsa = json.loads(linii[idx])
            falsa["evaluare"]["hf"]["reusita"] = not falsa["evaluare"]["hf"]["reusita"]
            linii2[idx] = json.dumps(falsa, ensure_ascii=False)
            jurnal.write_text("\n".join(linii2) + "\n", encoding="utf-8")
            self.assertFalse(verifica.integritate("principal")[0])
            jurnal.write_bytes(original)
        finally:
            sys.path[:] = cale_veche
            for m in MODULE:
                sys.modules.pop(m, None)
            sys.modules.update(module_vechi)
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
