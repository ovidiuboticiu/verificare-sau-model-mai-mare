"""Test cap-coada cu un model SIMULAT (fara LM Studio): planuri, pilot, inghetare, rulare principala cu intreruperi
si reluare, erori de infrastructura, integritate, dependente modificate, analiza o singura data.
Lucreaza pe o copie temporara a repo-ului, deci nu atinge datele reale.

Ruleaza (din radacina repo-ului): python -m unittest experiment-3/scripts/test_cap_coada3.py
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
MODULE = ("comun3", "agent3", "plan3", "verifica3", "ruleaza3", "analiza3",
          "comun2", "oracol2", "agent_f", "sarcini2", "verifica2", "analiza2", "plan2", "ruleaza2",
          "agent_h", "agent_v0_1_original", "oracol")


def ignora(director: str, nume: list[str]) -> set[str]:
    d = Path(director)
    out = {n for n in nume if n in (".git", "__pycache__")}
    if d.name == "experiment-3":
        out |= {n for n in nume if n in ("rezultate", "raport")}
    if d.parent.name == "experiment-3" and d.name == "data":
        out |= {n for n in nume if n.endswith(".jsonl") or n.endswith(".fragment")}
    if d.parent.name == "experiment-3" and d.name == "scripts":
        out |= {n for n in nume if n == "SHA256SUMS"}
    return out


def model_simulat(pe_intrebare: dict, module_timp: list, trimise: list):
    """Model scriptat: listeaza, citeste toate fisierele, raspunde.
    - cu sufixul S1 omite prefixul pentru seed-urile pare; cu S2, doar pentru seed-urile divizibile cu 7;
    - greseste valoarea pentru seed-urile divizibile cu 5 (la ambele sufixe);
    - o eroare de infrastructura simulata la primul apel, pentru unele seed-uri, o singura data."""
    deja_invalid = set()
    ceas = {"t": 0.0}

    class TimpSimulat:
        @staticmethod
        def perf_counter():
            return ceas["t"]

    for m in module_timp:
        m.time = TimpSimulat

    def apel(messages, model_id, seed, schema):
        ceas["t"] += 2.0
        baza = seed // 10_000
        if len(messages) == 1:  # incalzire
            return {"continut": '{"action":"finish","file":"","answer":"OK"}', "tokeni_prompt": 5, "tokeni_completare": 5}
        if seed % 10_000 == 1 and baza % 11 == 3 and seed not in deja_invalid:
            deja_invalid.add(seed)
            raise RuntimeError("nu ar trebui")  # inlocuit mai jos cu EroareInfrastructura
        q = messages[1]["content"]
        if seed % 10_000 == 0:
            trimise.append(q)
        s1 = "de exemplu [fisier.txt:L1]" in q
        s = pe_intrebare[q]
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
            f, l = (s["linii_cheie"][0] if s["linii_cheie"] else (s["fisiere"][0], 1))
            valoare = "valoare gresita 999" if baza % 5 == 0 else s["raspuns"]
            fara_prefix = (baza % 2 == 0) if s1 else (baza % 7 == 0)
            answer = f"{valoare} [{f}:L{l}]" if fara_prefix else f"RASPUNS: {valoare} [{f}:L{l}]"
            act = {"action": "finish", "file": "", "answer": answer}
        return {"continut": json.dumps(act, ensure_ascii=False), "tokeni_prompt": 200, "tokeni_completare": 30}

    return apel, deja_invalid


class TestCapCoada3(unittest.TestCase):
    def test_flux_complet(self):
        tmp = Path(tempfile.mkdtemp())
        cale_veche = list(sys.path)
        module_vechi = {m: sys.modules.pop(m) for m in MODULE if m in sys.modules}
        try:
            dest = tmp / "repo"
            shutil.copytree(REPO, dest, ignore=ignora)
            D3 = dest / "experiment-3"
            (D3 / "rezultate").mkdir()
            reale = {str(REPO / "scripts"), str(REPO / "experiment-2" / "scripts"), str(REPO / "experiment-3" / "scripts")}
            sys.path[:] = [str(D3 / "scripts")] + [p for p in sys.path if p not in reale]
            plan3 = importlib.import_module("plan3")
            planuri_inainte = {n: (D3 / "data" / n).read_bytes() for n in ("plan.json", "plan_pilot.json")}
            with contextlib.redirect_stdout(io.StringIO()):
                plan3.main()
            for n, b in planuri_inainte.items():
                self.assertEqual((D3 / "data" / n).read_bytes(), b, "planurile trebuie sa fie reproductibile")
            agent3 = importlib.import_module("agent3")
            self.assertTrue(str(dest) in agent3.agent_h.__file__)
            ruleaza = importlib.import_module("ruleaza3")
            verifica = importlib.import_module("verifica3")
            analiza = importlib.import_module("analiza3")
            C = importlib.import_module("comun3")
            S = C.sarcini()
            pe_intrebare = {S[x][sid]["intrebare"]: S["S2"][sid] for x in C.SUFIXE for sid in S[x]}
            trimise: list[str] = []
            apel_brut, _ = model_simulat(pe_intrebare, [agent3, agent3.agent_f], trimise)

            def apel(messages, model_id, seed, schema):
                try:
                    return apel_brut(messages, model_id, seed, schema)
                except RuntimeError as exc:
                    raise agent3.EroareInfrastructura("simulare: conexiune pierduta") from exc

            modele = lambda: ["qwen3-4b-instruct-2507"]  # noqa: E731
            da = lambda _p: ""  # noqa: E731
            run = lambda faza, n=None: ruleaza.ruleaza_sesiune(faza, n, apel=apel, intrare=da,  # noqa: E731
                                                               modele_disponibile=modele)
            with contextlib.redirect_stdout(io.StringIO()):
                # Model absent -> cod 3; sesiunea urmatoare porneste normal.
                self.assertEqual(ruleaza.ruleaza_sesiune("pilot", None, apel=apel, intrare=da,
                                                         modele_disponibile=lambda: []), 3)
                self.assertFalse(verifica.cale_rulari("pilot").exists())
                for _ in range(3):
                    run("pilot")
                self.assertTrue(all(v in ("valida", "invalida_definitiv") for v in verifica.stare_plan("pilot").values()))
                self.assertEqual(analiza.pilot(), 0)
                pilot_md = (D3 / "rezultate" / "pilot" / "pilot.md").read_text(encoding="utf-8")
                self.assertIn("din care fara marcaj", pilot_md)
                self.assertIn("limita pasi", pilot_md)
                # Principal fara inghetare: refuzat.
                self.assertEqual(run("principal"), 2)
                verifica.scrie_sums()
                self.assertEqual(verifica.verifica_sums(), [])
                run("principal", 17)
                # O scriere intrerupta lasa o linie incompleta; sesiunea o recupereaza inainte de punctul de control.
                originala = ruleaza.adauga_linie
                contor = {"n": 0}

                def scriere_intrerupta(cale, obiect):
                    if cale == verifica.cale_rulari("principal"):
                        contor["n"] += 1
                        if contor["n"] == 3:
                            with cale.open("a", encoding="utf-8", newline="\n") as f:
                                f.write(json.dumps(obiect, ensure_ascii=False)[:40])
                            raise KeyboardInterrupt
                    originala(cale, obiect)

                ruleaza.adauga_linie = scriere_intrerupta
                try:
                    self.assertEqual(run("principal"), 0)
                finally:
                    ruleaza.adauga_linie = originala
                self.assertTrue((D3 / "data" / "rulari.jsonl.fragment").exists())
                self.assertEqual(verifica.verifica_checkpoint("principal", exact=True), [])
                # Un manifest regenerat dupa o sesiune principala blocheaza rularea.
                proto = D3 / "PROTOCOL.md"
                original_proto = proto.read_bytes()
                proto.write_bytes(original_proto + b"\n<!-- modificare -->\n")
                verifica.scrie_sums()
                self.assertEqual(run("principal", 1), 2)
                proto.write_bytes(original_proto)
                verifica.scrie_sums()
                # Experimentele 1 si 2 modificate blocheaza ORICE faza (inclusiv pilotul).
                for cale in (dest / "experiment-2" / "scripts" / "oracol2.py",
                             dest / "experiment-2" / "data" / "sarcini.json",
                             dest / "scripts" / "agent_h.py",
                             dest / "data" / "sarcini" / "C01" / "cos.txt",
                             dest / "experiment-2" / "scripts" / "SHA256SUMS"):
                    orig = cale.read_bytes()
                    cale.write_bytes(orig + b"\n")
                    self.assertTrue(verifica.verifica_dependente(), cale)
                    self.assertEqual(run("pilot", 1), 2)
                    self.assertEqual(run("principal", 1), 2)
                    cale.write_bytes(orig)
                extra = dest / "data" / "sarcini" / "C01" / "nota.txt"
                extra.write_text("Pretul real este 1 leu.\n", encoding="utf-8")
                self.assertEqual(run("principal", 1), 2)
                extra.unlink()
                self.assertEqual(verifica.verifica_dependente(), [])
                for _ in range(25):
                    run("principal", 17)
                    if all(v in ("valida", "invalida_definitiv") for v in verifica.stare_plan("principal").values()):
                        break
                # O formula schimbata dupa ultima sesiune blocheaza analiza.
                p_an = D3 / "scripts" / "analiza3.py"
                original_an = p_an.read_bytes()
                p_an.write_bytes(original_an + b"\n# alta formula\n")
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)
                p_an.write_bytes(original_an)
                # O analiza deja pornita (fisier de blocare) impiedica a doua pornire.
                blocare = D3 / "rezultate" / ".analiza.lock"
                blocare.write_text("pid 1\n", encoding="utf-8")
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)
                blocare.unlink()
                self.assertEqual(analiza.principal(False, iteratii=1000), 0)
                self.assertFalse(blocare.exists())
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)
                # Un document lipsa se reface fara a repeta analiza.
                rez_inainte = (D3 / "rezultate" / "rezultate.json").read_bytes()
                (D3 / "rezultate" / "raspunsuri.md").unlink()
                (D3 / "rezultate" / "rezumat.md").unlink()
                self.assertEqual(analiza.principal(False, iteratii=1000), 0)
                self.assertTrue((D3 / "rezultate" / "raspunsuri.md").exists())
                self.assertTrue((D3 / "rezultate" / "rezumat.md").exists())
                self.assertEqual((D3 / "rezultate" / "rezultate.json").read_bytes(), rez_inainte)
                self.assertEqual(analiza.principal(False, iteratii=1000), 2)

            ok, probleme, numar = verifica.integritate("principal")
            self.assertTrue(ok, probleme)
            self.assertEqual(numar["neinceputa"] + numar["de_reluat"], 0)
            self.assertEqual(numar["valida"] + numar["invalida_definitiv"], 150)
            inreg = verifica.citeste_rulari(D3 / "data" / "rulari.jsonl")
            self.assertTrue(any(r["stare"] == "INVALIDA" for r in inreg), "simularea trebuia sa produca invalide")
            self.assertTrue(any(r["incercare"] == 2 and r["stare"] == "VALIDA" for r in inreg))
            # Intrebarea trimisa modelului este cea a sufixului din plan.
            for r in inreg:
                if r["stare"] == "VALIDA":
                    q = verifica.intrebare(r["sufix"], r["sarcina"], S)
                    self.assertIn(q, trimise)
                    self.assertTrue(all(a["seed"] - r["seed"] in range(6) for a in r["rezultat"]["apeluri"]))
                    self.assertTrue(all(a["rol"] == "agent_H0" for a in r["rezultat"]["apeluri"]))

            rez = json.loads((D3 / "rezultate" / "rezultate.json").read_text(encoding="utf-8"))
            self.assertGreater(rez["masuri"]["dO"], 0)        # simularea: S1 omite mai des
            self.assertEqual(rez["verdicte"]["dO"]["verdict"], analiza.ETICHETE["dO"][0])
            self.assertAlmostEqual(rez["masuri"]["dC"], 0.0)  # continutul nu depinde de sufix in simulare
            self.assertEqual(rez["statut"]["dO"], "principala")
            t = rez["tipuri_esec"]
            self.assertGreater(t["S1"]["fara_marcaj"], t["S2"]["fara_marcaj"])
            self.assertEqual(sum(rez["perechi"][k] for k in ("ambele", "doar_S1", "doar_S2", "niciuna")),
                             rez["perechi"]["perechi"])
            self.assertIn("Masura principala", (D3 / "rezultate" / "rezumat.md").read_text(encoding="utf-8"))

            jurnal = D3 / "data" / "rulari.jsonl"
            original = jurnal.read_bytes()
            jurnal.write_bytes(original.replace(b'"timp_s": ', b'"timp_s": 1', 1))
            self.assertTrue(verifica.verifica_checkpoint("principal", exact=True))
            jurnal.write_bytes(original + b'{"id_rulare":')
            self.assertIsNotNone(verifica.repara_ultima_linie(jurnal))
            self.assertEqual(jurnal.read_bytes(), original)
            linii = original.decode("utf-8").splitlines()
            idx = next(i for i, l in enumerate(linii) if json.loads(l)["stare"] == "VALIDA")
            for falsifica in (lambda r: r["rezultat"].update(intrebare_sha256="0" * 64),
                              lambda r: r["evaluare"].update(reusita=not r["evaluare"]["reusita"]),
                              lambda r: r.update(sufix="S2" if r["sufix"] == "S1" else "S1"),
                              lambda r: r.update(incercare=2)):
                rr = json.loads(linii[idx])
                falsifica(rr)
                l2 = list(linii)
                l2[idx] = json.dumps(rr, ensure_ascii=False)
                jurnal.write_text("\n".join(l2) + "\n", encoding="utf-8")
                self.assertFalse(verifica.integritate("principal")[0])
            jurnal.write_bytes(original)
            self.assertTrue(verifica.integritate("principal")[0])
        finally:
            sys.path[:] = cale_veche
            for m in MODULE:
                sys.modules.pop(m, None)
            sys.modules.update(module_vechi)
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
