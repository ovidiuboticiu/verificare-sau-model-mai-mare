"""O rulare a experimentului 2: H0, apoi doua ramuri independente, F (format, prin cod) si V (LLM) (PROTOCOL 2.2, 4, 5).

Bucla agentului, apelul catre LM Studio, verificatorul LLM si mesajul lui de reincercare sunt IMPORTATE neschimbate
din experimentul 1 (scripts/agent_h.py, care la randul lui importa agentul v0.1). Aici sunt doar ramificarea,
verificarea formatului si seriile de seed-uri.
"""
from __future__ import annotations

import copy
import sys
import time
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2  # noqa: E402,F401
import agent_h  # noqa: E402  (experimentul 1, inghetat)
import oracol2  # noqa: E402

v01 = agent_h.v01
EroareInfrastructura = agent_h.EroareInfrastructura
apel_lmstudio = agent_h.apel_lmstudio

PASI_REINCERCARE = agent_h.PASI_REINCERCARE          # 3, ca in experimentul 1
DECALAJ_VERIFICATOR = agent_h.DECALAJ_SEED_VERIFICATOR   # 1000, ca in experimentul 1
DECALAJ_F = 2000                                     # apelurile agentului in ramura F: seed + 2000 + i
DECALAJ_V = 3000                                     # apelurile agentului la reincercarea din ramura V: seed + 3000 + i

MESAJ_FORMAT = ("Raspuns respins de verificarea de format. Raspunsul final trebuie sa aiba exact forma: "
                "RASPUNS: <valoare> [fisier.txt:Ln]. Trimite din nou raspunsul final in aceasta forma.")


def _chemator(apel, model_id: str, seed_baza: int, rol: str, apeluri: list[dict]) -> Callable[[list[dict]], str]:
    """Un apelant pentru bucla agentului, cu propria serie de seed-uri (seed_baza + 0, + 1, ...)."""
    contor = {"n": 0}

    def cheama(msgs: list[dict]) -> str:
        s = seed_baza + contor["n"]
        contor["n"] += 1
        t0 = time.perf_counter()
        r = apel(msgs, model_id, s, v01.SCHEMA)
        apeluri.append({"rol": rol, "seed": s, "timp_s": round(time.perf_counter() - t0, 3),
                        "tokeni_prompt": r["tokeni_prompt"], "tokeni_completare": r["tokeni_completare"]})
        if not r["continut"].strip():
            return ""          # raspuns gol = eroare de format a modelului (ca in experimentul 1)
        return r["continut"]

    return cheama


def ramura_f(raspuns_h0: str, msgs: list[dict], read_files: dict, folder: Path, model_id: str, seed: int,
             apel, apeluri: list[dict], jurnal: list[dict]) -> dict:
    """PROTOCOL 4: verificarea formatului prin cod si, la nevoie, o singura reincercare."""
    t0 = time.perf_counter()
    ok = oracol2.format_ok(raspuns_h0)
    jurnal.append({"faza": "F", "eveniment": "verificare_format", "format_ok": ok})
    raspuns, nou_acceptat = raspuns_h0, False
    if not ok:
        msgs.append({"role": "user", "content": MESAJ_FORMAT})
        cheama = _chemator(apel, model_id, seed + DECALAJ_F, "agent_F", apeluri)
        nou = agent_h._bucla(msgs, read_files, folder, PASI_REINCERCARE, cheama, jurnal, "F")
        if nou is not None:
            raspuns, nou_acceptat = nou, True
    # Fara reincercare, ramura F nu face niciun apel: durata este 0 prin conventie (PROTOCOL 4; audit, M1).
    durata = round(time.perf_counter() - t0, 3) if not ok else 0.0
    return {"raspuns": raspuns, "declansata": not ok, "raspuns_nou_acceptat": nou_acceptat, "durata_s": durata}


