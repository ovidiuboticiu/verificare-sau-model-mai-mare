"""Rularea experimentului 3 pe sesiuni, cu reluare automata (PROTOCOL 7).

python experiment-3/scripts/ruleaza3.py --faza pilot
python experiment-3/scripts/ruleaza3.py --faza principal [--max-rulari 30]

Sesiunea se poate opri oricand cu Ctrl+C; rularea in curs se pierde si se reface la sesiunea urmatoare (acelasi seed).
La final de sesiune se verifica integritatea si se scrie o linie in experiment-3/data/sesiuni.jsonl.

Cod de iesire: 0 = sesiune incheiata normal; 1 = probleme de integritate; 2 = oprit inainte de pornire (experimentele
1 sau 2 modificate, versiune diferita de cea inghetata, jurnal modificat, alta sesiune a aceleiasi faze in curs,
analiza principala deja publicata); 3 = oprita din cauza infrastructurii (model absent, incalzire esuata, doua rulari
invalide la rand).

O sesiune rezerva exclusiv faza (experiment-3/data/.sesiune_<faza>.lock) inainte de a citi starea si o elibereaza
dupa punctul de control (audit, I6). Pornirea sesiunii, cu manifestul verificat, se consemneaza in sesiuni.jsonl
inainte de prima incercare (audit, B2).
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
import comun3 as C  # noqa: E402
import agent3  # noqa: E402
import oracol2  # noqa: E402
import verifica3  # noqa: E402

SESIUNI = verifica3.SESIUNI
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
                    apel: Callable = agent3.apel_lmstudio,
                    intrare: Callable[[str], str] = input,
                    verifica_hash: bool = True,
                    modele_disponibile: Callable[[], list[str] | None] | None = None) -> int:
    sesiune = datetime.now(timezone.utc).strftime("S%Y%m%d_%H%M%S_%f")
    print(f"=== Sesiunea {sesiune}, faza {faza} (experimentul 3) ===")
    # 0. Rezervarea exclusiva a fazei, inainte de orice citire a starii (audit, I6).
    cale_rez = verifica3.cale_rezervare_sesiune(faza)
    jeton = verifica3.rezerva(cale_rez)
    if jeton is None:
        print(f"OPRIT: o alta sesiune a fazei {faza} este in curs (experiment-3/data/{cale_rez.name} exista). Daca nu "
              "ruleaza alt proces, sesiunea anterioara a fost oprita brusc: sterge manual fisierul si porneste din nou "
              "(rularile complete sunt pastrate, cea intrerupta se reface).")
        return 2
    try:
        return _sesiune(sesiune, faza, max_rulari, apel, intrare, verifica_hash, modele_disponibile)
    finally:
        verifica3.elibereaza(cale_rez, jeton)


def _sesiune(sesiune: str, faza: str, max_rulari: int | None, apel: Callable, intrare: Callable[[str], str],
             verifica_hash: bool, modele_disponibile: Callable[[], list[str] | None] | None) -> int:
    # 1. Experimentele 1 si 2 (cod, sarcini, sufixe) sunt intotdeauna verificate: orice diferenta opreste orice faza.
    p0 = verifica3.verifica_dependente()
    if p0:
        print("OPRIT: experimentele 1 si 2 nu sunt versiunile inghetate:\n  " + "\n  ".join(p0))
        return 2
    # 1b. Versiunea experimentului 3 trebuie sa fie cea inghetata pentru rularea principala.
    probleme_hash = verifica3.verifica_sums() if verifica_hash else []
    if probleme_hash:
        if faza == "principal":
            print("OPRIT: fisierele difera de versiunea inghetata:\n  " + "\n  ".join(probleme_hash))
            return 2
        print(f"Atentie ({faza}): experimentul 3 nu este inca inghetat:\n  " + "\n  ".join(probleme_hash))
    if faza == "principal":
        # Audit, I2: dupa publicarea analizei principale (inclusiv partiale), faza nu mai continua.
        if (C.EXP3 / "rezultate" / "rezultate.json").exists():
            print("OPRIT: analiza principala a fost deja publicata (experiment-3/rezultate/rezultate.json); "
                  "rularea principala nu mai continua.")
            return 2
        probleme_m = verifica3.verifica_manifest_sesiuni("principal")
        if probleme_m:
            print("OPRIT: manifestul SHA256SUMS s-a schimbat fata de sesiunile anterioare:\n  " + "\n  ".join(probleme_m))
            return 2

    # 1c. Jurnalul: ultima linie incompleta se recupereaza; continutul consemnat trebuie sa fie neschimbat.
    fisier_rulari = verifica3.cale_rulari(faza)
    fisier_rulari.parent.mkdir(parents=True, exist_ok=True)
    reparat = verifica3.repara_ultima_linie(fisier_rulari)
    if reparat:
        print(f"Atentie: {reparat}")
    probleme_cp = verifica3.verifica_checkpoint(faza, exact=False)
    if probleme_cp:
        print("OPRIT: jurnalul de rulari nu corespunde ultimei sesiuni:\n  " + "\n  ".join(probleme_cp))
        return 2
    ok0, probleme0, _ = verifica3.integritate(faza)
    if not ok0:
        print("OPRIT: probleme de integritate inainte de sesiune:\n  " + "\n  ".join(probleme0))
        return 2

    # 2. Mediul (PROTOCOL 6).
    versiune_lms = intrare("Versiunea LM Studio afisata in aplicatie (Enter = 0.4.29): ").strip() or "0.4.29"
    runtime = intrare("Runtime GGUF din Settings > Runtime (Enter = CPU llama.cpp (Windows) v2.83.0): ").strip() \
        or "CPU llama.cpp (Windows) v2.83.0"
    fire = intrare("CPU Threads setat pentru model (Enter = 8): ").strip() or "8"
    mediu = {"lm_studio": versiune_lms, "runtime_gguf": runtime, "cpu_threads": fire,
             "python": platform.python_version(), "sistem": platform.platform(),
             "v1_models": get_json("/v1/models"), "api_v0_models": get_json("/api/v0/models")}

    plan = json.loads(verifica3.cale_plan(faza).read_text(encoding="utf-8"))
    S = C.sarcini()
    # Audit, B2: pornirea, cu manifestul verificat mai sus, se consemneaza inainte de prima incercare.
    manifest_pornire = verifica3.sha_manifest()
    start = acum()
    adauga_linie(SESIUNI, {"tip": "start", "sesiune": sesiune, "faza": faza, "start_utc": start,
                           "sha256_manifest": manifest_pornire})
    efectuate = 0
    invalide_consecutive = 0
    bloc_pregatit = None
    oprire = None
    oprire_infrastructura = False

    try:
        for bloc in plan["blocuri"]:
            def de_facut(bloc=bloc):
                # Intai rularile noi, in ordinea planului; apoi o singura reluare pentru fiecare invalida (PROTOCOL 7).
                st = verifica3.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "neinceputa":
                        yield x, 1
                st = verifica3.stare_plan(faza)
                for x in bloc["rulari"]:
                    if st[x["id"]] == "de_reluat":
                        yield x, 2

            for r, incercare in de_facut():
                if max_rulari is not None and efectuate >= max_rulari:
                    oprire = "limita de rulari pe sesiune"
                    raise StopIteration
                if bloc_pregatit != bloc["bloc"]:
                    disp = modele_disponibile() if modele_disponibile else \
                        [m.get("id") for m in (mediu["v1_models"] or {}).get("data", [])]
                    if disp is not None and bloc["model_id"] not in disp:
                        oprire = f"modelul {bloc['model_id']} nu apare in LM Studio"
                        oprire_infrastructura = True
                        raise StopIteration
                    print(f"\nBlocul {bloc['bloc']}: model {bloc['model_id']} (incarcare + incalzire)...")
                    try:
                        apel([{"role": "user", "content": "Raspunde cu JSON: action=finish, file=\"\", answer=\"OK\"."}],
                             bloc["model_id"], 1, agent3.v01.SCHEMA)
                    except agent3.EroareInfrastructura as exc:
                        oprire = f"apelul de incalzire a esuat: {exc}"
                        oprire_infrastructura = True
                        raise StopIteration
                    bloc_pregatit = bloc["bloc"]
                q = verifica3.intrebare(r["sufix"], r["sarcina"], S)
                q_sha = hashlib.sha256(q.encode("utf-8")).hexdigest()     # audit, I5: inainte de trimitere
                ora = acum()
                try:
                    rez = agent3.ruleaza_sarcina(q, C.folder_sarcina(r["sarcina"]), bloc["model_id"], r["seed"], apel=apel)
                    stare_r, motiv = "VALIDA", None
                    ev = oracol2.evalueaza(verifica3.sarcina_scorare(r["sarcina"], S), rez["h0"]["raspuns"])
                    invalide_consecutive = 0
                except agent3.EroareInfrastructura as exc:
                    rez, stare_r, motiv, ev = None, "INVALIDA", str(exc), None
                    invalide_consecutive += 1
                adauga_linie(fisier_rulari, {
                    "id_rulare": r["id"], "faza": faza, "bloc": bloc["bloc"], "model": bloc["model"],
                    "model_id": bloc["model_id"], "sarcina": r["sarcina"], "sufix": r["sufix"],
                    "repetitie": bloc["repetitie"], "seed": r["seed"], "intrebare_sha256": q_sha,
                    "incercare": incercare, "stare": stare_r,
                    "motiv": motiv, "sesiune": sesiune, "ora_utc": ora, "rezultat": rez, "evaluare": ev})
                efectuate += 1
                if stare_r == "VALIDA":
                    marcaj = "cu marcaj" if ev["are_marcaj"] else ("FARA MARCAJ" if rez["h0"]["raspuns"] else "fara raspuns")
                    print(f"  {r['id']}: {'OK  ' if ev['reusita'] else 'esec'} | {marcaj} | {rez['timp_total_s']:.0f} s")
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

    # O ultima linie incompleta (scriere intrerupta) se recupereaza INAINTE de punctul de control.
    reparat_final = verifica3.repara_ultima_linie(fisier_rulari)
    if reparat_final:
        print(f"Atentie: {reparat_final}")
    ok, probleme, numar = verifica3.integritate(faza)
    # Audit, B2: manifestul se verifica din nou la inchidere; o schimbare in timpul sesiunii este o problema.
    manifest_inchidere = verifica3.sha_manifest()
    if manifest_inchidere != manifest_pornire:
        ok = False
        probleme = probleme + ["manifestul SHA256SUMS s-a schimbat in timpul sesiunii"]
    if faza == "principal" and verifica_hash:
        p_fin = verifica3.verifica_sums()
        if p_fin:
            ok = False
            probleme = probleme + [f"la inchidere: {x}" for x in p_fin]
    date = fisier_rulari.read_bytes() if fisier_rulari.exists() else b""
    adauga_linie(SESIUNI, {"tip": "sfarsit", "sesiune": sesiune, "faza": faza, "start_utc": start,
                           "sfarsit_utc": acum(), "rulari_efectuate": efectuate, "oprire": oprire,
                           "integritate_ok": ok, "probleme": probleme, "stare": numar, "reparat": reparat,
                           "reparat_final": reparat_final, "sha256_rulari": hashlib.sha256(date).hexdigest(),
                           "octeti_rulari": len(date), "sha256_manifest": manifest_pornire,
                           "sha256_manifest_la_inchidere": manifest_inchidere, "mediu": mediu})
    print(f"\nSesiune incheiata: {efectuate} rulari. Motiv oprire: {oprire or 'planul este complet'}")
    print(f"Stare: {numar}")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    if not ok:
        return 1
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
