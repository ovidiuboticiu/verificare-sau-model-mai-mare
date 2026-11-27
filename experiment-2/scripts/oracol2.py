"""Scorarile experimentului 2, construite peste oracolul inghetat al experimentului 1 (PROTOCOL 4, 6.3, 6.4).

- format_ok: conditia de format (aceeasi pentru verificarea HF si pentru raportarea formatului);
- evalueaza_principal: oracolul experimentului 1, neschimbat;
- evalueaza_continut: acelasi oracol, cu prefixul ignorat;
- tip_esec: cele doua etichete independente (format, continut).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2  # noqa: E402,F401  (adauga scripts/ al experimentului 1 in sys.path)
import oracol  # noqa: E402  (experimentul 1, inghetat)

PREFIX = "RASPUNS: "


def are_marcaj(raspuns: str) -> bool:
    """Marcajul RASPUNS:/RĂSPUNS: apare in raspuns (oriunde, litere mari sau mici), ca in oracol."""
    return oracol.MARCAJ.search(oracol.fara_diacritice(raspuns)) is not None


def format_ok(raspuns: str | None) -> bool:
    """PROTOCOL 4.1: marcaj + valoare nevida dupa normalizare + cel putin o citare [f.txt:Ln] / [f.txt:Ln-Lm]."""
    if raspuns is None:
        return False
    valoare = oracol.extrage_valoare(raspuns)
    if valoare is None or not oracol.normalizeaza(valoare):
        return False
    return len(oracol.citari(raspuns)) > 0


def evalueaza_principal(sarcina: dict, raspuns: str | None) -> dict:
    return oracol.evalueaza(sarcina, raspuns)


def evalueaza_continut(sarcina: dict, raspuns: str | None) -> dict:
    """PROTOCOL 6.3: fara marcaj, raspunsul se evalueaza ca si cum ar incepe cu „RASPUNS: ”."""
    if raspuns is None:
        return oracol.evalueaza(sarcina, None)
    if not are_marcaj(raspuns):
        raspuns = PREFIX + raspuns
    return oracol.evalueaza(sarcina, raspuns)


def evalueaza(sarcina: dict, raspuns: str | None) -> dict:
    """Tot ce se inregistreaza pentru un raspuns final."""
    p = evalueaza_principal(sarcina, raspuns)
    c = evalueaza_continut(sarcina, raspuns)
    return {"reusita": p["reusita"], "reusita_continut": c["reusita"], "format_ok": format_ok(raspuns),
            "are_marcaj": (raspuns is not None) and are_marcaj(raspuns),
            "valoare": p["valoare"], "valoare_continut": c["valoare"], "valoare_ok_continut": c["valoare_ok"],
            "citare_ok": c["citare_ok"]}


def tip_esec(sarcina: dict, raspuns: str | None) -> tuple[str, str]:
    """PROTOCOL 6.4. Intoarce (format, continut):
    format: 'corect' | 'gresit' | 'fara_raspuns'
    continut: 'limita_pasi' | 'abtinere' | 'corect' | 'valoare' | 'citare'"""
    if raspuns is None:
        return "fara_raspuns", "limita_pasi"
    fmt = "corect" if format_ok(raspuns) else "gresit"
    c = evalueaza_continut(sarcina, raspuns)
    # Abtinere = primul cuvant al valorii este exact „necunoscut” (nu „necunoscuta” etc.; audit, I3).
    m = re.match(r"[a-z]+", oracol.normalizeaza(c["valoare"] or ""))
    necunoscut = bool(m) and m.group(0) == "necunoscut"
    if necunoscut and oracol.normalizeaza(sarcina["raspuns"]) != "necunoscut":
        return fmt, "abtinere"
    if c["reusita"]:
        return fmt, "corect"
    if not c["valoare_ok"]:
        return fmt, "valoare"
    return fmt, "citare"
