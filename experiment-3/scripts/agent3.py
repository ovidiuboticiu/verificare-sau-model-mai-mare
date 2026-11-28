"""O rulare a experimentului 3: doar agentul H0 (PROTOCOL 3).

H0 este exact H0 din experimentul 2: bucla agentului v0.1 (agent_h._bucla, experimentul 1), apelul catre LM Studio
(agent_h.apel_lmstudio) si apelantul cu seria de seed-uri seed + 0, + 1, ... (agent_f._chemator, experimentul 2),
toate importate neschimbate. Nu exista ramuri si nici reincercari.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun3  # noqa: E402,F401
import agent_f  # noqa: E402  (experimentul 2, inghetat)

agent_h = agent_f.agent_h                 # experimentul 1, inghetat
v01 = agent_f.v01
EroareInfrastructura = agent_f.EroareInfrastructura
apel_lmstudio = agent_f.apel_lmstudio


def ruleaza_sarcina(intrebare: str, folder: Path, model_id: str, seed: int,
                    apel: Callable[[list[dict], str, int, dict], dict] = apel_lmstudio) -> dict:
    """Executa o rulare H0. Poate ridica EroareInfrastructura (rulare INVALIDA)."""
    apeluri: list[dict] = []
    jurnal: list[dict] = []
    t_start = time.perf_counter()
    msgs = [{"role": "system", "content": v01.SYSTEM}, {"role": "user", "content": intrebare}]
    read_files: dict[str, int] = {}
    raspuns = agent_h._bucla(msgs, read_files, folder, v01.MAX_STEPS,
                             agent_f._chemator(apel, model_id, seed, "agent_H0", apeluri), jurnal, "H0")
    timp = round(time.perf_counter() - t_start, 3)
    return {"h0": {"raspuns": raspuns, "timp_s": timp}, "timp_total_s": timp, "apeluri": apeluri, "jurnal": jurnal}
