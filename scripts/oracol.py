"""Oracolul: verifica automat, fara AI, un raspuns final fata de sarcina (PROTOCOL 5.1)."""
from __future__ import annotations

import re
import unicodedata

CITARE = re.compile(r"\[([A-Za-z0-9_ .-]+\.(?:txt|md)):L(\d+)(?:-L(\d+))?\]")
MARCAJ = re.compile(r"raspuns\s*:", re.IGNORECASE)
# Numar cu separator de mii (2.940 / 2 940) sau numar zecimal cu virgula ori punct.
MII = re.compile(r"(?<![\d.,])(-?\d{1,3}(?:[. ]\d{3})+)(?![\d]|[.,]\d)")
NUMAR = re.compile(r"-?\d+(?:[.,]\d+)?")


def fara_diacritice(s: str) -> str:
    s = s.replace("ș", "s").replace("ş", "s").replace("ț", "t").replace("ţ", "t")
    s = s.replace("Ș", "S").replace("Ş", "S").replace("Ț", "T").replace("Ţ", "T")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def normalizeaza(s: str) -> str:
    s = fara_diacritice(s).casefold()
    s = s.replace("«", "").replace("»", "").replace('"', "").replace("„", "").replace("”", "").replace("'", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s.rstrip(" .;:!").strip()


def extrage_valoare(raspuns: str) -> str | None:
    text = fara_diacritice(raspuns)
    m = MARCAJ.search(text)
    if not m:
        return None
    rest = text[m.end():]
    rest = rest.split("[", 1)[0].split("\n", 1)[0]
    return rest


def primul_numar(valoare: str) -> float | None:
    v = MII.sub(lambda m: m.group(1).replace(".", "").replace(" ", ""), valoare)
    m = NUMAR.search(v)
    if not m:
        return None
    return float(m.group(0).replace(",", "."))


def citari(raspuns: str) -> list[tuple[str, int, int]]:
    out = []
    for m in CITARE.finditer(raspuns):
        nume, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
        out.append((nume.strip(), a, b))
    return out


def valoare_corecta(sarcina: dict, valoare: str | None) -> bool:
    if valoare is None:
        return False
    tip = sarcina["tip"]
    if tip == "numar":
        n = primul_numar(valoare)
        return n is not None and abs(n - float(sarcina["raspuns"])) < 1e-9
    norm = normalizeaza(valoare)
    if tip == "da_nu":
        primul = re.split(r"[\s,.;:!]+", norm, maxsplit=1)[0] if norm else ""
        return primul == normalizeaza(sarcina["raspuns"])
    if tip == "text":
        return norm in [normalizeaza(v) for v in sarcina["variante"]]
    raise ValueError(f"tip necunoscut: {tip}")


def citare_corecta(sarcina: dict, raspuns: str) -> bool:
    cs = citari(raspuns)
    if sarcina["linii_cheie"] is None:
        return len(cs) > 0
    for nume, a, b in cs:
        for fisier, linie in sarcina["linii_cheie"]:
            if nume == fisier and a <= linie <= b:
                return True
    return False


def evalueaza(sarcina: dict, raspuns: str | None) -> dict:
    """Intoarce {'reusita': bool, 'valoare_ok': bool, 'citare_ok': bool, 'valoare': str|None}."""
    if raspuns is None:
        return {"reusita": False, "valoare_ok": False, "citare_ok": False, "valoare": None}
    valoare = extrage_valoare(raspuns)
    v_ok = valoare_corecta(sarcina, valoare)
    c_ok = citare_corecta(sarcina, raspuns)
    return {"reusita": v_ok and c_ok, "valoare_ok": v_ok, "citare_ok": c_ok, "valoare": valoare}
