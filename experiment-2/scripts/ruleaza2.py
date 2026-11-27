"""Rularea experimentului 2 pe sesiuni, cu reluare automata (PROTOCOL 7).

python experiment-2/scripts/ruleaza2.py --faza pilot
python experiment-2/scripts/ruleaza2.py --faza minipilot      # doar daca e nevoie (PROTOCOL 9.4)
python experiment-2/scripts/ruleaza2.py --faza principal [--max-rulari 30]

Sesiunea se poate opri oricand cu Ctrl+C; rularea in curs se pierde si se reface la sesiunea urmatoare (acelasi seed).
La final de sesiune se verifica integritatea si se scrie o linie in experiment-2/data/sesiuni.jsonl.

Cod de iesire: 0 = sesiune incheiata normal; 1 = probleme de integritate; 2 = oprit inainte de pornire (versiune
diferita de cea inghetata, jurnal modificat, inventar de sarcini schimbat); 3 = oprita din cauza infrastructurii
(model absent, incalzire esuata, doua rulari invalide la rand).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import urllib.request
from datetime import datetime, timezone
from typing import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2 as C  # noqa: E402
import agent_f  # noqa: E402
import oracol2  # noqa: E402
import verifica2  # noqa: E402

SESIUNI = C.EXP2 / "data" / "sesiuni.jsonl"
MAX_INVALIDE_CONSECUTIVE = 2


def acum() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_json(cale: str) -> dict | None:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:1234{cale}", timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:  # noqa: BLE001 - doar informativ
        return None


def adauga_linie(cale, obiect: dict) -> None:
    with cale.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obiect, ensure_ascii=False) + "\n")
        f.flush()


def ruleaza_sesiune(faza: str, max_rulari: int | None,
                    apel: Callable = agent_f.apel_lmstudio,
                    intrare: Callable[[str], str] = input,
                    verifica_hash: bool = True,
                    modele_disponibile: Callable[[], list[str] | None] | None = None) -> int:
    sesiune = datetime.now(timezone.utc).strftime("S%Y%m%d_%H%M%S_%f")
    print(f"=== Sesiunea {sesiune}, faza {faza} (experimentul 2) ===")

    # 1. Fisierele experimentului 1 folosite aici sunt intotdeauna verificate (PROTOCOL 3, 6.1, 10).
    p1 = verifica2.verifica_exp1()
    if p1:
        print("OPRIT: fisierele experimentului 1 folosite aici nu sunt cele inghetate:\n  " + "\n  ".join(p1))
        return 2
    # 1b. Versiunea experimentului 2 trebuie sa fie cea inghetata pentru rularea principala.
    probleme_hash = verifica2.verifica_sums() if verifica_hash else []
    if probleme_hash:
        if faza == "principal":
            print("OPRIT: fisierele difera de versiunea inghetata:\n  " + "\n  ".join(probleme_hash))
            return 2
        print(f"Atentie ({faza}): experimentul 2 nu este inca inghetat:\n  " + "\n  ".join(probleme_hash))
    # Audit, I1: toate sesiunile rularii principale folosesc acelasi manifest.
    if faza == "principal":
        probleme_m = verifica2.verifica_manifest_sesiuni("principal")
        if probleme_m:
            print("OPRIT: manifestul SHA256SUMS s-a schimbat fata de sesiunile anterioare:\n  " + "\n  ".join(probleme_m))
            return 2

    # 1c. Jurnalul: ultima linie incompleta se recupereaza; continutul consemnat trebuie sa fie neschimbat.
    reparat = verifica2.repara_ultima_linie(verifica2.cale_rulari(faza))
    if reparat:
        print(f"Atentie: {reparat}")
    probleme_cp = verifica2.verifica_checkpoint(faza, exact=False)
    if probleme_cp:
        print("OPRIT: jurnalul de rulari nu corespunde ultimei sesiuni:\n  " + "\n  ".join(probleme_cp))
        return 2
    ok0, probleme0, _ = verifica2.integritate(faza)
    if not ok0:
        print("OPRIT: probleme de integritate inainte de sesiune:\n  " + "\n  ".join(probleme0))
        return 2

    # 2. Mediul (PROTOCOL 7.1).
    versiune_lms = intrare("Versiunea LM Studio afisata in aplicatie (Enter = 0.4.29): ").strip() or "0.4.29"
    runtime = intrare("Runtime GGUF din Settings > Runtime (Enter = CPU llama.cpp (Windows) v2.83.0): ").strip() \
        or "CPU llama.cpp (Windows) v2.83.0"
    fire = intrare("CPU Threads setat pentru modele (Enter = 8): ").strip() or "8"
    mediu = {"lm_studio": versiune_lms, "runtime_gguf": runtime, "cpu_threads": fire,
             "python": platform.python_version(), "sistem": platform.platform(),
             "v1_models": get_json("/v1/models"), "api_v0_models": get_json("/api/v0/models")}

    plan = json.loads(verifica2.cale_plan(faza).read_text(encoding="utf-8"))
    S = verifica2.sarcini()
    fisier_rulari = verifica2.cale_rulari(faza)
    efectuate = 0
    invalide_consecutive = 0
    model_pregatit = None
    oprire = None
    oprire_infrastructura = False
    start = acum()

    try:
        for bloc in plan["blocuri"]:
            def de_facut(bloc=bloc):
                # Intai rularile noi, in ordinea planului; apoi o singura reluare pentru fiecare invalida (PROTOCOL 7.4).
                st = verifica2.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "neinceputa":
                        yield x, 1
                st = verifica2.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "de_reluat":
                        yield x, 2

            for r, incercare in de_facut():
                if max_rulari is not None and efectuate >= max_rulari:
                    oprire = "limita de rulari pe sesiune"
                    raise StopIteration
                if model_pregatit != (bloc["bloc"], bloc["model_id"]):
                    disp = modele_disponibile() if modele_disponibile else \
                        [m.get("id") for m in (mediu["v1_models"] or {}).get("data", [])]
                    if disp is not None and bloc["model_id"] not in disp:
                        oprire = f"modelul {bloc['model_id']} nu apare in LM Studio"
                        oprire_infrastructura = True
                        raise StopIteration
                    print(f"\nBlocul {bloc['bloc']}: model {bloc['model_id']} (incarcare + incalzire)...")
                    try:
                        apel([{"role": "user", "content": "Raspunde cu JSON: action=finish, file=\"\", answer=\"OK\"."}],
                             bloc["model_id"], 1, agent_f.v01.SCHEMA)
                    except agent_f.EroareInfrastructura as exc:
                        oprire = f"apelul de incalzire a esuat: {exc}"
                        oprire_infrastructura = True
                        raise StopIteration
                    model_pregatit = (bloc["bloc"], bloc["model_id"])
                s = S[r["sarcina"]]
                ora = acum()
                try:
                    rez = agent_f.ruleaza_sarcina(s["intrebare"], C.folder_sarcina(s["id"]), bloc["model_id"],
                                                  r["seed"], r["ordine"], apel=apel)
                    stare_r, motiv = "VALIDA", None
                    ev = {h: oracol2.evalueaza(s, rez[h]["raspuns"]) for h in verifica2.HS}
                    invalide_consecutive = 0
                except agent_f.EroareInfrastructura as exc:
                    rez, stare_r, motiv, ev = None, "INVALIDA", str(exc), None
                    invalide_consecutive += 1
                adauga_linie(fisier_rulari, {
                    "id_rulare": r["id"], "faza": faza, "bloc": bloc["bloc"], "model": bloc["model"],
                    "model_id": bloc["model_id"], "sarcina": r["sarcina"], "repetitie": bloc["repetitie"],
                    "seed": r["seed"], "ordine": r["ordine"], "incercare": incercare, "stare": stare_r,
                    "motiv": motiv, "sesiune": sesiune, "ora_utc": ora, "rezultat": rez, "evaluare": ev})
                efectuate += 1
                if stare_r == "VALIDA":
                    e = lambda h: "OK " if ev[h]["reusita"] else "esec"  # noqa: E731
                    print(f"  {r['id']}: H0 {e('h0')} | HF {e('hf')} | HV {e('hv')} | {rez['timp_total_s']:.0f} s")
                else:
                    print(f"  {r['id']}: INVALIDA ({motiv})")
                if invalide_consecutive >= MAX_INVALIDE_CONSECUTIVE:
                    oprire = "doua rulari invalide la rand: verifica LM Studio"
                    oprire_infrastructura = True
                    raise StopIteration
    except StopIteration:
        pass
    except KeyboardInterrupt:
        oprire = "oprita de utilizator (Ctrl+C)"

    # Audit, B4: o ultima linie incompleta (scriere intrerupta) se recupereaza INAINTE de punctul de control,
    # ca acesta sa consemneze doar linii complete.
    reparat_final = verifica2.repara_ultima_linie(fisier_rulari)
    if reparat_final:
        print(f"Atentie: {reparat_final}")
    ok, probleme, numar = verifica2.integritate(faza)
    date = fisier_rulari.read_bytes() if fisier_rulari.exists() else b""
    adauga_linie(SESIUNI, {"sesiune": sesiune, "faza": faza, "start_utc": start, "sfarsit_utc": acum(),
                           "rulari_efectuate": efectuate, "oprire": oprire, "integritate_ok": ok,
                           "probleme": probleme, "stare": numar, "reparat": reparat, "reparat_final": reparat_final,
                           "sha256_rulari": hashlib.sha256(date).hexdigest(), "octeti_rulari": len(date),
                           "sha256_manifest": verifica2.sha_manifest(), "mediu": mediu})
    print(f"\nSesiune incheiata: {efectuate} rulari. Motiv oprire: {oprire or 'planul este complet'}")
    print(f"Stare: {numar}")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    if not ok:
        return 1
    # Audit, B4: o oprire din cauza infrastructurii (model absent, incalzire esuata, invalide la rand) nu e succes.
    return 3 if oprire_infrastructura else 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=list(C.FAZE), required=True)
    ap.add_argument("--max-rulari", type=int, default=None)
    a = ap.parse_args()
    return ruleaza_sesiune(a.faza, a.max_rulari)


if __name__ == "__main__":
    sys.exit(main())
