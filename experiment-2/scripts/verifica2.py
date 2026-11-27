"""Inghetare (SHA-256) si integritatea datelor experimentului 2 (PROTOCOL 7.3 si 10).

python experiment-2/scripts/verifica2.py hash --scrie        # creeaza experiment-2/scripts/SHA256SUMS (o data, la inghetare)
python experiment-2/scripts/verifica2.py hash                # compara fisierele cu SHA256SUMS (exp. 2 si cele folosite din exp. 1)
python experiment-2/scripts/verifica2.py integritate --faza principal
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2 as C  # noqa: E402
import oracol2  # noqa: E402

BASE = C.EXP2
SUMS = BASE / "scripts" / "SHA256SUMS"
CAMPURI = {"id_rulare", "faza", "bloc", "model", "model_id", "sarcina", "repetitie", "seed", "ordine",
           "incercare", "stare", "motiv", "sesiune", "ora_utc", "rezultat", "evaluare"}
HS = ("h0", "hf", "hv")
FISIER_RULARI = {"principal": "rulari.jsonl", "pilot": "pilot_rulari.jsonl", "minipilot": "minipilot_rulari.jsonl"}
FISIER_PLAN = {"principal": "plan.json", "pilot": "plan_pilot.json", "minipilot": "plan_minipilot.json"}


# ---------------------------------------------------------------- inghetare

def fisiere_inghetate() -> list[Path]:
    lista = [BASE / "PROTOCOL.md"] + [BASE / "data" / n for n in ("sarcini.json", "plan.json", "plan_pilot.json",
                                                                   "plan_minipilot.json")]
    lista += sorted((BASE / "scripts").glob("*.py"))
    return lista


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scrie_sums() -> None:
    linii = [f"{sha256(p)}  {p.relative_to(BASE).as_posix()}" for p in fisiere_inghetate()]
    SUMS.write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    print(f"Scris experiment-2/{SUMS.relative_to(BASE).as_posix()} ({len(linii)} fisiere)")


def verifica_sums() -> list[str]:
    """Fisierele experimentului 2 fata de SHA256SUMS propriu (goala = identic)."""
    if not SUMS.exists():
        return ["lipseste experiment-2/scripts/SHA256SUMS (experimentul 2 nu este inghetat)"]
    asteptat = {}
    for linie in SUMS.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            h, cale = linie.split("  ", 1)
            asteptat[cale] = h
    actual = {}
    for p in fisiere_inghetate():
        if p.exists():
            actual[p.relative_to(BASE).as_posix()] = p
    probleme = []
    for cale, h in asteptat.items():
        if cale not in actual:
            probleme.append(f"lipseste: experiment-2/{cale}")
        elif sha256(actual[cale]) != h:
            probleme.append(f"modificat: experiment-2/{cale}")
    for cale in actual:
        if cale not in asteptat:
            probleme.append(f"fisier nou, neinghetat: experiment-2/{cale}")
    return probleme


def verifica_exp1() -> list[str]:
    """Fisierele experimentului 1 folosite aici trebuie sa fie identice cu SHA256SUMS al experimentului 1."""
    if not C.SUMS1.exists():
        return ["lipseste scripts/SHA256SUMS al experimentului 1"]
    asteptat = {}
    for linie in C.SUMS1.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            h, cale = linie.split("  ", 1)
            asteptat[cale] = h
    folosite = list(C.FOLOSITE_DIN_EXP1) + [c for c in asteptat if c.startswith("data/sarcini/")]
    probleme = []
    for cale in folosite:
        p = C.ROOT / cale
        if cale not in asteptat:
            probleme.append(f"experimentul 1: {cale} nu apare in scripts/SHA256SUMS")
        elif not p.exists():
            probleme.append(f"experimentul 1: lipseste {cale}")
        elif sha256(p) != asteptat[cale]:
            probleme.append(f"experimentul 1: modificat {cale}")
    return probleme + verifica_inventar(asteptat)


def verifica_inventar(asteptat: dict[str, str]) -> list[str]:
    """Audit, B3: inventarul folderelor de sarcini trebuie sa fie exact cel inghetat. Se compara (a) toate fisierele
    din data/sarcini/ cu lista din SHA256SUMS al exp. 1 si (b), pe fiecare sarcina, lista pe care o vede agentul
    (functia files_allowed a agentului v0.1) cu fisierele inghetate ale sarcinii."""
    import agent_v0_1_original as v01          # experimentul 1, inghetat
    inghetate = {c for c in asteptat if c.startswith("data/sarcini/")}
    probleme = []
    if C.SARCINI1_DIR.is_dir():
        reale = {p.relative_to(C.ROOT).as_posix() for p in C.SARCINI1_DIR.rglob("*") if p.is_file()}
        for cale in sorted(reale - inghetate):
            probleme.append(f"experimentul 1: fisier nou, neinghetat: {cale}")
    pe_sarcina: dict[str, set[str]] = {}
    for c in inghetate:
        _, _, sid, nume = c.split("/", 3)
        pe_sarcina.setdefault(sid, set()).add(nume)
    for sid, nume in sorted(pe_sarcina.items()):
        vazute = {p.name for p in v01.files_allowed(C.folder_sarcina(sid))}
        if vazute != nume:
            probleme.append(f"experimentul 1: agentul vede alte fisiere in {sid}: {sorted(vazute)} != {sorted(nume)}")
    return probleme


def sha_manifest() -> str | None:
    """SHA-256 al manifestului experimentului 2 (None daca nu exista inca)."""
    return sha256(SUMS) if SUMS.exists() else None


def verifica_manifest_sesiuni(faza: str = "principal") -> list[str]:
    """Audit, I1: toate sesiunile fazei au rulat cu acelasi manifest, identic cu cel de acum."""
    actual = sha_manifest()
    ses = BASE / "data" / "sesiuni.jsonl"
    if not ses.exists():
        return []
    probleme = []
    for l in ses.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        s = json.loads(l)
        if s.get("faza") == faza and s.get("sha256_manifest") != actual:
            probleme.append(f"sesiunea {s.get('sesiune')} a rulat cu alt manifest SHA256SUMS decat cel de acum")
    return probleme


# ---------------------------------------------------------------- jurnale

def cale_rulari(faza: str) -> Path:
    return BASE / "data" / FISIER_RULARI[faza]


def cale_plan(faza: str) -> Path:
    return BASE / "data" / FISIER_PLAN[faza]


def sarcini() -> dict:
    return {s["id"]: s for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}


class JurnalCorupt(Exception):
    """O linie din mijlocul jurnalului nu poate fi citita (nu doar ultima linie, incompleta)."""


def citeste_rulari(cale: Path) -> list[dict]:
    if not cale.exists():
        return []
    linii = cale.read_text(encoding="utf-8").split("\n")
    out = []
    for i, l in enumerate(linii[:-1], 1):      # ultima bucata (dupa ultimul \n) e goala sau incompleta
        if not l.strip():
            continue
        try:
            out.append(json.loads(l))
        except json.JSONDecodeError as exc:
            raise JurnalCorupt(f"{cale.name}, linia {i}: {exc}") from exc
    return out


def repara_ultima_linie(cale: Path) -> str | None:
    if not cale.exists():
        return None
    date = cale.read_bytes()
    if not date or date.endswith(b"\n"):
        return None
    taiere = date.rfind(b"\n") + 1
    fragment = date[taiere:]
    with cale.with_suffix(cale.suffix + ".fragment").open("ab") as f:
        f.write(fragment + b"\n")
    with cale.open("r+b") as f:
        f.truncate(taiere)
    return f"ultima linie incompleta ({len(fragment)} octeti) mutata in {cale.name}.fragment"


def ultimul_checkpoint(faza: str) -> dict | None:
    ses = BASE / "data" / "sesiuni.jsonl"
    if not ses.exists():
        return None
    linii = [json.loads(l) for l in ses.read_text(encoding="utf-8").splitlines() if l.strip()]
    linii = [l for l in linii if l.get("faza") == faza and l.get("sha256_rulari") and l.get("octeti_rulari") is not None]
    return linii[-1] if linii else None


def verifica_checkpoint(faza: str, exact: bool) -> list[str]:
    cp = ultimul_checkpoint(faza)
    cale = cale_rulari(faza)
    if cp is None:
        return [] if (not cale.exists() or not exact) else ["nu exista nicio sesiune inchisa pentru aceasta faza"]
    # Audit, B4: jurnalul absent este tratat ca jurnal gol (o sesiune oprita inainte de prima rulare consemneaza 0 octeti).
    date = cale.read_bytes() if cale.exists() else b""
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


def integritate(faza: str) -> tuple[bool, list[str], dict]:
    plan = json.loads(cale_plan(faza).read_text(encoding="utf-8"))
    S = sarcini()
    in_plan = {r["id"]: (b, r) for b in plan["blocuri"] for r in b["rulari"]}
    try:
        inreg = citeste_rulari(cale_rulari(faza))
    except JurnalCorupt as exc:
        return False, [str(exc)], {}
    probleme = []
    secventa: dict[str, list[tuple[int, str]]] = {}
    for i, r in enumerate(inreg, 1):
        lipsa = CAMPURI - set(r)
        if lipsa:
            probleme.append(f"linia {i}: campuri lipsa {sorted(lipsa)}")
            continue
        if r["id_rulare"] not in in_plan:
            probleme.append(f"linia {i}: id in afara planului {r['id_rulare']}")
            continue
        b, pr = in_plan[r["id_rulare"]]
        asteptat = (faza, pr["sarcina"], pr["seed"], pr["ordine"], b["model"], b["model_id"], b["bloc"], b["repetitie"])
        gasit = (r["faza"], r["sarcina"], r["seed"], r["ordine"], r["model"], r["model_id"], r["bloc"], r["repetitie"])
        if gasit != asteptat:
            probleme.append(f"linia {i}: nu corespunde planului ({gasit} != {asteptat})")
        if r["stare"] not in ("VALIDA", "INVALIDA"):
            probleme.append(f"linia {i}: stare necunoscuta {r['stare']!r}")
        secventa.setdefault(r["id_rulare"], []).append((r["incercare"], r["stare"]))
        if r["stare"] == "VALIDA":
            s = S[r["sarcina"]]
            if r["rezultat"].get("ordine") != r["ordine"]:
                probleme.append(f"linia {i}: ordinea ramurilor din rezultat difera de plan")
            for h in HS:
                if oracol2.evalueaza(s, r["rezultat"][h]["raspuns"]) != r["evaluare"][h]:
                    probleme.append(f"linia {i}: evaluarea {h} difera de oracol")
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
        p1 = verifica_exp1()
        if p1:
            print("OPRIT: fisierele experimentului 1 folosite aici nu sunt cele inghetate:\n  " + "\n  ".join(p1))
            return 1
        if a.scrie:
            scrie_sums()
            return 0
        probleme = verifica_sums()
        print("IDENTIC cu versiunea inghetata (experimentul 2 si fisierele folosite din experimentul 1)."
              if not probleme else "DIFERENTE:\n  " + "\n  ".join(probleme))
        return 0 if not probleme else 1
    ok, probleme, numar = integritate(a.faza)
    probleme += verifica_checkpoint(a.faza, exact=False)
    print(f"Rulari ({a.faza}): {numar}")
    print("INTEGRITATE OK" if not probleme else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    return 0 if not probleme else 1


if __name__ == "__main__":
    sys.exit(main())
