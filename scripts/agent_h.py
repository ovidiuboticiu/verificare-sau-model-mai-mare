"""Agentul experimentului: H0 (agent.py v0.1) si H1 (H0 + verificare pe dovezi), masurate in aceeasi rulare.

Instrumentele, schema, promptul de sistem, poarta de citare si MAX_STEPS sunt importate NESCHIMBATE din
agent_v0_1_original.py (copie fidela a agent.py v0.1). Bucla H0 de mai jos reproduce linie cu linie
functia execute() din v0.1; diferentele sunt doar cele din PROTOCOL 3 (puncte 1-6) si sunt marcate [MOD-n].
"""
from __future__ import annotations

import http.client
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

import agent_v0_1_original as v01

API = "http://127.0.0.1:1234/v1"
TIMEOUT_APEL_S = 240                      # [MOD-6]
ESANTIONARE = {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "repeat_penalty": 1.0}   # [MOD-2]
MAX_TOKENS = 450                          # ca in v0.1
PASI_REINCERCARE = 3                      # PROTOCOL 4.3
DECALAJ_SEED_VERIFICATOR = 1000           # PROTOCOL 4.2

SCHEMA_VERIFICATOR = {
    "type": "json_schema",
    "json_schema": {
        "name": "verificare",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {"corect": {"type": "boolean"}, "problema": {"type": "string"}},
            "required": ["corect", "problema"],
            "additionalProperties": False,
        },
    },
}

PROMPT_VERIFICATOR = (
    "Esti verificatorul unui agent. Intrebarea: «{intrebare}». Raspunsul agentului: «{raspuns}». "
    "Textul exact al liniilor citate: «{dovezi}». Verifica: (1) raspunsul este sustinut de liniile citate; "
    "(2) daca intrebarea cere un calcul, refa calculul pas cu pas; (3) raspunsul respecta forma ceruta in "
    "intrebare. Daca totul este in regula, corect=true si problema=\"\". Altfel, corect=false si descrie "
    "problema intr-o propozitie. Returneaza exclusiv JSON."
)
MESAJ_REINCERCARE = ("Verificarea a gasit o problema: «{problema}». Corecteaza raspunsul; "
                     "poti folosi din nou instrumentele.")


class EroareInfrastructura(Exception):
    """Rulare INVALIDA (PROTOCOL 3, punctele 5-6): nu este o greseala a modelului."""


# ---------------------------------------------------------------- apelul catre LM Studio

def apel_lmstudio(messages: list[dict], model_id: str, seed: int, schema: dict) -> dict:
    """Un apel /chat/completions. Intoarce {'continut', 'tokeni_prompt', 'tokeni_completare'}."""
    payload = {
        "model": model_id,
        "messages": messages,
        **ESANTIONARE,
        "seed": seed,                     # [MOD-3]
        "max_tokens": MAX_TOKENS,
        "stream": False,
        "response_format": schema,
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(f"{API}/chat/completions", data=data,
                                 headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_APEL_S) as reply:
            corp = reply.read()
        raspuns = json.loads(corp.decode("utf-8"))   # anvelopa HTTP; JSON-ul modelului se verifica separat
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise EroareInfrastructura(f"raspuns HTTP necitibil: {exc}") from exc
    except urllib.error.HTTPError as exc:
        if exc.code >= 500:
            raise EroareInfrastructura(f"HTTP {exc.code}") from exc
        raise EroareInfrastructura(f"HTTP {exc.code}: {exc.read(300).decode('utf-8', 'replace')}") from exc
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, http.client.HTTPException) as exc:
        raise EroareInfrastructura(f"retea/timeout: {exc}") from exc
    durata = time.monotonic() - t0
    if durata > TIMEOUT_APEL_S:                                                                # [MOD-6]
        raise EroareInfrastructura(f"apel de {durata:.0f} s, peste limita de {TIMEOUT_APEL_S} s")
    try:
        mesaj = raspuns["choices"][0]["message"]
    except (KeyError, IndexError, TypeError) as exc:
        raise EroareInfrastructura("raspuns LM Studio fara choices[0].message") from exc
    continut = mesaj.get("content") or ""
    rationament = mesaj.get("reasoning_content") or mesaj.get("reasoning") or ""
    if (isinstance(rationament, str) and rationament.strip()) or "<think>" in continut:   # [MOD-5]
        raise EroareInfrastructura("rationament detectat in raspunsul modelului")
    usage = raspuns.get("usage") or {}
    detalii = usage.get("completion_tokens_details") or {}
    if (detalii.get("reasoning_tokens") or 0) > 0:                                              # [MOD-5]
        raise EroareInfrastructura(f"rationament raportat de server ({detalii['reasoning_tokens']} tokeni)")
    return {"continut": continut,
            "tokeni_prompt": usage.get("prompt_tokens"),
            "tokeni_completare": usage.get("completion_tokens")}


