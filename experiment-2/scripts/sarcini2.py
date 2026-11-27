"""Genereaza experiment-2/data/sarcini.json din sarcinile experimentului 1, cu sufixul nou (PROTOCOL 6.1-6.2).

Ruleaza (din radacina repo-ului): python experiment-2/scripts/sarcini2.py
Determinist: regenerarea produce acelasi fisier. Singura schimbare fata de experimentul 1 este sufixul.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun2 as C  # noqa: E402

OUT_JSON = C.EXP2 / "data" / "sarcini.json"

# Sufixul experimentului 1 (cel corectat dupa pilot, din scripts/construieste_sarcini.py), cuvant cu cuvant.
SUFIX_EXP1 = (
    "\nDacă informația nu apare în fișiere, scrie RASPUNS: NECUNOSCUT și citează fișierul pe care l-ai verificat,"
    " de exemplu [fisier.txt:L1]."
    "\nRăspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]"
)

# Sufixul nou (PROTOCOL 6.2): fiecare exemplu are forma completa ceruta, iar cerinta de format vine prima.
# Corectura unica dupa pilot (PROTOCOL 9.3): in exemplul de abtinere, „[fisier.txt:Ln]” a devenit „[fisier.txt:L1]”
# (in pilot, 4B a copiat literal substituentul „Ln”, respins de poarta de citare).
SUFIX_EXP2 = (
    "\nRăspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]"
    "\nDacă informația nu apare în fișiere, răspunde: RASPUNS: NECUNOSCUT [fisier.txt:L1],"
    " citând fișierul pe care l-ai verificat."
)


def construieste() -> list[dict]:
    text1 = C.SARCINI1_JSON.read_bytes()
    sarcini1 = json.loads(text1.decode("utf-8"))["sarcini"]
    rezultat = []
    for s in sarcini1:
        if not s["intrebare"].endswith(SUFIX_EXP1):
            raise SystemExit(f"OPRIT: intrebarea {s['id']} nu se termina cu sufixul experimentului 1")
        nou = dict(s)
        nou["intrebare"] = s["intrebare"][: -len(SUFIX_EXP1)] + SUFIX_EXP2
        for f in s["fisiere"]:
            if not (C.folder_sarcina(s["id"]) / f).is_file():
                raise SystemExit(f"OPRIT: lipseste fisierul {s['id']}/{f} din data/sarcini (experimentul 1)")
        rezultat.append(nou)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "versiune": "2",
        "sursa": "data/sarcini.json (experimentul 1); se schimba doar sufixul intrebarii",
        "sha256_sursa": hashlib.sha256(text1).hexdigest(),
        "sufix": SUFIX_EXP2,
        "sarcini": rezultat,
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return rezultat


def main() -> None:
    r = construieste()
    print(f"Scris {OUT_JSON.relative_to(C.ROOT).as_posix()} ({len(r)} sarcini, sufixul nou).")


if __name__ == "__main__":
    main()
