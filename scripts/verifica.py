"""Inghetare (SHA-256) si integritatea datelor (PROTOCOL 6.3 si 9).

python scripts/verifica.py hash --scrie          # creeaza scripts/SHA256SUMS (o singura data, la inghetare)
python scripts/verifica.py hash                  # compara fisierele de pe laptop cu SHA256SUMS
python scripts/verifica.py integritate --faza principal   # verifica data/rulari.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oracol  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
SUMS = BASE / "scripts" / "SHA256SUMS"
CAMPURI = {"id_rulare", "faza", "bloc", "model", "model_id", "sarcina", "repetitie", "seed",
           "incercare", "stare", "motiv", "sesiune", "ora_utc", "rezultat", "evaluare_h0", "evaluare_h1"}


def fisiere_inghetate() -> list[Path]:
    lista = [BASE / "PROTOCOL.md", BASE / "data" / "sarcini.json", BASE / "data" / "plan.json",
             BASE / "data" / "plan_pilot.json"]
    lista += sorted((BASE / "scripts").glob("*.py"))
    lista += sorted(p for p in (BASE / "data" / "sarcini").rglob("*") if p.is_file())
    return lista


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def scrie_sums() -> None:
    linii = [f"{sha256(p)}  {p.relative_to(BASE).as_posix()}" for p in fisiere_inghetate()]
    SUMS.write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    print(f"Scris {SUMS.relative_to(BASE).as_posix()} ({len(linii)} fisiere)")


def verifica_sums() -> list[str]:
    """Intoarce lista de probleme (goala = totul identic cu versiunea inghetata)."""
    if not SUMS.exists():
        return ["lipseste scripts/SHA256SUMS (experimentul nu este inghetat)"]
    asteptat = {}
    for linie in SUMS.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            h, cale = linie.split("  ", 1)
            asteptat[cale] = h
    actual = {p.relative_to(BASE).as_posix(): p for p in fisiere_inghetate()}
    probleme = []
    for cale, h in asteptat.items():
        if cale not in actual:
            probleme.append(f"lipseste: {cale}")
        elif sha256(actual[cale]) != h:
            probleme.append(f"modificat: {cale}")
    for cale in actual:
        if cale not in asteptat:
            probleme.append(f"fisier nou, neinghetat: {cale}")
    return probleme


def cale_rulari(faza: str) -> Path:
    return BASE / "data" / ("rulari.jsonl" if faza == "principal" else "pilot_rulari.jsonl")


def cale_plan(faza: str) -> Path:
    return BASE / "data" / ("plan.json" if faza == "principal" else "plan_pilot.json")


def citeste_rulari(cale: Path) -> list[dict]:
    if not cale.exists():
        return []
    return [json.loads(l) for l in cale.read_text(encoding="utf-8").splitlines() if l.strip()]


def stare_plan(faza: str) -> dict:
    """Pentru fiecare rulare din plan: 'valida', 'invalida_definitiv', 'de_reluat' sau 'neinceputa'."""
    plan = json.loads(cale_plan(faza).read_text(encoding="utf-8"))
    inreg = citeste_rulari(cale_rulari(faza))
    pe_id: dict[str, list[dict]] = {}
    for r in inreg:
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
    sarcini = {s["id"]: s for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}
    in_plan = {r["id"]: (b, r) for b in plan["blocuri"] for r in b["rulari"]}
    inreg = citeste_rulari(cale_rulari(faza))
    probleme = []
    vazute = set()
    for i, r in enumerate(inreg, 1):
        lipsa = CAMPURI - set(r)
        if lipsa:
            probleme.append(f"linia {i}: campuri lipsa {sorted(lipsa)}")
            continue
        cheie = (r["id_rulare"], r["incercare"])
        if cheie in vazute:
            probleme.append(f"linia {i}: dublura {cheie}")
        vazute.add(cheie)
        if r["id_rulare"] not in in_plan:
            probleme.append(f"linia {i}: id in afara planului {r['id_rulare']}")
            continue
        b, pr = in_plan[r["id_rulare"]]
        if (r["sarcina"], r["seed"], r["model"], r["bloc"]) != (pr["sarcina"], pr["seed"], b["model"], b["bloc"]):
            probleme.append(f"linia {i}: nu corespunde planului")
        if r["incercare"] not in (1, 2):
            probleme.append(f"linia {i}: incercare invalida")
        if r["stare"] == "VALIDA":
            s = sarcini[r["sarcina"]]
            for h in ("h0", "h1"):
                if oracol.evalueaza(s, r["rezultat"][h]["raspuns"])["reusita"] != r[f"evaluare_{h}"]["reusita"]:
                    probleme.append(f"linia {i}: evaluarea {h} difera de oracol")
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
    g.add_argument("--faza", choices=["principal", "pilot"], default="principal")
    a = ap.parse_args()
    if a.cmd == "hash":
        if a.scrie:
            scrie_sums()
            return 0
        probleme = verifica_sums()
        print("IDENTIC cu versiunea inghetata." if not probleme else "DIFERENTE:\n  " + "\n  ".join(probleme))
        return 0 if not probleme else 1
    ok, probleme, numar = integritate(a.faza)
    print(f"Rulari ({a.faza}): {numar}")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
