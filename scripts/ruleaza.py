"""Rularea experimentului pe sesiuni, cu reluare automata (PROTOCOL 6).

python scripts/ruleaza.py --faza pilot
python scripts/ruleaza.py --faza principal [--max-rulari 30]

Sesiunea poate fi oprita oricand cu Ctrl+C; rularea in curs se pierde si se reface la sesiunea urmatoare
(acelasi seed). La final de sesiune se verifica integritatea datelor si se scrie o linie in data/sesiuni.jsonl.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_h  # noqa: E402
import oracol  # noqa: E402
import verifica  # noqa: E402

BASE = verifica.BASE
SESIUNI = BASE / "data" / "sesiuni.jsonl"
MAX_INVALIDE_CONSECUTIVE = 2


def acum() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_json(cale: str) -> dict | None:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:1234{cale}", timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:  # noqa: BLE001 - doar informativ
        return None


def adauga_linie(cale: Path, obiect: dict) -> None:
    with cale.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obiect, ensure_ascii=False) + "\n")
        f.flush()


def ruleaza_sesiune(faza: str, max_rulari: int | None,
                    apel: Callable = agent_h.apel_lmstudio,
                    intrare: Callable[[str], str] = input,
                    verifica_hash: bool = True,
                    modele_disponibile: Callable[[], list[str] | None] | None = None) -> int:
    sesiune = datetime.now(timezone.utc).strftime("S%Y%m%d_%H%M%S_%f")
    print(f"=== Sesiunea {sesiune}, faza {faza} ===")

    # 1. Versiunea de pe laptop trebuie sa fie identica cu cea inghetata (PROTOCOL 9).
    probleme_hash = verifica.verifica_sums() if verifica_hash else []
    if probleme_hash:
        if faza == "principal":
            print("OPRIT: fisierele difera de versiunea inghetata:\n  " + "\n  ".join(probleme_hash))
            return 2
        print("Atentie (pilot): experimentul nu este inca inghetat:\n  " + "\n  ".join(probleme_hash))

    # 1b. Jurnalul de rulari: ultima linie incompleta se recupereaza explicit; continutul consemnat la
    #     ultima sesiune inchisa trebuie sa fie neschimbat (PROTOCOL 6.3).
    reparat = verifica.repara_ultima_linie(verifica.cale_rulari(faza))
    if reparat:
        print(f"Atentie: {reparat}")
    probleme_cp = verifica.verifica_checkpoint(faza, exact=False)
    if probleme_cp:
        print("OPRIT: jurnalul de rulari nu corespunde ultimei sesiuni:\n  " + "\n  ".join(probleme_cp))
        return 2
    ok0, probleme0, _ = verifica.integritate(faza)
    if not ok0:
        print("OPRIT: probleme de integritate inainte de sesiune:\n  " + "\n  ".join(probleme0))
        return 2

    # 2. Mediul.
    versiune_lms = intrare("Versiunea LM Studio afisata in aplicatie (Enter = 0.4.29): ").strip() or "0.4.29"
    runtime = intrare("Runtime GGUF din Settings > Runtime (Enter = CPU llama.cpp (Windows) v2.83.0): ").strip() \
        or "CPU llama.cpp (Windows) v2.83.0"
    fire = intrare("CPU Threads setat pentru modele (Enter = 8): ").strip() or "8"
    mediu = {"lm_studio": versiune_lms, "runtime_gguf": runtime, "cpu_threads": fire, "python": platform.python_version(), "sistem": platform.platform(),
             "v1_models": get_json("/v1/models"), "api_v0_models": get_json("/api/v0/models")}

    plan = json.loads(verifica.cale_plan(faza).read_text(encoding="utf-8"))
    sarcini = {s["id"]: s for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}
    fisier_rulari = verifica.cale_rulari(faza)
    efectuate = 0
    invalide_consecutive = 0
    model_pregatit = None
    oprire = None
    start = acum()

    try:
        for bloc in plan["blocuri"]:
            def de_facut(bloc=bloc):
                # Intai rularile noi, in ordinea planului; apoi, la finalul blocului, o singura reluare
                # pentru fiecare rulare invalida (PROTOCOL 6.4).
                st = verifica.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "neinceputa":
                        yield x, 1
                st = verifica.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "de_reluat":
                        yield x, 2

            for r, incercare in de_facut():
                if max_rulari is not None and efectuate >= max_rulari:
                    oprire = "limita de rulari pe sesiune"
                    raise StopIteration
                # Model nou -> verificari manuale si incalzire (PROTOCOL 6.1, 6.2).
                if model_pregatit != (bloc["bloc"], bloc["model_id"]):
                    disp = modele_disponibile() if modele_disponibile else [m.get("id") for m in (mediu["v1_models"] or {}).get("data", [])]
                    if disp is not None and bloc["model_id"] not in disp:
                        oprire = f"modelul {bloc['model_id']} nu apare in LM Studio"
                        raise StopIteration
                    print(f"\nBlocul {bloc['bloc']}: model {bloc['model_id']} (incarcare + incalzire)...")
                    try:
                        apel([{"role": "user", "content": "Raspunde cu JSON: action=finish, file=\"\", answer=\"OK\"."}],
                             bloc["model_id"], 1, agent_h.v01.SCHEMA)
                    except agent_h.EroareInfrastructura as exc:
                        oprire = f"apelul de incalzire a esuat: {exc}"
                        raise StopIteration
                    model_pregatit = (bloc["bloc"], bloc["model_id"])
                s = sarcini[r["sarcina"]]
                ora = acum()
                try:
                    rez = agent_h.ruleaza_sarcina(s["intrebare"], BASE / "data" / "sarcini" / s["id"],
                                                  bloc["model_id"], r["seed"], apel=apel)
                    stare_r, motiv = "VALIDA", None
                    ev0 = oracol.evalueaza(s, rez["h0"]["raspuns"])
                    ev1 = oracol.evalueaza(s, rez["h1"]["raspuns"])
                    invalide_consecutive = 0
                except agent_h.EroareInfrastructura as exc:
                    rez, stare_r, motiv, ev0, ev1 = None, "INVALIDA", str(exc), None, None
                    invalide_consecutive += 1
                adauga_linie(fisier_rulari, {
                    "id_rulare": r["id"], "faza": faza, "bloc": bloc["bloc"], "model": bloc["model"],
                    "model_id": bloc["model_id"], "sarcina": r["sarcina"], "repetitie": bloc["repetitie"],
                    "seed": r["seed"], "incercare": incercare, "stare": stare_r, "motiv": motiv,
                    "sesiune": sesiune, "ora_utc": ora, "rezultat": rez, "evaluare_h0": ev0, "evaluare_h1": ev1})
                efectuate += 1
                if stare_r == "VALIDA":
                    print(f"  {r['id']}: H0 {'OK ' if ev0['reusita'] else 'esec'} | H1 {'OK ' if ev1['reusita'] else 'esec'}"
                          f" | {rez['h1']['timp_s']:.0f} s")
                else:
                    print(f"  {r['id']}: INVALIDA ({motiv})")
                if invalide_consecutive >= MAX_INVALIDE_CONSECUTIVE:
                    oprire = "doua rulari invalide la rand: verifica LM Studio"
                    raise StopIteration
    except StopIteration:
        pass
    except KeyboardInterrupt:
        oprire = "oprita de utilizator (Ctrl+C)"

    ok, probleme, numar = verifica.integritate(faza)
    date = fisier_rulari.read_bytes() if fisier_rulari.exists() else b""
    adauga_linie(SESIUNI, {"sesiune": sesiune, "faza": faza, "start_utc": start, "sfarsit_utc": acum(),
                           "rulari_efectuate": efectuate, "oprire": oprire, "integritate_ok": ok,
                           "probleme": probleme, "stare": numar, "reparat": reparat,
                           "sha256_rulari": hashlib.sha256(date).hexdigest(), "octeti_rulari": len(date),
                           "mediu": mediu})
    print(f"\nSesiune incheiata: {efectuate} rulari. Motiv oprire: {oprire or 'planul este complet'}")
    print(f"Stare: {numar}")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    return 0 if ok else 1


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--faza", choices=["principal", "pilot"], required=True)
    ap.add_argument("--max-rulari", type=int, default=None)
    a = ap.parse_args()
    return ruleaza_sesiune(a.faza, a.max_rulari)


if __name__ == "__main__":
    sys.exit(main())