# ---------------------------------------------------------------- utilitare

def text_linii_citate(folder: Path, raspuns: str) -> str:
    bucati = []
    for m in v01.CITATION.finditer(raspuns):
        nume, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
        try:
            continut, _ = v01.read_approved(folder, nume)
        except (ValueError, OSError):
            continue
        linii = continut.splitlines()
        for i in range(a, min(b, len(linii)) + 1):
            bucati.append(f"[{nume}:L{i}] {linii[i - 1].split(': ', 1)[1] if ': ' in linii[i - 1] else ''}")
    return " ".join(bucati)


def parseaza_verificare(raw: str) -> dict | None:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        d = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(d, dict) or not isinstance(d.get("corect"), bool) or not isinstance(d.get("problema"), str):
        return None
    return d


# ---------------------------------------------------------------- bucla agentului (identica cu v0.1)

def _bucla(msgs: list[dict], read_files: dict, folder: Path, pasi: int, cheama: Callable[[list[dict]], str],
           jurnal: list, faza: str) -> str | None:
    """Reproduce bucla din v0.1 execute(). Intoarce raspunsul acceptat sau None la limita de pasi."""
    for step in range(1, pasi + 1):
        raw = cheama(msgs)
        jurnal.append({"faza": faza, "eveniment": "model_output", "pas": step, "raw": raw})
        try:
            decision = v01.parse_action(raw)
        except (json.JSONDecodeError, ValueError) as exc:
            msgs.append({"role": "user", "content": f"Eroare de format: {exc}. Emite numai JSON valid conform schemei."})
            jurnal.append({"faza": faza, "eveniment": "respins", "pas": step, "motiv": "invalid_json"})
            continue
        action, name, answer = decision["action"], decision["file"], decision["answer"]
        if action == "finish":
            if not v01.valid_evidence(answer, read_files):
                jurnal.append({"faza": faza, "eveniment": "respins", "pas": step, "motiv": "citare_lipsa_sau_invalida"})
                msgs.append({"role": "assistant", "content": raw})
                msgs.append({"role": "user", "content": "Raspuns respins: lipseste o citare valida a unui fisier CITIT, cu numar de linie real. Citeste fisierul necesar si raspunde cu o citare corecta."})
                continue
            jurnal.append({"faza": faza, "eveniment": "final", "pas": step, "raspuns": answer})
            msgs.append({"role": "assistant", "content": raw})
            return answer
        try:
            result, evidence = v01.tool(folder, action, name)
            read_files.update(evidence)
            jurnal.append({"faza": faza, "eveniment": "instrument", "pas": step, "actiune": action, "fisier": name})
            msgs.append({"role": "assistant", "content": raw})
            msgs.append({"role": "user", "content": f"REZULTAT INSTRUMENT {action}: {result}\nAcum alege urmatoarea actiune, bazat numai pe rezultate reale."})
        except (ValueError, OSError, UnicodeError) as exc:
            jurnal.append({"faza": faza, "eveniment": "eroare_instrument", "pas": step, "actiune": action, "fisier": name, "eroare": str(exc)})
            msgs.append({"role": "assistant", "content": raw})
            msgs.append({"role": "user", "content": f"Instrumentul a refuzat cererea: {exc}. Alege un fisier permis."})
    jurnal.append({"faza": faza, "eveniment": "limita_pasi"})
    return None


