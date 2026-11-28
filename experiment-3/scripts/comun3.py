"""Cai comune si importul fisierelor inghetate ale experimentelor 1 si 2 (PROTOCOL 3, 4, 12).

Experimentul 3 nu copiaza codul experimentelor anterioare: il importa.
- din experimentul 1 (scripts/): agentul v0.1, bucla agentului (agent_h._bucla), apelul catre LM Studio, oracolul;
- din experimentul 2 (experiment-2/scripts/): scorarile (oracol2), cele doua sufixe (sarcini2.SUFIX_EXP1/SUFIX_EXP2),
  apelantul cu seriile de seed-uri al lui H0 (agent_f._chemator) si verificarile de integritate (verifica2).
Ordinea in sys.path: experiment-3/scripts, apoi experiment-2/scripts, apoi scripts/ (adaugat de comun2).
Scripturile experimentului 3 au sufixul „3” ca sa nu existe coliziuni la import.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True            # nu scriem __pycache__ in folderele inghetate ale experimentelor 1 si 2

EXP3 = Path(__file__).resolve().parent.parent      # experiment-3/
ROOT = EXP3.parent                                 # radacina repo-ului (experimentul 1)
EXP2 = ROOT / "experiment-2"
SCRIPTS1 = ROOT / "scripts"
SCRIPTS2 = EXP2 / "scripts"
SUMS1 = SCRIPTS1 / "SHA256SUMS"
SUMS2 = SCRIPTS2 / "SHA256SUMS"

# SHA-256 al manifestelor inghetate (tagurile v1.0-inghetat si v2.0-inghetat). Daca un manifest ar fi regenerat
# impreuna cu fisierele pe care le descrie, verificarea fata de manifest nu ar mai vedea diferenta; de aceea
# manifestele insele sunt fixate aici (iar acest fisier este in manifestul experimentului 3).
SHA_SUMS1 = "64b69d512a750444fe371008c87d028403fb6b7af9f111665dba88a355ad07b7"
SHA_SUMS2 = "2b5b9345c34c1f606a0d0e2d8ea389515d3103942a220fe5823de8c6e709bab6"

if str(SCRIPTS2) not in sys.path:
    sys.path.insert(1, str(SCRIPTS2))
import comun2  # noqa: E402,F401  (adauga scripts/ al experimentului 1 la finalul sys.path)

SARCINI_S1 = ROOT / "data" / "sarcini.json"            # intrebarile exp. 1: corpul + SUFIX_EXP1
SARCINI_S2 = EXP2 / "data" / "sarcini.json"            # intrebarile exp. 2: acelasi corp + SUFIX_EXP2
SUFIXE = ("S1", "S2")
MODEL = "4B"
MODEL_ID = "qwen3-4b-instruct-2507"
FAZE = ("pilot", "principal")


def folder_sarcina(sid: str) -> Path:
    return comun2.folder_sarcina(sid)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _citeste(p: Path) -> dict:
    return {s["id"]: s for s in json.loads(p.read_text(encoding="utf-8"))["sarcini"]}


def sarcini() -> dict[str, dict[str, dict]]:
    """{'S1': {id: sarcina}, 'S2': {id: sarcina}}, citite din fisierele inghetate ale experimentelor 1 si 2."""
    return {"S1": _citeste(SARCINI_S1), "S2": _citeste(SARCINI_S2)}
