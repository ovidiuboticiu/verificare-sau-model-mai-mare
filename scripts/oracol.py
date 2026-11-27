"""Oracolul: verifica automat, fara AI, un raspuns final fata de sarcina (PROTOCOL 5.1)."""
from __future__ import annotations

import re
import unicodedata

CITARE = re.compile(r"\[([A-Za-z0-9_ .-]+\.(?:txt|md)):L(\d+)(?:-L(\d+))?\]")
MARCAJ = re.compile(r"raspuns\s*:", re.IGNORECASE)
# Primul numar din valoare (PROTOCOL 5.1). Ordinea alternativelor conteaza:
#  1) numar cu grupare de mii prin punct sau spatiu, optional cu zecimale dupa virgula: 2.940 / 2 940 / 2.940,00
#  2) numar simplu, optional cu zecimale dupa virgula sau punct: 13 / 7,35 / 13.0
NUMAR = re.compile(r"-?\d{1,3}(?:[. ]\d{3})+(?:,\d+)?(?![\d.,]\d)|-?\d+(?:[.,]\d+)?")
SPATII = re.compile(r"[\u00a0\u2007\u2009\u202f]")          # spatii netaiate / inguste -> spatiu
MINUS = re.compile(r"(?<![\d\w])[\u2212\u2013\u2012](?=\d)")  # minus tipografic in fata unei cifre
PUNCT_FINAL = " .,;:!?\u2014\u2013"                              # punctuatie eliminata de la capete


def fara_diacritice(s: str) -> str:
    s = s.replace("ș", "s").replace("ş", "s").replace("ț", "t").replace("ţ", "t")
    s = s.replace("Ș", "S").replace("Ş", "S").replace("Ț", "T").replace("Ţ", "T")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def normalizeaza(s: str) -> str:
    s = fara_diacritice(SPATII.sub(" ", s)).casefold()
    s = s.replace("«", "").replace("»", "").replace('"', "").replace("„", "").replace("”", "").replace("'", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s.strip(PUNCT_FINAL).strip()


def extrage_valoare(raspuns: str) -> str | None:
    text = fara_diacritice(raspuns)
    m = MARCAJ.search(text)
    if not m:
        return None
    rest = text[m.end():]
    rest = rest.split("[", 1)[0].split("\n", 1)[0]
    return rest


def _primul_numar_si_rest(valoare: str) -> tuple[float | None, str]:
    v = MINUS.sub("-", SPATII.sub(" ", valoare))
    m = NUMAR.search(v)
    if not m:
        return None, ""
    t = m.group(0)
    if re.fullmatch(r"-?\d{1,3}(?:[. ]\d{3})+(?:,\d+)?", t):
        t = t.replace(".", "").replace(" ", "")      # grupare de mii; zecimalele raman dupa virgula
    return float(t.replace(",", ".")), v[m.end():]


def primul_numar(valoare: str) -> float | None:
    return _primul_numar_si_rest(valoare)[0]


def unitate_dupa_numar(valoare: str) -> str:
    """Primul cuvant scris dupa primul numar (fara cuvantul de legatura „de”), normalizat."""
    _, rest = _primul_numar_si_rest(valoare)
    cuvinte = [c for c in re.findall(r"[^\s\d,;.()\[\]/=×x*+-]+", normalizeaza(rest)) if c != "de"]
    return cuvinte[0] if cuvinte else ""


def unitate_interzisa(sarcina: dict, valoare: str) -> bool:
    """Unitatea scrisa imediat dupa numar este explicit incompatibila cu cea ceruta (lista fixata pe sarcina)."""
    u = unitate_dupa_numar(valoare)
    return bool(u) and any(u.startswith(x) for x in (sarcina.get("unitati_interzise") or []))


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
        return n is not None and abs(n - float(sarcina["raspuns"])) < 1e-9 and not unitate_interzisa(sarcina, valoare)
    norm = normalizeaza(valoare)
    if tip == "da_nu":
        m = re.match(r"[a-z]+", norm)
        return bool(m) and m.group(0) == normalizeaza(sarcina["raspuns"])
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