def ramura_v(raspuns_h0: str, intrebare: str, msgs: list[dict], read_files: dict, folder: Path, model_id: str,
             seed: int, apel, apeluri: list[dict], jurnal: list[dict]) -> dict:
    """PROTOCOL 5: H1 din experimentul 1, identic (cu exceptia seriei de seed-uri a reincercarii)."""
    t0 = time.perf_counter()
    verificare = {"apelata": True, "corect": None, "problema": None, "json_invalid": False}
    reincercare = {"facuta": False, "raspuns_nou_acceptat": False}
    dovezi = agent_h.text_linii_citate(folder, raspuns_h0)
    prompt = agent_h.PROMPT_VERIFICATOR.format(intrebare=intrebare, raspuns=raspuns_h0, dovezi=dovezi)
    s = seed + DECALAJ_VERIFICATOR
    tv = time.perf_counter()
    r = apel([{"role": "user", "content": prompt}], model_id, s, agent_h.SCHEMA_VERIFICATOR)
    apeluri.append({"rol": "verificator", "seed": s, "timp_s": round(time.perf_counter() - tv, 3),
                    "tokeni_prompt": r["tokeni_prompt"], "tokeni_completare": r["tokeni_completare"]})
    jurnal.append({"faza": "V", "eveniment": "verificare_raw", "raw": r["continut"]})
    d = agent_h.parseaza_verificare(r["continut"])
    if d is None:
        verificare["json_invalid"] = True
        verificare["corect"] = True
    else:
        verificare["corect"], verificare["problema"] = d["corect"], d["problema"]
    raspuns = raspuns_h0
    if verificare["corect"] is False:
        reincercare["facuta"] = True
        msgs.append({"role": "user", "content": agent_h.MESAJ_REINCERCARE.format(problema=verificare["problema"])})
        cheama = _chemator(apel, model_id, seed + DECALAJ_V, "agent_V", apeluri)
        nou = agent_h._bucla(msgs, read_files, folder, PASI_REINCERCARE, cheama, jurnal, "V")
        if nou is not None:
            reincercare["raspuns_nou_acceptat"] = True
            raspuns = nou
    return {"raspuns": raspuns, "verificare": verificare, "reincercare": reincercare,
            "durata_s": round(time.perf_counter() - t0, 3)}


def ruleaza_sarcina(intrebare: str, folder: Path, model_id: str, seed: int, ordine: str,
                    apel: Callable[[list[dict], str, int, dict], dict] = apel_lmstudio) -> dict:
    """Executa o rulare (H0 + ramurile in ordinea data, 'FV' sau 'VF'). Poate ridica EroareInfrastructura."""
    if ordine not in ("FV", "VF"):
        raise ValueError(f"ordine necunoscuta: {ordine!r}")
    apeluri: list[dict] = []
    jurnal: list[dict] = []
    t_start = time.perf_counter()
    msgs = [{"role": "system", "content": v01.SYSTEM}, {"role": "user", "content": intrebare}]
    read_files: dict[str, int] = {}
    raspuns_h0 = agent_h._bucla(msgs, read_files, folder, v01.MAX_STEPS,
                                _chemator(apel, model_id, seed, "agent_H0", apeluri), jurnal, "H0")
    timp_h0 = round(time.perf_counter() - t_start, 3)

    f = v = None
    if raspuns_h0 is not None:
        for ramura in ordine:
            # Fiecare ramura porneste din starea de la sfarsitul lui H0, cu propria copie (PROTOCOL 2.2).
            m, rf = copy.deepcopy(msgs), dict(read_files)
            if ramura == "F":
                f = ramura_f(raspuns_h0, m, rf, folder, model_id, seed, apel, apeluri, jurnal)
            else:
                v = ramura_v(raspuns_h0, intrebare, m, rf, folder, model_id, seed, apel, apeluri, jurnal)
    if f is None:
        f = {"raspuns": None, "declansata": False, "raspuns_nou_acceptat": False, "durata_s": 0.0}
    if v is None:
        v = {"raspuns": None, "verificare": {"apelata": False, "corect": None, "problema": None, "json_invalid": False},
             "reincercare": {"facuta": False, "raspuns_nou_acceptat": False}, "durata_s": 0.0}

    return {
        "ordine": ordine,
        "h0": {"raspuns": raspuns_h0, "timp_s": timp_h0},
        "hf": {"raspuns": f["raspuns"], "timp_s": round(timp_h0 + f["durata_s"], 3), "durata_ramura_s": f["durata_s"],
               "declansata": f["declansata"], "raspuns_nou_acceptat": f["raspuns_nou_acceptat"]},
        "hv": {"raspuns": v["raspuns"], "timp_s": round(timp_h0 + v["durata_s"], 3), "durata_ramura_s": v["durata_s"],
               "verificare": v["verificare"], "reincercare": v["reincercare"]},
        "timp_total_s": round(time.perf_counter() - t_start, 3),
        "apeluri": apeluri,
        "jurnal": jurnal,
    }