# ---------------------------------------------------------------- o rulare = H0 + H1

def ruleaza_sarcina(intrebare: str, folder: Path, model_id: str, seed: int,
                    apel: Callable[[list[dict], str, int, dict], dict] = apel_lmstudio) -> dict:
    """Executa o rulare. Poate ridica EroareInfrastructura (rulare INVALIDA)."""
    apeluri: list[dict] = []
    jurnal: list[dict] = []
    contor = {"n": 0}

    def cheama_agent(msgs: list[dict]) -> str:
        s = seed + contor["n"]
        contor["n"] += 1
        t0 = time.perf_counter()
        r = apel(msgs, model_id, s, v01.SCHEMA)
        apeluri.append({"rol": "agent", "seed": s, "timp_s": round(time.perf_counter() - t0, 3),
                        "tokeni_prompt": r["tokeni_prompt"], "tokeni_completare": r["tokeni_completare"]})
        if not r["continut"].strip():
            # v0.1 ridica ValueError aici; il tratam ca raspuns gol (eroare de format a modelului).
            return ""
        return r["continut"]

    t_start = time.perf_counter()
    msgs = [{"role": "system", "content": v01.SYSTEM}, {"role": "user", "content": intrebare}]
    read_files: dict[str, int] = {}

    # ---- H0
    raspuns_h0 = _bucla(msgs, read_files, folder, v01.MAX_STEPS, cheama_agent, jurnal, "H0")
    timp_h0 = time.perf_counter() - t_start

    # ---- H1
    verificare = {"apelata": False, "corect": None, "problema": None, "json_invalid": False}
    reincercare = {"facuta": False, "raspuns_nou_acceptat": False}
    raspuns_h1 = raspuns_h0
    if raspuns_h0 is not None:
        dovezi = text_linii_citate(folder, raspuns_h0)
        prompt = PROMPT_VERIFICATOR.format(intrebare=intrebare, raspuns=raspuns_h0, dovezi=dovezi)
        t0 = time.perf_counter()
        s = seed + DECALAJ_SEED_VERIFICATOR
        r = apel([{"role": "user", "content": prompt}], model_id, s, SCHEMA_VERIFICATOR)
        apeluri.append({"rol": "verificator", "seed": s, "timp_s": round(time.perf_counter() - t0, 3),
                        "tokeni_prompt": r["tokeni_prompt"], "tokeni_completare": r["tokeni_completare"]})
        verificare["apelata"] = True
        jurnal.append({"faza": "H1", "eveniment": "verificare_raw", "raw": r["continut"]})
        d = parseaza_verificare(r["continut"])
        if d is None:
            verificare["json_invalid"] = True
            verificare["corect"] = True            # PROTOCOL 4.3
        else:
            verificare["corect"], verificare["problema"] = d["corect"], d["problema"]
        if verificare["corect"] is False:
            reincercare["facuta"] = True
            msgs.append({"role": "user", "content": MESAJ_REINCERCARE.format(problema=verificare["problema"])})
            nou = _bucla(msgs, read_files, folder, PASI_REINCERCARE, cheama_agent, jurnal, "H1")
            if nou is not None:
                reincercare["raspuns_nou_acceptat"] = True
                raspuns_h1 = nou
    timp_h1 = time.perf_counter() - t_start

    return {
        "h0": {"raspuns": raspuns_h0, "timp_s": round(timp_h0, 3)},
        "h1": {"raspuns": raspuns_h1, "timp_s": round(timp_h1, 3),
               "verificare": verificare, "reincercare": reincercare},
        "apeluri": apeluri,
        "jurnal": jurnal,
    }
