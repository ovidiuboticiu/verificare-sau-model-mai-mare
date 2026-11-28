"""Genereaza o singura data planurile experimentului 3 (PROTOCOL 5): experiment-3/data/plan_pilot.json si plan.json.

Ruleaza (din radacina repo-ului): python experiment-3/scripts/plan3.py
Determinist (seed fix): regenerarea produce exact aceleasi fisiere.

Un bloc = o repetitie = cele 25 de sarcini x cele 2 sufixe (50 de rulari), in ordine amestecata, ca ambele sufixe
sa ruleze in acelasi interval de timp. Seed-ul unei rulari depinde doar de (faza, sarcina, repetitie): este acelasi
pentru S1 si S2 (perechi) si diferit de toate seed-urile experimentelor 1 si 2.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun3 as C  # noqa: E402

SEED_PLAN = 20261128
REPETITII = {"pilot": 1, "principal": 3}
FISIER_PLAN = {"principal": "plan.json", "pilot": "plan_pilot.json"}
PLANURI_EXP1 = [C.ROOT / "data" / n for n in ("plan.json", "plan_pilot.json")]
PLANURI_EXP2 = [C.EXP2 / "data" / n for n in ("plan.json", "plan_pilot.json", "plan_minipilot.json")]


def _seed(faza: str, sarcina: str, repetitie: int, k: int) -> int:
    h = int(hashlib.sha256(f"exp3|{faza}|{sarcina}|{repetitie}|{k}".encode()).hexdigest(), 16)
    return (h % 200_000) * 10_000          # < 2^31; spatiere de 10000, apelurile H0 adauga +0..+5


def seed_rulare(faza: str, sarcina: str, repetitie: int, ocupate: set[int]) -> int:
    """Acelasi seed pentru S1 si S2. Regula determinista: k = 0, 1, 2, ... pana la primul seed care nu apare in
    experimentele 1 si 2 si nici deja in experimentul 3 (`ocupate`, completat pe masura ce se aloca)."""
    k = 0
    while _seed(faza, sarcina, repetitie, k) in ocupate:
        k += 1
    s = _seed(faza, sarcina, repetitie, k)
    ocupate.add(s)
    return s


def construieste(faza: str, sarcini: list[str], ocupate: set[int]) -> dict:
    rng = random.Random(f"{SEED_PLAN}|{faza}")
    blocuri = []
    for k in range(1, REPETITII[faza] + 1):
        seeds = {s: seed_rulare(faza, s, k, ocupate) for s in sarcini}
        perechi = [(s, x) for s in sarcini for x in C.SUFIXE]
        rng.shuffle(perechi)
        blocuri.append({
            "bloc": k, "model": C.MODEL, "model_id": C.MODEL_ID, "repetitie": k,
            "rulari": [{"id": f"{faza}-B{k}-{x}-{s}-R{k}", "sarcina": s, "sufix": x, "seed": seeds[s]}
                       for s, x in perechi],
        })
    return {"faza": faza, "seed_plan": SEED_PLAN, "model": C.MODEL, "model_id": C.MODEL_ID, "sufixe": list(C.SUFIXE),
            "blocuri": blocuri}


def seeds_anterioare() -> set[int]:
    """Toate seed-urile de rulare ale experimentelor 1 si 2 (toate fazele)."""
    out = set()
    for p in PLANURI_EXP1 + PLANURI_EXP2:
        out |= {r["seed"] for b in json.loads(p.read_text(encoding="utf-8"))["blocuri"] for r in b["rulari"]}
    return out


def verifica_seeduri(planuri: dict) -> list[str]:
    """Audit, M2: fiecare cheie distincta (faza, sarcina, repetitie) are exact ambele sufixe, cu un singur seed;
    seed-urile sunt unice intre chei (verificat pe lista, nu dupa conversia la multime) si noi fata de exp. 1 si 2."""
    probleme = []
    pe_cheie: dict[tuple, dict] = {}
    for f, p in planuri.items():
        for b in p["blocuri"]:
            for r in b["rulari"]:
                d = pe_cheie.setdefault((f, r["sarcina"], b["repetitie"]), {"sufixe": [], "seeds": set()})
                d["sufixe"].append(r["sufix"])
                d["seeds"].add(r["seed"])
    seeds = []
    for cheie, d in sorted(pe_cheie.items()):
        if sorted(d["sufixe"]) != sorted(C.SUFIXE):
            probleme.append(f"{cheie}: sufixe {sorted(d['sufixe'])} in loc de {list(C.SUFIXE)}")
        if len(d["seeds"]) != 1:
            probleme.append(f"{cheie}: S1 si S2 nu au acelasi seed")
        seeds += sorted(d["seeds"])
    if len(seeds) != len(set(seeds)):
        probleme.append("acelasi seed la doua chei distincte (faza, sarcina, repetitie)")
    if set(seeds) & seeds_anterioare():
        probleme.append("seed-uri comune cu experimentele 1 sau 2")
    return probleme


def main() -> None:
    # Audit, I1: sursele (inclusiv planurile experimentelor 1 si 2) se verifica inainte de generare.
    import verifica3
    probleme = verifica3.verifica_dependente()
    if probleme:
        raise SystemExit("OPRIT: experimentele 1 si 2 nu sunt versiunile inghetate: " + "; ".join(probleme))
    sarcini = sorted(C.sarcini()["S2"])
    ocupate = seeds_anterioare()
    planuri = {f: construieste(f, sarcini, ocupate) for f in C.FAZE}     # ordinea fixa: pilot, apoi principal
    probleme = verifica_seeduri(planuri)
    if probleme:
        raise SystemExit("OPRIT: " + "; ".join(probleme))
    (C.EXP3 / "data").mkdir(parents=True, exist_ok=True)
    for f, p in planuri.items():
        (C.EXP3 / "data" / FISIER_PLAN[f]).write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n",
                                                      encoding="utf-8", newline="\n")
        n = sum(len(b["rulari"]) for b in p["blocuri"])
        print(f"experiment-3/data/{FISIER_PLAN[f]}: {len(p['blocuri'])} blocuri, {n} rulari")


if __name__ == "__main__":
    main()
