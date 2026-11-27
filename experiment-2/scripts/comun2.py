"""Cai comune si importul fisierelor inghetate ale experimentului 1 (PROTOCOL 3, 6.1, 12).

Experimentul 2 nu copiaza codul experimentului 1: il importa din scripts/ (radacina repo-ului).
Directorul experiment-2/scripts este primul in sys.path, iar scripts/ al experimentului 1 este adaugat la final;
de aceea scripturile experimentului 2 au nume cu sufixul „2” (fara coliziuni la import).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True            # nu scriem __pycache__ in folderul inghetat al experimentului 1

EXP2 = Path(__file__).resolve().parent.parent      # experiment-2/
ROOT = EXP2.parent                                 # radacina repo-ului (experimentul 1)
SCRIPTS1 = ROOT / "scripts"
SARCINI1_DIR = ROOT / "data" / "sarcini"
SARCINI1_JSON = ROOT / "data" / "sarcini.json"
SUMS1 = SCRIPTS1 / "SHA256SUMS"

if str(SCRIPTS1) not in sys.path:
    sys.path.append(str(SCRIPTS1))

# Fisierele experimentului 1 folosite de experimentul 2 (verificate cu SHA256SUMS al experimentului 1).
FOLOSITE_DIN_EXP1 = ["scripts/agent_v0_1_original.py", "scripts/agent_h.py", "scripts/oracol.py",
                     "data/sarcini.json"]          # + toate fisierele din data/sarcini/

MODELE = {"4B": "qwen3-4b-instruct-2507", "9B": "qwen3.5-9b"}
FAZE = ("pilot", "minipilot", "principal")


def folder_sarcina(sid: str) -> Path:
    return SARCINI1_DIR / sid
