"""Inghetare (SHA-256) si integritatea datelor experimentului 3 (PROTOCOL 7, 9).

python experiment-3/scripts/verifica3.py hash --scrie        # creeaza experiment-3/scripts/SHA256SUMS (o data, la inghetare)
python experiment-3/scripts/verifica3.py hash                # exp. 3 fata de SHA256SUMS + dependentele din exp. 1 si 2
python experiment-3/scripts/verifica3.py integritate --faza principal
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun3 as C  # noqa: E402
import oracol2  # noqa: E402  (experimentul 2, inghetat)
import sarcini2  # noqa: E402  (experimentul 2, inghetat: SUFIX_EXP1, SUFIX_EXP2)
import verifica2  # noqa: E402  (experimentul 2, inghetat)

BASE = C.EXP3
SUMS = BASE / "scripts" / "SHA256SUMS"
CAMPURI = {"id_rulare", "faza", "bloc", "model", "model_id", "sarcina", "sufix", "repetitie", "seed",
           "intrebare_sha256", "incercare", "stare", "motiv", "sesiune", "ora_utc", "rezultat", "evaluare"}
FISIER_RULARI = {"principal": "rulari.jsonl", "pilot": "pilot_rulari.jsonl"}
FISIER_PLAN = {"principal": "plan.json", "pilot": "plan_pilot.json"}
sha256 = C.sha256


# ---------------------------------------------------------------- dependentele (experimentele 1 si 2)

def verifica_dependente() -> list[str]:
    """Experimentele 1 si 2 trebuie sa fie exact versiunile inghetate (PROTOCOL 9):
    manifestele lor (SHA-256 fixat in comun3), fisierele folosite din exp. 1 si inventarul sarcinilor
    (verifica2.verifica_exp1), toate fisierele inghetate ale exp. 2 (verifica2.verifica_sums) si sarcinile."""
    probleme = []
    for p, h, nume in ((C.SUMS1, C.SHA_SUMS1, "scripts/SHA256SUMS"), (C.SUMS2, C.SHA_SUMS2, "experiment-2/scripts/SHA256SUMS")):
        if not p.exists():
            probleme.append(f"lipseste {nume}")
        elif sha256(p) != h:
            probleme.append(f"manifest modificat: {nume}")
    if probleme:
        return probleme
    probleme += verifica2.verifica_exp1()
    probleme += verifica_planuri_exp1()
    probleme += [f"experimentul 2: {x}" for x in verifica2.verifica_sums()]
    if not probleme:
        probleme += verifica_sarcini()
    return probleme


def verifica_planuri_exp1() -> list[str]:
    """Audit, I1: planurile experimentului 1 (folosite de plan3.py pentru seed-urile ocupate) nu sunt in lista
    verificata de verifica2.verifica_exp1; se verifica aici, fata de manifestul fixat al experimentului 1."""
    asteptat = {}
    for linie in C.SUMS1.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            h, cale = linie.split("  ", 1)
            asteptat[cale] = h
    probleme = []
    for cale in ("data/plan.json", "data/plan_pilot.json"):
        p = C.ROOT / cale
        if cale not in asteptat:
            probleme.append(f"experimentul 1: {cale} nu apare in scripts/SHA256SUMS")
        elif not p.exists():
            probleme.append(f"experimentul 1: lipseste {cale}")
        elif sha256(p) != asteptat[cale]:
            probleme.append(f"experimentul 1: modificat {cale}")
    return probleme


def verifica_sarcini() -> list[str]:
    """PROTOCOL 4: cele doua versiuni ale fiecarei intrebari difera DOAR prin sufix, iar sufixele sunt, octet cu
    octet, SUFIX_EXP1 (exp. 1) si SUFIX_EXP2 (exp. 2). Restul campurilor sarcinii sunt identice."""
    S = C.sarcini()
    probleme = []
    if sarcini2.SUFIX_EXP1 == sarcini2.SUFIX_EXP2:
        probleme.append("cele doua sufixe sunt identice")
    if json.loads(C.SARCINI_S2.read_text(encoding="utf-8")).get("sufix") != sarcini2.SUFIX_EXP2:
        probleme.append("experiment-2/data/sarcini.json nu declara SUFIX_EXP2")
    if set(S["S1"]) != set(S["S2"]) or len(S["S1"]) != 25:
        return probleme + ["sarcinile celor doua experimente nu sunt aceleasi 25"]
    for sid in sorted(S["S1"]):
        a, b = S["S1"][sid], S["S2"][sid]
        if not a["intrebare"].endswith(sarcini2.SUFIX_EXP1):
            probleme.append(f"{sid}: intrebarea S1 nu se termina cu SUFIX_EXP1")
            continue
        if not b["intrebare"].endswith(sarcini2.SUFIX_EXP2):
            probleme.append(f"{sid}: intrebarea S2 nu se termina cu SUFIX_EXP2")
            continue
        if a["intrebare"][: -len(sarcini2.SUFIX_EXP1)] != b["intrebare"][: -len(sarcini2.SUFIX_EXP2)]:
            probleme.append(f"{sid}: corpul intrebarii difera intre S1 si S2")
        if {k: v for k, v in a.items() if k != "intrebare"} != {k: v for k, v in b.items() if k != "intrebare"}:
            probleme.append(f"{sid}: alte campuri decat intrebarea difera intre S1 si S2")
    return probleme


def intrebare(sufix: str, sid: str, S: dict | None = None) -> str:
    return (S or C.sarcini())[sufix][sid]["intrebare"]


def sarcina_scorare(sid: str, S: dict | None = None) -> dict:
    """Sarcina folosita la scorare (raspunsul corect, variantele, liniile-cheie): identica in S1 si S2."""
    return (S or C.sarcini())["S2"][sid]


# ---------------------------------------------------------------- inghetarea experimentului 3

def fisiere_inghetate() -> list[Path]:
    lista = [BASE / "PROTOCOL.md"] + [BASE / "data" / n for n in ("plan.json", "plan_pilot.json")]
    lista += sorted((BASE / "scripts").glob("*.py"))
    return lista


def scrie_sums() -> None:
    linii = [f"{sha256(p)}  {p.relative_to(BASE).as_posix()}" for p in fisiere_inghetate()]
    SUMS.write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    print(f"Scris experiment-3/{SUMS.relative_to(BASE).as_posix()} ({len(linii)} fisiere)")


def verifica_sums() -> list[str]:
    if not SUMS.exists():
        return ["lipseste experiment-3/scripts/SHA256SUMS (experimentul 3 nu este inghetat)"]
    asteptat = {}
    for linie in SUMS.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            h, cale = linie.split("  ", 1)
            asteptat[cale] = h
    actual = {p.relative_to(BASE).as_posix(): p for p in fisiere_inghetate() if p.exists()}
    probleme = []
    for cale, h in asteptat.items():
        if cale not in actual:
            probleme.append(f"lipseste: experiment-3/{cale}")
        elif sha256(actual[cale]) != h:
            probleme.append(f"modificat: experiment-3/{cale}")
    for cale in actual:
        if cale not in asteptat:
            probleme.append(f"fisier nou, neinghetat: experiment-3/{cale}")
    return probleme


def sha_manifest() -> str | None:
    return sha256(SUMS) if SUMS.exists() else None


SESIUNI = BASE / "data" / "sesiuni.jsonl"


def citeste_sesiuni() -> list[dict]:
    if not SESIUNI.exists():
        return []
    return [json.loads(l) for l in SESIUNI.read_text(encoding="utf-8").splitlines() if l.strip()]


def porniri(faza: str) -> dict[str, dict]:
    """Audit, B2: inregistrarile de pornire ({sesiune: linie}), scrise inainte de prima incercare a sesiunii."""
    return {s["sesiune"]: s for s in citeste_sesiuni() if s.get("faza") == faza and s.get("tip") == "start"}


def verifica_manifest_sesiuni(faza: str = "principal") -> list[str]:
    """Toate sesiunile fazei (pornirile si inchiderile consemnate) au rulat cu acelasi manifest, identic cu cel de
    acum. Pornirea se consemneaza inainte de prima incercare (audit, B2), deci si o sesiune oprita brusc, fara
    linie de inchidere, intra in aceasta verificare."""
    actual = sha_manifest()
    probleme = []
    for s in citeste_sesiuni():
        if s.get("faza") != faza:
            continue
        for k in ("sha256_manifest", "sha256_manifest_la_inchidere"):
            if k in s and s[k] != actual:
                probleme.append(f"sesiunea {s.get('sesiune')} a rulat cu alt manifest SHA256SUMS decat cel de acum")
                break
    return probleme


# ---------------------------------------------------------------- rezervari exclusive (audit, B3 si I6)

def rezerva(cale: Path) -> str | None:
    """Creeaza exclusiv fisierul de rezervare `cale`. Intoarce un jeton propriu sau None daca exista deja."""
    import os
    import secrets
    cale.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(cale, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return None
    jeton = f"pid {os.getpid()} jeton {secrets.token_hex(8)}"
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(jeton + "\n")
    return jeton


def elibereaza(cale: Path, jeton: str) -> None:
    """Sterge rezervarea doar daca este a acestei executii (acelasi jeton)."""
    try:
        if cale.read_text(encoding="utf-8").strip() == jeton:
            cale.unlink()
    except FileNotFoundError:
        pass


def cale_rezervare_sesiune(faza: str) -> Path:
    return BASE / "data" / f".sesiune_{faza}.lock"


# ---------------------------------------------------------------- jurnale (aceleasi mecanisme ca in experimentul 2)

JurnalCorupt = verifica2.JurnalCorupt
citeste_rulari = verifica2.citeste_rulari
repara_ultima_linie = verifica2.repara_ultima_linie


def cale_rulari(faza: str) -> Path:
    return BASE / "data" / FISIER_RULARI[faza]


def cale_plan(faza: str) -> Path:
    return BASE / "data" / FISIER_PLAN[faza]


def ultimul_checkpoint(faza: str) -> dict | None:
    linii = [l for l in citeste_sesiuni()
             if l.get("faza") == faza and l.get("sha256_rulari") and l.get("octeti_rulari") is not None]
    return linii[-1] if linii else None


def verifica_checkpoint(faza: str, exact: bool) -> list[str]:
    cp = ultimul_checkpoint(faza)
    cale = cale_rulari(faza)
    if cp is None:
        return [] if (not cale.exists() or not exact) else ["nu exista nicio sesiune inchisa pentru aceasta faza"]
    date = cale.read_bytes() if cale.exists() else b""       # jurnal absent = jurnal gol
    n = cp["octeti_rulari"]
    if len(date) < n:
        return [f"jurnalul este mai scurt decat la ultima sesiune ({len(date)} < {n} octeti)"]
    if hashlib.sha256(date[:n]).hexdigest() != cp["sha256_rulari"]:
        return ["continutul consemnat la ultima sesiune a fost modificat (SHA-256 diferit)"]
    if exact and len(date) != n:
        return ["jurnalul are linii adaugate dupa ultima sesiune inchisa; inchide o sesiune inainte de analiza"]
    return []


def stare_plan(faza: str) -> dict:
    plan = json.loads(cale_plan(faza).read_text(encoding="utf-8"))
    pe_id: dict[str, list[dict]] = {}
    for r in citeste_rulari(cale_rulari(faza)):
        if isinstance(r, dict) and isinstance(r.get("id_rulare"), str):      # audit, M5
            pe_id.setdefault(r["id_rulare"], []).append(r)
    stare = {}
    for b in plan["blocuri"]:
        for r in b["rulari"]:
            lst = pe_id.get(r["id"], [])
            if any(x["stare"] == "VALIDA" for x in lst):
                stare[r["id"]] = "valida"
            elif len(lst) >= 2:
                stare[r["id"]] = "invalida_definitiv"
            elif len(lst) == 1:
                stare[r["id"]] = "de_reluat"
            else:
                stare[r["id"]] = "neinceputa"
    return stare


def probleme_structura(i: int, r) -> list[str]:
    """Audit, M5: structura si tipurile campurilor folosite, verificate inainte de orice agregare."""
    if not isinstance(r, dict):
        return [f"linia {i}: nu este un obiect JSON"]
    lipsa = CAMPURI - set(r)
    if lipsa:
        return [f"linia {i}: campuri lipsa {sorted(lipsa)}"]
    p = []
    for k in ("id_rulare", "faza", "model", "model_id", "sarcina", "sufix", "sesiune", "stare", "intrebare_sha256"):
        if not isinstance(r[k], str):
            p.append(f"linia {i}: campul {k} nu este text")
    for k in ("bloc", "repetitie", "seed", "incercare"):
        if not isinstance(r[k], int) or isinstance(r[k], bool):
            p.append(f"linia {i}: campul {k} nu este intreg")
    if r["stare"] == "VALIDA":
        rez = r["rezultat"]
        h0 = rez.get("h0") if isinstance(rez, dict) else None
        if not isinstance(h0, dict) or not (h0.get("raspuns") is None or isinstance(h0.get("raspuns"), str)) \
                or not isinstance(h0.get("timp_s"), (int, float)) or not isinstance(rez.get("timp_total_s"), (int, float)):
            p.append(f"linia {i}: rezultatul unei rulari VALIDE nu are structura asteptata")
        if not isinstance(r["evaluare"], dict):
            p.append(f"linia {i}: evaluarea unei rulari VALIDE lipseste")
    elif r["stare"] == "INVALIDA":
        if r["rezultat"] is not None or r["evaluare"] is not None:
            p.append(f"linia {i}: o rulare INVALIDA nu are rezultat sau evaluare")
    return p


def integritate(faza: str) -> tuple[bool, list[str], dict]:
    plan = json.loads(cale_plan(faza).read_text(encoding="utf-8"))
    S = C.sarcini()
    in_plan = {r["id"]: (b, r) for b in plan["blocuri"] for r in b["rulari"]}
    try:
        inreg = citeste_rulari(cale_rulari(faza))
    except JurnalCorupt as exc:
        return False, [str(exc)], {}
    # Audit, M5: erorile structurale se intorc inainte de orice agregare (fara KeyError).
    structura = [p for i, r in enumerate(inreg, 1) for p in probleme_structura(i, r)]
    if structura:
        return False, structura, {}
    start = porniri(faza)
    probleme = []
    secventa: dict[str, list[tuple[int, str]]] = {}
    for i, r in enumerate(inreg, 1):
        if r["id_rulare"] not in in_plan:
            probleme.append(f"linia {i}: id in afara planului {r['id_rulare']}")
            continue
        b, pr = in_plan[r["id_rulare"]]
        asteptat = (faza, pr["sarcina"], pr["sufix"], pr["seed"], b["model"], b["model_id"], b["bloc"], b["repetitie"])
        gasit = (r["faza"], r["sarcina"], r["sufix"], r["seed"], r["model"], r["model_id"], r["bloc"], r["repetitie"])
        if gasit != asteptat:
            probleme.append(f"linia {i}: nu corespunde planului ({gasit} != {asteptat})")
        if r["stare"] not in ("VALIDA", "INVALIDA"):
            probleme.append(f"linia {i}: stare necunoscuta {r['stare']!r}")
        secventa.setdefault(r["id_rulare"], []).append((r["incercare"], r["stare"]))
        # Audit, B2: fiecare rulare apartine unei sesiuni a carei pornire a fost consemnata.
        if r["sesiune"] not in start:
            probleme.append(f"linia {i}: sesiunea {r['sesiune']} nu are inregistrare de pornire")
        # Audit, I5: digestul intrebarii trimise, pe fiecare incercare (VALIDA sau INVALIDA).
        if r["intrebare_sha256"] != hashlib.sha256(intrebare(r["sufix"], r["sarcina"], S).encode("utf-8")).hexdigest():
            probleme.append(f"linia {i}: intrebarea trimisa nu este cea a sufixului {r['sufix']}")
        if r["stare"] == "VALIDA":
            if oracol2.evalueaza(sarcina_scorare(r["sarcina"], S), r["rezultat"]["h0"]["raspuns"]) != r["evaluare"]:
                probleme.append(f"linia {i}: evaluarea difera de oracol")
    permise = {((1, "VALIDA"),), ((1, "INVALIDA"),), ((1, "INVALIDA"), (2, "VALIDA")),
               ((1, "INVALIDA"), (2, "INVALIDA"))}
    for rid, sec in secventa.items():
        if tuple(sec) not in permise:
            probleme.append(f"{rid}: secventa de incercari nepermisa {sec}")
    st = stare_plan(faza)
    numar = {k: sum(1 for v in st.values() if v == k) for k in ("valida", "invalida_definitiv", "de_reluat", "neinceputa")}
    return (not probleme), probleme, numar


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("hash")
    h.add_argument("--scrie", action="store_true")
    g = sub.add_parser("integritate")
    g.add_argument("--faza", choices=list(C.FAZE), default="principal")
    a = ap.parse_args()
    if a.cmd == "hash":
        p0 = verifica_dependente()
        if p0:
            print("OPRIT: experimentele 1 si 2 nu sunt versiunile inghetate:\n  " + "\n  ".join(p0))
            return 1
        if a.scrie:
            scrie_sums()
            return 0
        probleme = verifica_sums()
        print("IDENTIC cu versiunea inghetata (experimentul 3 si dependentele din experimentele 1 si 2)."
              if not probleme else "DIFERENTE:\n  " + "\n  ".join(probleme))
        return 0 if not probleme else 1
    ok, probleme, numar = integritate(a.faza)
    probleme += verifica_checkpoint(a.faza, exact=False)
    print(f"Rulari ({a.faza}): {numar}")
    print("INTEGRITATE OK" if not probleme else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    return 0 if not probleme else 1


if __name__ == "__main__":
    sys.exit(main())
