"""Genereaza o singura data planul de rulare (PROTOCOL 6.2): data/plan.json si data/plan_pilot.json.

Ruleaza: python scripts/plan.py
Planul este determinist (seed fix), deci regenerarea produce exact aceleasi fisiere.
"""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SEED_PLAN = 20261127

MODELE = {"4B": "qwen3-4b-instruct-2507", "9B": "qwen3.5-9b"}
ORDINE_BLOCURI = ["4B", "9B", "9B", "4B", "4B", "9B"]   # 3 repetitii pe model, alternant
REPETITII = 3


def seed_rulare(faza: str, sarcina: str, repetitie: int) -> int:
    """Acelasi seed pentru 4B si 9B (perechi). Spatiere de 10000 intre seed-uri: fiecare apel adauga +n."""
    h = int(hashlib.sha256(f"{faza}|{sarcina}|{repetitie}".encode()).hexdigest(), 16)
    return (h % 200_000) * 10_000          # < 2^31


def construieste(faza: str, ordine_blocuri: list[str], sarcini: list[str]) -> dict:
    rng = random.Random(f"{SEED_PLAN}|{faza}")
    rep_curenta = {m: 0 for m in MODELE}
    blocuri = []
    for i, m in enumerate(ordine_blocuri, 1):
        rep_curenta[m] += 1
        ordine = sarcini[:]
        rng.shuffle(ordine)
        blocuri.append({
            "bloc": i, "model": m, "model_id": MODELE[m], "repetitie": rep_curenta[m],
            "rulari": [{"id": f"{faza}-B{i}-{m}-{s}-R{rep_curenta[m]}", "sarcina": s,
                        "seed": seed_rulare(faza, s, rep_curenta[m])} for s in ordine],
        })
    return {"faza": faza, "seed_plan": SEED_PLAN, "modele": MODELE, "blocuri": blocuri}


def main() -> None:
    sarcini = [s["id"] for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]]
    principal = construieste("principal", ORDINE_BLOCURI, sarcini)
    pilot = construieste("pilot", ["4B", "9B"], sarcini)
    for nume, plan in (("plan.json", principal), ("plan_pilot.json", pilot)):
        (BASE / "data" / nume).write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n",
                                          encoding="utf-8", newline="\n")
        n = sum(len(b["rulari"]) for b in plan["blocuri"])
        print(f"data/{nume}: {len(plan['blocuri'])} blocuri, {n} rulari")
    seeds_p = {r["seed"] for b in principal["blocuri"] for r in b["rulari"]}
    seeds_pi = {r["seed"] for b in pilot["blocuri"] for r in b["rulari"]}
    assert not seeds_p & seeds_pi, "seed-urile pilotului trebuie sa difere de cele principale"


if __name__ == "__main__":
    main()
