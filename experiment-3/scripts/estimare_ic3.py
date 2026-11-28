"""Estimarea orientativa a latimii IC si a verdictelor accesibile (PROTOCOL 8.5), din datele 4B-H0 ale
experimentelor 1 (sufixul S1) si 2 (sufixul S2). Nu este un calcul formal de putere.

python experiment-3/scripts/estimare_ic3.py           # determinist (seed fix); dureaza sub un minut

Doua tipuri de estimari:
1. „observat”: bootstrap pe sarcini direct pe datele celor doua experimente, perechi pe sarcina (ca si cum ar fi
   fost rulate in acelasi experiment; nu au fost: s-au schimbat si seed-urile, si ziua);
2. simulari: pentru fiecare sarcina, rata ei (k + 0,5) / (n + 1), atenuata spre mijloc ca sa nu presupunem ca o
   sarcina omite mereu sau niciodata; se genereaza 25 x 3 rulari pe sufix, se calculeaza IC bootstrap
   (1.000 de extrageri pe set simulat; analiza principala foloseste 10.000) si verdictul. 300 de seturi pe scenariu.
   Scenariile A-C presupun ca S1 si S2 sunt independente in interiorul sarcinii; scenariul D este cazul-limita opus
   (perechi perfect concordante). Frecventele sunt conditionate de scenariu, nu calibrari generale.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun3 as C  # noqa: E402
import oracol2  # noqa: E402
import analiza3 as A  # noqa: E402

SEED = 20261128
SIMULARI = 300
ITERATII_SIM = 1000
ITERATII_OBS = 10_000


def date_4b_h0(cale: Path, sarcini: dict) -> dict[str, list[tuple[int, int]]]:
    out: dict[str, list[tuple[int, int]]] = {}
    for l in cale.read_text(encoding="utf-8").splitlines():
        r = json.loads(l)
        if r["stare"] != "VALIDA" or r["model"] != "4B":
            continue
        a = r["rezultat"]["h0"]["raspuns"]
        out.setdefault(r["sarcina"], []).append(
            (int(A.omis(a)), int(oracol2.evalueaza_continut(sarcini[r["sarcina"]], a)["reusita"])))
    return out


def ci(rng: random.Random, a: list[list[int]], b: list[list[int]], iteratii: int) -> tuple[float, float, float]:
    """Diferenta de proportii (pp) si IC percentilic, reesantionand sarcinile (aceleasi indici pentru ambele)."""
    n = len(a)
    sa, sb, na, nb = [sum(x) for x in a], [sum(x) for x in b], [len(x) for x in a], [len(x) for x in b]
    d = 100.0 * (sum(sa) / sum(na) - sum(sb) / sum(nb))
    v = []
    for _ in range(iteratii):
        idx = [rng.randrange(n) for _ in range(n)]
        v.append(100.0 * (sum(sa[i] for i in idx) / sum(na[i] for i in idx) - sum(sb[i] for i in idx) / sum(nb[i] for i in idx)))
    return d, A.percentila(v, 0.025), A.percentila(v, 0.975)


def verdict(lo: float, hi: float) -> str:
    if -A.PRAG_PP < lo and hi < A.PRAG_PP:
        return "fara efect"
    if lo > 0:
        return "S1 creste"
    if hi < 0:
        return "S1 scade"
    return "neconcludent"


def simuleaza(rng: random.Random, r1: list[float], r2: list[float], concordant: bool = False
              ) -> tuple[list[float], dict[str, int]]:
    """Fara `concordant`: S1 si S2 sunt simulate INDEPENDENT in interiorul sarcinii (presupunere declarata; datele
    istorice nu permit estimarea dependentei dintre raspunsurile pereche). Cu `concordant` (doar pentru r1 == r2):
    perechile sunt perfect concordante (acelasi rezultat la S1 si S2), cazul-limita opus."""
    rez, vd = [], {}
    for _ in range(SIMULARI):
        a = [[int(rng.random() < p) for _ in range(3)] for p in r1]
        b = [list(x) for x in a] if concordant else [[int(rng.random() < p) for _ in range(3)] for p in r2]
        d, lo, hi = ci(rng, a, b, ITERATII_SIM)
        rez.append((d, lo, hi))
        v = verdict(lo, hi)
        vd[v] = vd.get(v, 0) + 1
    return [mediana([x[i] for x in rez]) for i in range(3)], vd


def mediana(v: list[float]) -> float:
    """Mediana conventionala: media celor doua valori centrale la un numar par de valori (audit, M1)."""
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def main() -> None:
    S = C.sarcini()["S2"]
    d1 = date_4b_h0(C.ROOT / "data" / "rulari.jsonl", S)
    d2 = date_4b_h0(C.EXP2 / "data" / "rulari.jsonl", S)
    ids = sorted(S)
    rng = random.Random(SEED)
    print("Date: 4B-H0, experimentul 1 (S1) si experimentul 2 (S2), 25 de sarcini x 3 repetitii.\n")
    for j, nume in ((0, "omisiunea prefixului"), (1, "reusita pe continut")):
        a = [[x[j] for x in d1[i]] for i in ids]
        b = [[x[j] for x in d2[i]] for i in ids]
        print(f"[{nume}] S1: {sum(map(sum, a))}/75, S2: {sum(map(sum, b))}/75")
        d, lo, hi = ci(rng, a, b, ITERATII_OBS)
        print(f"  observat, pereche pe sarcina: {d:+.1f} pp, IC95 [{lo:+.1f}; {hi:+.1f}] -> {verdict(lo, hi)}")
        r1 = [(sum(x) + 0.5) / (len(x) + 1) for x in a]
        r2 = [(sum(x) + 0.5) / (len(x) + 1) for x in b]
        scenarii = [("A. efect ca intre experimente (S1 = exp. 1, S2 = exp. 2), perechi independente", r1, r2, False),
                    ("B. fara efect, ratele exp. 2 la ambele sufixe, perechi independente", r2, r2, False),
                    ("C. fara efect, ratele exp. 1 la ambele sufixe, perechi independente", r1, r1, False),
                    ("D. fara efect, ratele exp. 2 la ambele sufixe, perechi perfect concordante", r2, r2, True)]
        for titlu, x, y, conc in scenarii:
            med, vd = simuleaza(rng, x, y, conc)
            semi = (med[2] - med[1]) / 2
            print(f"  simulat, {titlu}: D median {med[0]:+.1f}, IC median [{med[1]:+.1f}; {med[2]:+.1f}] "
                  f"(semi-latime ~{semi:.0f} pp); verdicte din {SIMULARI}: "
                  + ", ".join(f"{k} {v}" for k, v in sorted(vd.items())))
        print()


if __name__ == "__main__":
    main()
