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


class JurnalCorupt(Exception):
    """O linie din mijlocul jurnalului nu poate fi citita (nu doar ultima linie, incompleta)."""


def citeste_rulari(cale: Path) -> list[dict]:
    """Citeste jurnalul JSONL. O ultima linie incompleta (scriere intrerupta) este ignorata aici si
    recuperata explicit de repara_ultima_linie(); orice alta linie corupta ridica JurnalCorupt."""
    if not cale.exists():
        return []
    text = cale.read_text(encoding="utf-8")
    linii = text.split("\n")
    complete, rest = linii[:-1], linii[-1]          # rest = ce urmeaza dupa ultimul \n (gol daca fisierul e complet)
    out = []
    for i, l in enumerate(complete, 1):
        if not l.strip():
            continue
        try:
            out.append(json.loads(l))
        except json.JSONDecodeError as exc:
            raise JurnalCorupt(f"{cale.name}, linia {i}: {exc}") from exc
    return out


def repara_ultima_linie(cale: Path) -> str | None:
    """Daca ultima linie e incompleta (fara \\n final), o muta intr-un fisier .fragment si o scoate din jurnal.
    Intoarce un mesaj pentru jurnalul sesiunii sau None daca nu a fost nimic de reparat."""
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
    """Ultima sesiune inchisa a fazei (din data/sesiuni.jsonl), cu SHA-256 si dimensiunea jurnalului."""
    ses = BASE / "data" / "sesiuni.jsonl"
    if not ses.exists():
        return None
    linii = [json.loads(l) for l in ses.read_text(encoding="utf-8").splitlines() if l.strip()]
    linii = [l for l in linii if l.get("faza") == faza and l.get("sha256_rulari") and l.get("octeti_rulari") is not None]
    return linii[-1] if linii else None


def verifica_checkpoint(faza: str, exact: bool) -> list[str]:
    """Compara jurnalul cu ultimul checkpoint. exact=False (la reluare): prefixul consemnat trebuie sa fie identic,
    liniile complete adaugate dupa el sunt permise. exact=True (inainte de analiza): fisierul trebuie sa fie identic."""
    cp = ultimul_checkpoint(faza)
    cale = cale_rulari(faza)
    if cp is None:
        return [] if (not cale.exists() or not exact) else ["nu exista nicio sesiune inchisa pentru aceasta faza"]
    if not cale.exists():
        return ["jurnalul de rulari lipseste, desi exista sesiuni consemnate"]
    date = cale.read_bytes()
    n = cp["octeti_rulari"]
    if len(date) < n:
        return [f"jurnalul este mai scurt decat la ultima sesiune ({len(date)} < {n} octeti)"]
    if hashlib.sha256(date[:n]).hexdigest() != cp["sha256_rulari"]:
        return ["continutul consemnat la ultima sesiune a fost modificat (SHA-256 diferit)"]
    if exact and len(date) != n:
        return ["jurnalul are linii adaugate dupa ultima sesiune inchisa; inchide o sesiune inainte de analiza"]
    return []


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
        asteptat = (faza, pr["sarcina"], pr["seed"], b["model"], b["model_id"], b["bloc"], b["repetitie"])
        gasit = (r["faza"], r["sarcina"], r["seed"], r["model"], r["model_id"], r["bloc"], r["repetitie"])
        if gasit != asteptat:
            probleme.append(f"linia {i}: nu corespunde planului ({gasit} != {asteptat})")
        if r["stare"] not in ("VALIDA", "INVALIDA"):
            probleme.append(f"linia {i}: stare necunoscuta {r['stare']!r}")
        secventa.setdefault(r["id_rulare"], []).append((r["incercare"], r["stare"]))
        if r["stare"] == "VALIDA":
            s = sarcini[r["sarcina"]]
            for h in ("h0", "h1"):
                if oracol.evalueaza(s, r["rezultat"][h]["raspuns"])["reusita"] != r[f"evaluare_{h}"]["reusita"]:
                    probleme.append(f"linia {i}: evaluarea {h} difera de oracol")
    # Secvente permise pe ID (PROTOCOL 6.4): V1 | I1 | I1,V2 | I1,I2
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
    probleme += verifica_checkpoint(a.faza, exact=False)
    ok = not probleme
    print(f"Rulari ({a.faza}): {numar}")
    print("INTEGRITATE OK" if ok else "PROBLEME DE INTEGRITATE:\n  " + "\n  ".join(probleme))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
