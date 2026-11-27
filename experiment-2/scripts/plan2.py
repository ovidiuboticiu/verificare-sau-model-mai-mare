"""Genereaza o singura data planurile experimentului 2 (PROTOCOL 7.2):
experiment-2/data/plan_pilot.json, plan_minipilot.json si plan.json.

Ruleaza (din radacina repo-ului): python experiment-2/scripts/plan2.py
Determinist (seed fix): regenerarea produce exact aceleasi fisiere.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2 as C  # noqa: E402

SEED_PLAN = 20261127
ORDINE_BLOCURI = {"principal": ["4B", "9B", "9B", "4B", "4B", "9B"],   # 3 repetitii pe model, ca in exp. 1
                  "pilot": ["4B", "9B"], "minipilot": ["4B", "9B"]}
FISIER_PLAN = {"principal": "plan.json", "pilot": "plan_pilot.json", "minipilot": "plan_minipilot.json"}


def seed_rulare(faza: str, sarcina: str, repetitie: int) -> int:
    """Acelasi seed pentru 4B si 9B (perechi). Spatiere de 10000: apelurile adauga +0..+5 (H0), +1000 (verificator),
    +2000.. (ramura F), +3000.. (reincercarea din ramura V)."""
    h = int(hashlib.sha256(f"exp2|{faza}|{sarcina}|{repetitie}".encode()).hexdigest(), 16)
    return (h % 200_000) * 10_000          # < 2^31


def ordine_ramuri(faza: str, sarcini: list[str], repetitie: int) -> dict[str, str]:
    """Ordinea ramurilor pe sarcina, pentru o repetitie: 12 sau 13 din fiecare fel, aceeasi la ambele modele."""
    ids = sorted(sarcini)
    random.Random(f"{SEED_PLAN}|{faza}|ordine|{repetitie}").shuffle(ids)
    prima, a_doua = ("FV", "VF") if repetitie % 2 == 1 else ("VF", "FV")
    jum = (len(ids) + 1) // 2
    return {s: (prima if i < jum else a_doua) for i, s in enumerate(ids)}


def construieste(faza: str, sarcini: list[str]) -> dict:
    rng = random.Random(f"{SEED_PLAN}|{faza}")
    rep_curenta = {m: 0 for m in C.MODELE}
    blocuri = []
    for i, m in enumerate(ORDINE_BLOCURI[faza], 1):
        rep_curenta[m] += 1
        k = rep_curenta[m]
        ordine = sarcini[:]
        rng.shuffle(ordine)
        ram = ordine_ramuri(faza, sarcini, k)
        blocuri.append({
            "bloc": i, "model": m, "model_id": C.MODELE[m], "repetitie": k,
            "rulari": [{"id": f"{faza}-B{i}-{m}-{s}-R{k}", "sarcina": s, "seed": seed_rulare(faza, s, k),
                        "ordine": ram[s]} for s in ordine],
        })
    return {"faza": faza, "seed_plan": SEED_PLAN, "modele": C.MODELE, "blocuri": blocuri}


def seeds_exp1() -> set[int]:
    out = set()
    for nume in ("plan.json", "plan_pilot.json"):
        p = C.ROOT / "data" / nume
        if p.exists():
            out |= {r["seed"] for b in json.loads(p.read_text(encoding="utf-8"))["blocuri"] for r in b["rulari"]}
    return out


def main() -> None:
    sarcini = [s["id"] for s in json.loads((C.EXP2 / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]]
    planuri = {f: construieste(f, sarcini) for f in C.FAZE}
    # Seed-uri distincte intre faze, fata de experimentul 1, si fara suprapunerea intervalelor de apel.
    toate = []
    for f, p in planuri.items():
        toate += sorted({r["seed"] for b in p["blocuri"] for r in b["rulari"]})
    vechi = seeds_exp1()
    if len(toate) != len(set(toate)) or set(toate) & vechi:
        raise SystemExit("OPRIT: seed-uri care se repeta intre faze sau fata de experimentul 1")
    for f, p in planuri.items():
        (C.EXP2 / "data" / FISIER_PLAN[f]).write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n",
                                                      encoding="utf-8", newline="\n")
        n = sum(len(b["rulari"]) for b in p["blocuri"])
        print(f"experiment-2/data/{FISIER_PLAN[f]}: {len(p['blocuri'])} blocuri, {n} rulari")


if __name__ == "__main__":
    main()
