"""Test cap-coada cu un model SIMULAT (fara LM Studio): planuri, pilot, inghetare, rulare principala cu intreruperi
si reluare, erori de infrastructura, integritate, dependente modificate, rezervari exclusive, analiza o singura data.
Lucreaza pe o copie temporara a repo-ului, deci nu atinge datele reale. Cazurile din auditul unic sunt marcate
(B1-B3, I1-I6, M5, M6).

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


class Prabusire(BaseException):
    """Simuleaza oprirea brusca a procesului (nu este KeyboardInterrupt: sesiunea nu se inchide)."""


def ignora(director: str, nume: list[str]) -> set[str]:
    d = Path(director)
    out = {n for n in nume if n in (".git", "__pycache__")}
    if d.name == "experiment-3":
        out |= {n for n in nume if n in ("rezultate", "raport")}
    if d.parent.name == "experiment-3" and d.name == "data":
        out |= {n for n in nume if n.endswith(".jsonl") or n.endswith(".fragment") or n.endswith(".lock")}
    if d.parent.name == "experiment-3" and d.name == "scripts":
        out |= {n for n in nume if n == "SHA256SUMS"}
    return out


def model_simulat(pe_intrebare: dict, module_timp: list, trimise: list, mereu_invalid: set, carlig: dict):
    """Model scriptat: listeaza, citeste toate fisierele, raspunde.
    - cu sufixul S1 omite prefixul pentru seed-urile pare; cu S2, doar pentru seed-urile divizibile cu 7;
    - greseste valoarea pentru seed-urile divizibile cu 5 (la ambele sufixe);
    - eroare de infrastructura la al doilea apel, pentru unele seed-uri, o singura data;
    - pentru seed-urile din `mereu_invalid`, cu S1, eroare la fiecare incercare (invalida definitiv);
    - `carlig["f"]`, daca exista, se apeleaza inaintea fiecarui apel al agentului (pentru lansari concurente)."""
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
        if carlig.get("f"):
            f = carlig.pop("f")
            f()
        q = messages[1]["content"]
        if seed % 10_000 == 0:
            trimise.append(q)
        s1 = "de exemplu [fisier.txt:L1]" in q
        if seed % 10_000 == 1 and ((baza % 11 == 3 and seed not in deja_invalid) or (s1 and baza * 10_000 in mereu_invalid)):
            deja_invalid.add(seed)
            raise RuntimeError("simulare")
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

    return apel


class TestCapCoada3(unittest.TestCase):
    def test_flux_complet(self):
        tmp = Path(tempfile.mkdtemp())
        cale_veche = list(sys.path)
        module_vechi = {m: sys.modules.pop(m) for m in MODULE if m in sys.modules}
        try:
            self._flux(tmp)
        finally:
            sys.path[:] = cale_veche
            for m in MODULE:
                sys.modules.pop(m, None)
            sys.modules.update(module_vechi)
            shutil.rmtree(tmp, ignore_errors=True)

    def _flux(self, tmp: Path):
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
        # Audit, M6: apartenenta la copie se compara pe cai rezolvate (alias-uri ale directorului temporar).
        self.assertTrue(Path(agent3.agent_h.__file__).resolve().is_relative_to(dest.resolve()))
        ruleaza = importlib.import_module("ruleaza3")
        verifica = importlib.import_module("verifica3")
        analiza = importlib.import_module("analiza3")
        C = importlib.import_module("comun3")
        S = C.sarcini()
        pe_intrebare = {S[x][sid]["intrebare"]: S["S2"][sid] for x in C.SUFIXE for sid in S[x]}
        trimise: list[str] = []
        plan_pilot = json.loads((D3 / "data" / "plan_pilot.json").read_text(encoding="utf-8"))
        seed_inv = plan_pilot["blocuri"][0]["rulari"][0]["seed"]
        carlig: dict = {}
        apel_brut = model_simulat(pe_intrebare, [agent3, agent3.agent_f], trimise, {seed_inv}, carlig)

        def apel(messages, model_id, seed, schema):
            try:
                return apel_brut(messages, model_id, seed, schema)
            except RuntimeError as exc:
                raise agent3.EroareInfrastructura("simulare: conexiune pierduta") from exc

        modele = lambda: ["qwen3-4b-instruct-2507"]  # noqa: E731
        da = lambda _p: ""  # noqa: E731
        run = lambda faza, n=None: ruleaza.ruleaza_sesiune(faza, n, apel=apel, intrare=da,  # noqa: E731
                                                           modele_disponibile=modele)
        complet = lambda faza: all(v in ("valida", "invalida_definitiv")  # noqa: E731
                                   for v in verifica.stare_plan(faza).values())
        J = verifica.cale_rulari("principal")
        with contextlib.redirect_stdout(io.StringIO()):
            # ---- B1: raportul pilotului cere date validate si un plan incheiat.
            self.assertEqual(analiza.pilot(), 2)                     # jurnal absent, nicio sesiune
            self.assertFalse((D3 / "rezultate" / "pilot" / "pilot.md").exists())
            self.assertEqual(ruleaza.ruleaza_sesiune("pilot", None, apel=apel, intrare=da,
                                                     modele_disponibile=lambda: []), 3)    # model absent
            self.assertFalse(verifica.cale_rulari("pilot").exists())
            self.assertEqual(analiza.pilot(), 1)                     # sesiune inchisa, plan neinceput: INCOMPLET
            run("pilot", 10)
            self.assertEqual(analiza.pilot(), 1)                     # pilot intrerupt
            self.assertIn("INCOMPLET", (D3 / "rezultate" / "pilot" / "pilot.md").read_text(encoding="utf-8"))
            jp = verifica.cale_rulari("pilot")
            orig_jp = jp.read_bytes()
            jp.write_bytes(orig_jp.replace(b'"timp_s": ', b'"timp_s": 1', 1))
            self.assertEqual(analiza.pilot(), 2)                     # jurnal modificat dupa inchidere
            jp.write_bytes(orig_jp)
            o2 = dest / "experiment-2" / "scripts" / "oracol2.py"
            orig_o2 = o2.read_bytes()
            o2.write_bytes(orig_o2 + b"\n# oracol schimbat\n")
            self.assertEqual(analiza.pilot(), 2)                     # oracol schimbat
            o2.write_bytes(orig_o2)
            # B2: manifestul schimbat in timpul unei sesiuni este detectat la inchidere.
            carlig["f"] = verifica.scrie_sums
            self.assertEqual(run("pilot", 3), 1)
            (D3 / "scripts" / "SHA256SUMS").unlink()
            for _ in range(5):
                run("pilot")
                if complet("pilot"):
                    break
            self.assertTrue(complet("pilot"))
            self.assertIn("invalida_definitiv", verifica.stare_plan("pilot").values())
            self.assertEqual(analiza.pilot(), 0)                     # complet, cu o invalida definitiv
            pilot_md = (D3 / "rezultate" / "pilot" / "pilot.md").read_text(encoding="utf-8")
            self.assertNotIn("INCOMPLET", pilot_md)
            self.assertIn("din care fara marcaj", pilot_md)
            self.assertIn("simulare: conexiune pierduta", pilot_md)  # invalida definitiv listata cu motivul

            # ---- Principal fara inghetare: refuzat.
            self.assertEqual(run("principal"), 2)
            verifica.scrie_sums()
            self.assertEqual(verifica.verifica_sums(), [])
            run("principal", 17)

            # ---- I6: o a doua sesiune a aceleiasi faze, lansata in timpul primei, se opreste fara apel si fara linie.
            rezultate_imbricate: list[int] = []
            carlig["f"] = lambda: rezultate_imbricate.append(run("principal"))
            n_inainte = len(verifica.citeste_rulari(J))
            self.assertEqual(run("principal", 1), 0)
            self.assertEqual(rezultate_imbricate, [2])
            self.assertEqual(len(verifica.citeste_rulari(J)), n_inainte + 1)
            # Rezervare ramasa dupa o oprire brusca: refuz explicit, pana la stergerea manuala.
            rez_ses = verifica.cale_rezervare_sesiune("principal")
            rez_ses.write_text("pid 1 jeton vechi\n", encoding="utf-8")
            self.assertEqual(run("principal", 1), 2)
            rez_ses.unlink()

            # ---- Scriere intrerupta: fragmentul se recupereaza inainte de punctul de control.
            originala = ruleaza.adauga_linie
            contor = {"n": 0}

            def scriere_intrerupta(cale, obiect):
                if cale == J:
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

            # ---- B2: oprire brusca imediat dupa prima linie completa (fara linie de inchidere).
            def prabusire(cale, obiect):
                originala(cale, obiect)
                if cale == J:
                    raise Prabusire()

            ruleaza.adauga_linie = prabusire
            try:
                with self.assertRaises(Prabusire):
                    run("principal")
            finally:
                ruleaza.adauga_linie = originala
            n_dupa_prabusire = len(verifica.citeste_rulari(J))
            proto = D3 / "PROTOCOL.md"
            original_proto = proto.read_bytes()
            proto.write_bytes(original_proto + b"\n<!-- versiunea B -->\n")
            verifica.scrie_sums()
            self.assertEqual(run("principal", 1), 2)                 # reluare sub B: oprita inainte de orice apel
            self.assertEqual(len(verifica.citeste_rulari(J)), n_dupa_prabusire)
            proto.write_bytes(original_proto)
            verifica.scrie_sums()
            self.assertEqual(run("principal", 1), 0)                 # reluare sub A: progresul se pastreaza
            self.assertEqual(len(verifica.citeste_rulari(J)), n_dupa_prabusire + 1)
            ok_b2, p_b2, _ = verifica.integritate("principal")
            self.assertTrue(ok_b2, p_b2)
            # O linie a unei sesiuni fara inregistrare de pornire este respinsa.
            orig_j = J.read_bytes()
            linie = json.loads(orig_j.decode("utf-8").splitlines()[-1])
            J.write_bytes(orig_j + (json.dumps(dict(linie, sesiune="S_fara_pornire", incercare=2, stare="VALIDA"),
                                               ensure_ascii=False) + "\n").encode("utf-8"))
            self.assertTrue(any("pornire" in x for x in verifica.integritate("principal")[1]))
            J.write_bytes(orig_j)

            # ---- Dependente modificate (inclusiv planurile exp. 1, audit I1): orice faza si generatorul refuza.
            for cale in (dest / "experiment-2" / "scripts" / "oracol2.py",
                         dest / "experiment-2" / "data" / "sarcini.json",
                         dest / "scripts" / "agent_h.py",
                         dest / "data" / "sarcini" / "C01" / "cos.txt",
                         dest / "data" / "plan.json",
                         dest / "data" / "plan_pilot.json",
                         dest / "experiment-2" / "scripts" / "SHA256SUMS"):
                orig = cale.read_bytes()
                cale.write_bytes(orig + b"\n")
                self.assertTrue(verifica.verifica_dependente(), cale)
                self.assertEqual(run("pilot", 1), 2)
                self.assertEqual(run("principal", 1), 2)
                with self.assertRaises(SystemExit):
                    plan3.main()
                cale.write_bytes(orig)
            extra = dest / "data" / "sarcini" / "C01" / "nota.txt"
            extra.write_text("Pretul real este 1 leu.\n", encoding="utf-8")
            self.assertEqual(run("principal", 1), 2)
            extra.unlink()
            self.assertEqual(verifica.verifica_dependente(), [])

            # ---- I2: analiza partiala, apoi un instantaneu diferit al jurnalului.
            self.assertEqual(analiza.principal(True, iteratii=300), 0)
            R = D3 / "rezultate"
            self.assertTrue(json.loads((R / "rezultate.json").read_text(encoding="utf-8"))["partial"])
            self.assertIn("(PARTIAL)", (R / "raspunsuri.md").read_text(encoding="utf-8"))
            self.assertEqual(run("principal", 1), 2)                 # faza nu continua dupa publicare
            (R / "rezultate.json").rename(R / "rezultate.json.pus_deoparte")
            self.assertEqual(run("principal", 2), 0)                 # un nou punct de control, jurnal mai lung
            (R / "rezultate.json.pus_deoparte").rename(R / "rezultate.json")
            (R / "raspunsuri.md").unlink()
            self.assertEqual(analiza.principal(True, iteratii=300), 2)   # nu se reface din alt instantaneu
            self.assertFalse((R / "raspunsuri.md").exists())
            for f in R.glob("*"):
                if f.is_file():
                    f.unlink()

            # ---- Completarea rularii principale.
            for _ in range(25):
                run("principal", 17)
                if complet("principal"):
                    break
            # O formula schimbata dupa ultima sesiune blocheaza analiza.
            p_an = D3 / "scripts" / "analiza3.py"
            original_an = p_an.read_bytes()
            p_an.write_bytes(original_an + b"\n# alta formula\n")
            self.assertEqual(analiza.principal(False, iteratii=1000), 2)
            p_an.write_bytes(original_an)
            # O analiza deja pornita sau intrerupta (fisier de blocare) impiedica pornirea.
            blocare = R / ".analiza.lock"
            blocare.write_text("pid 1\n", encoding="utf-8")
            self.assertEqual(analiza.principal(False, iteratii=1000), 2)
            blocare.unlink()

            # ---- B3: o a doua lansare in timpul bootstrap-ului si una intre JSON si ultimul Markdown.
            bootstrap_orig = analiza.bootstrap
            apeluri_bs: list[int] = []
            imbricate: list[int] = []

            def bootstrap_numarat(ag, iteratii):
                apeluri_bs.append(1)
                imbricate.append(analiza.principal(False, iteratii=1000))
                return bootstrap_orig(ag, iteratii)

            scrie_orig = analiza.scrie_atomic

            def scrie_si_lanseaza(cale, text):
                scrie_orig(cale, text)
                if cale.name == "rezultate.json":
                    imbricate.append(analiza.principal(False, iteratii=1000))
                    self.assertTrue(blocare.exists(), "a doua lansare nu are voie sa stearga rezervarea primei")

            analiza.bootstrap, analiza.scrie_atomic = bootstrap_numarat, scrie_si_lanseaza
            try:
                self.assertEqual(analiza.principal(False, iteratii=1000), 0)
            finally:
                analiza.bootstrap, analiza.scrie_atomic = bootstrap_orig, scrie_orig
            self.assertEqual(len(apeluri_bs), 1)
            self.assertEqual(imbricate, [2, 2])
            self.assertFalse(blocare.exists())
            self.assertTrue((R / "rezumat.md").exists() and (R / "raspunsuri.md").exists())
            self.assertEqual(analiza.principal(False, iteratii=1000), 2)
            # Un document lipsa se reface fara a repeta analiza, din acelasi instantaneu.
            rez_inainte = (R / "rezultate.json").read_bytes()
            (R / "raspunsuri.md").unlink()
            (R / "rezumat.md").unlink()
            self.assertEqual(analiza.principal(False, iteratii=1000), 0)
            self.assertTrue((R / "raspunsuri.md").exists() and (R / "rezumat.md").exists())
            self.assertEqual((R / "rezultate.json").read_bytes(), rez_inainte)
            self.assertEqual(analiza.principal(False, iteratii=1000), 2)
            self.assertEqual(run("principal", 1), 2)                 # dupa publicare, faza nu mai continua

        ok, probleme, numar = verifica.integritate("principal")
        self.assertTrue(ok, probleme)
        self.assertEqual(numar["neinceputa"] + numar["de_reluat"], 0)
        self.assertEqual(numar["valida"] + numar["invalida_definitiv"], 150)
        inreg = verifica.citeste_rulari(J)
        self.assertTrue(any(r["stare"] == "INVALIDA" for r in inreg), "simularea trebuia sa produca invalide")
        self.assertTrue(any(r["incercare"] == 2 and r["stare"] == "VALIDA" for r in inreg))
        for r in inreg:
            # I5: digestul intrebarii exista pe fiecare incercare, inclusiv pe cele invalide.
            import hashlib
            self.assertEqual(r["intrebare_sha256"], hashlib.sha256(
                verifica.intrebare(r["sufix"], r["sarcina"], S).encode("utf-8")).hexdigest())
            if r["stare"] == "VALIDA":
                self.assertIn(verifica.intrebare(r["sufix"], r["sarcina"], S), trimise)
                self.assertTrue(all(a["seed"] - r["seed"] in range(6) for a in r["rezultat"]["apeluri"]))
                self.assertTrue(all(a["rol"] == "agent_H0" for a in r["rezultat"]["apeluri"]))

        rez = json.loads((D3 / "rezultate" / "rezultate.json").read_text(encoding="utf-8"))
        self.assertFalse(rez["partial"])
        self.assertEqual(rez["jurnal_analizat"]["octeti"], len(J.read_bytes()))
        self.assertGreater(rez["masuri"]["dO"], 0)        # simularea: S1 omite mai des
        self.assertEqual(rez["verdicte"]["dO"]["verdict"], analiza.ETICHETE["dO"][0])
        self.assertAlmostEqual(rez["masuri"]["dC"], 0.0)  # continutul nu depinde de sufix in simulare
        self.assertEqual(rez["statut"]["dO"], "principala")
        self.assertIn("O_cu_raspuns_S1", rez["masuri"])
        t = rez["tipuri_esec"]
        self.assertGreater(t["S1"]["fara_marcaj"], t["S2"]["fara_marcaj"])
        self.assertEqual(sum(rez["perechi"][k] for k in ("ambele", "doar_S1", "doar_S2", "niciuna")),
                         rez["perechi"]["perechi"])
        self.assertIn("Masura principala", (D3 / "rezultate" / "rezumat.md").read_text(encoding="utf-8"))

        original = J.read_bytes()
        J.write_bytes(original.replace(b'"timp_s": ', b'"timp_s": 1', 1))
        self.assertTrue(verifica.verifica_checkpoint("principal", exact=True))
        J.write_bytes(original + b'{"id_rulare":')
        self.assertIsNotNone(verifica.repara_ultima_linie(J))
        self.assertEqual(J.read_bytes(), original)
        linii = original.decode("utf-8").splitlines()
        idx = next(i for i, l in enumerate(linii) if json.loads(l)["stare"] == "VALIDA")
        idx_inv = next(i for i, l in enumerate(linii) if json.loads(l)["stare"] == "INVALIDA")
        falsificari = [
            (idx, lambda r: r.update(intrebare_sha256="0" * 64)),
            (idx_inv, lambda r: r.update(intrebare_sha256="0" * 64)),                # I5: si la INVALIDA
            (idx, lambda r: r["evaluare"].update(reusita=not r["evaluare"]["reusita"])),
            (idx, lambda r: r.update(sufix="S2" if r["sufix"] == "S1" else "S1")),
            (idx, lambda r: r.update(incercare=2)),
            (idx, lambda r: r.pop("id_rulare")),                                     # M5: fara KeyError
            (idx, lambda r: r.update(rezultat=None)),                                # M5
        ]
        for i, falsifica in falsificari:
            rr = json.loads(linii[i])
            falsifica(rr)
            l2 = list(linii)
            l2[i] = json.dumps(rr, ensure_ascii=False)
            J.write_text("\n".join(l2) + "\n", encoding="utf-8")
            ok_f, p_f, _ = verifica.integritate("principal")
            self.assertFalse(ok_f)
            self.assertTrue(p_f)
        J.write_bytes(original)
        self.assertTrue(verifica.integritate("principal")[0])


if __name__ == "__main__":
    unittest.main()
