"""Analiza de sensibilitate (EXPLORATORIE, decisa dupa vederea datelor; nu face parte din protocolul inghetat).

Rescoreaza rularile principale cu acelasi oracol, dar fara cerinta prefixului „RASPUNS:”:
daca un raspuns nu incepe cu prefixul, i se adauga si este evaluat din nou. Toate celelalte reguli raman neschimbate.
Bootstrap pe sarcini, 10.000 de iteratii, seed 20261127, ca in analiza principala.

Rulare (din folderul repo-ului):  python rezultate/sensibilitate/analiza_sensibilitate.py
Scrie rezultatul in rezultate/sensibilitate/sensibilitate.md
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "scripts"))
import oracol  # noqa: E402

PREFIX = re.compile(r"\s*R[AĂ]SPUNS\s*:", re.IGNORECASE)
CELULE = [("4B", "h0"), ("4B", "h1"), ("9B", "h0"), ("9B", "h1")]
ITERATII, SEED = 10_000, 20261127


def are_prefix(raspuns: str | None) -> bool:
    return bool(raspuns) and bool(PREFIX.match(raspuns))


def reusita(sarcina: dict, raspuns: str | None, fara_prefix: bool) -> bool:
    if raspuns is None:
        return False
    if fara_prefix and not are_prefix(raspuns):
        raspuns = "RASPUNS: " + raspuns
    return oracol.evalueaza(sarcina, raspuns)["reusita"]


def main() -> None:
    sarcini = {s["id"]: s for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}
    rulari = [json.loads(l) for l in (BASE / "data" / "rulari.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    pilot = [json.loads(l) for l in (BASE / "data" / "pilot_rulari.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    pe = {(r["model"], r["sarcina"], r["repetitie"]): r for r in rulari}
    ids = sorted(sarcini)

    def celula(model, h, lista, fara):
        ok = sum(reusita(sarcini[t], pe[(model, t, k)]["rezultat"][h]["raspuns"], fara) for t in lista for k in (1, 2, 3))
        timp = sum(pe[(model, t, k)]["rezultat"][h]["timp_s"] for t in lista for k in (1, 2, 3))
        return ok, 100 * ok / (3 * len(lista)), (timp / ok if ok else float("inf"))

    out = ["# Analiza de sensibilitate: fără cerința prefixului „RASPUNS:” (exploratorie)", "",
           "Analiză decisă după vederea datelor; nu înlocuiește verdictul din protocol. Vezi secțiunea 5 a raportului.", ""]
    out += ["| Scorare | 4B-H0 | 4B-H1 | 9B-H0 | 9B-H1 |", "|---|---|---|---|---|"]
    for fara, nume in ((False, "Oracolul din protocol"), (True, "Fără cerința prefixului")):
        out.append(f"| {nume} | " + " | ".join(str(celula(m, h, ids, fara)[0]) for m, h in CELULE) + " |")

    for fara, nume in ((False, "protocol"), (True, "fără prefix")):
        rng = random.Random(SEED)
        d_ext, r_ext = [], []
        for _ in range(ITERATII):
            lista = [rng.choice(ids) for _ in ids]
            a, b = celula("4B", "h1", lista, fara), celula("9B", "h0", lista, fara)
            d_ext.append(a[1] - b[1])
            r_ext.append(a[2] / b[2] if b[2] != float("inf") else float("nan"))
        d_ext.sort()
        r_val = sorted(x for x in r_ext if x == x)
        a, b = celula("4B", "h1", ids, fara), celula("9B", "h0", ids, fara)
        lo, hi = int(0.025 * ITERATII) - 1, int(0.975 * ITERATII) - 1
        out += ["", f"**Scorare: {nume}.** D = {a[1] - b[1]:+.1f} pp, IC 95% [{d_ext[lo]:.1f}; {d_ext[hi]:.1f}]; "
                f"R = {a[2] / b[2]:.2f}, IC 95% [{r_val[lo]:.2f}; {r_val[hi]:.2f}] "
                f"(extrageri R nedefinite: {ITERATII - len(r_val)})."]

    fara_pref = {m: sum(1 for r in rulari if r["model"] == m and r["rezultat"]["h0"]["raspuns"]
                        and not are_prefix(r["rezultat"]["h0"]["raspuns"])) for m in ("4B", "9B")}
    pilot_4b = sum(1 for r in pilot if r["model"] == "4B" and r["rezultat"]["h0"]["raspuns"]
                   and not are_prefix(r["rezultat"]["h0"]["raspuns"]))
    np4 = [r for r in rulari if r["model"] == "4B" and r["rezultat"]["h0"]["raspuns"]
           and not are_prefix(r["rezultat"]["h0"]["raspuns"])]
    acc = sum(1 for r in np4 if r["rezultat"]["h1"]["verificare"].get("corect"))
    out += ["", "## Omisiunea prefixului (răspunsuri H0)", "",
            f"- Rularea principală: 4B {fara_pref['4B']} din 75, 9B {fara_pref['9B']} din 75.",
            f"- Pilotul (sufixul inițial): 4B {pilot_4b} din 25.",
            f"- Răspunsuri H0 fără prefix ale lui 4B acceptate de verificator: {acc} din {len(np4)}.", ""]
    (Path(__file__).parent / "sensibilitate.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
