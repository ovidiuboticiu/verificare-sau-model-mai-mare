"""Analiza (PROTOCOL 7). Se ruleaza O SINGURA DATA, dupa verificarea finala a integritatii.

python scripts/analiza.py                 # analiza principala -> rezultate/rezultate.json + rezultate/rezumat.md
python scripts/analiza.py --pilot         # rezumatul pilotului (nu intra in analiza) -> rezultate/pilot/
python scripts/analiza.py --partial       # doar daca autorul opreste experimentul inainte de final (PROTOCOL 10.6): PARTIAL

Evaluarile se recalculeaza cu oracolul inghetat, din raspunsurile brute.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oracol  # noqa: E402
import verifica  # noqa: E402

BASE = verifica.BASE
SEED_BOOTSTRAP = 20261127
ITERATII = 10_000
PRAG_PP = 10.0
CELULE = [("4B", "h0"), ("4B", "h1"), ("9B", "h0"), ("9B", "h1")]


def nume_celula(m: str, h: str) -> str:
    return f"{m}-{h.upper()}"


def incarca(faza: str) -> tuple[dict, list[dict]]:
    sarcini = {s["id"]: s for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}
    inreg = verifica.citeste_rulari(verifica.cale_rulari(faza))
    valide = {}
    for r in inreg:
        if r["stare"] == "VALIDA":
            valide[r["id_rulare"]] = r          # cel mult una valida per rulare
    obs = []
    for r in valide.values():
        s = sarcini[r["sarcina"]]
        o = {"id": r["id_rulare"], "sarcina": r["sarcina"], "familie": s["familie"], "model": r["model"],
             "repetitie": r["repetitie"]}
        for h in ("h0", "h1"):
            o[f"reusita_{h}"] = oracol.evalueaza(s, r["rezultat"][h]["raspuns"])["reusita"]
            o[f"timp_{h}"] = r["rezultat"][h]["timp_s"]
        o["verificare"] = r["rezultat"]["h1"]["verificare"]
        o["reincercare"] = r["rezultat"]["h1"]["reincercare"]
        obs.append(o)
    return sarcini, obs


def agrega_pe_sarcina(obs: list[dict]) -> dict:
    """{sarcina: {(model,h): [n, reusite, timp_total]}}"""
    ag: dict = {}
    for o in obs:
        d = ag.setdefault(o["sarcina"], {c: [0, 0, 0.0] for c in CELULE})
        for h in ("h0", "h1"):
            c = d[(o["model"], h)]
            c[0] += 1
            c[1] += int(o[f"reusita_{h}"])
            c[2] += o[f"timp_{h}"]
    return ag


def statistici(ag: dict, ids: list[str]) -> dict:
    tot = {c: [0, 0, 0.0] for c in CELULE}
    for sid in ids:
        for c in CELULE:
            for k in range(3):
                tot[c][k] += ag[sid][c][k]
    p = {c: (100.0 * tot[c][1] / tot[c][0]) if tot[c][0] else float("nan") for c in CELULE}
    t = {c: (tot[c][2] / tot[c][1]) if tot[c][1] else float("inf") for c in CELULE}
    return {"p": p, "T": t, "n": {c: tot[c][0] for c in CELULE}, "reusite": {c: tot[c][1] for c in CELULE}}


def masuri(st: dict) -> dict:
    p, t = st["p"], st["T"]
    D = p[("4B", "h1")] - p[("9B", "h0")]
    a, b = t[("4B", "h1")], t[("9B", "h0")]
    if b == float("inf"):          # 9B-H0 fara nicio reusita: raport nedefinit
        R = float("nan")
    elif b == 0:
        R = float("nan")
    else:
        R = a / b                  # a = inf (4B-H1 fara reusite) -> R = inf
    return {
        "D": D, "R": R,
        "efect_verificare_4B": p[("4B", "h1")] - p[("4B", "h0")],
        "efect_verificare_9B": p[("9B", "h1")] - p[("9B", "h0")],
        "efect_model_H0": p[("9B", "h0")] - p[("4B", "h0")],
        "interactiune": (p[("9B", "h1")] - p[("9B", "h0")]) - (p[("4B", "h1")] - p[("4B", "h0")]),
        "combinatie_9B_H1_vs_baza": p[("9B", "h1")] - p[("4B", "h0")],
    }


def percentila(valori: list[float], q: float) -> float:
    v = sorted(x for x in valori if x == x)     # fara NaN (esantioane cu raport nedefinit)
    if not v:
        return float("nan")
    k = (len(v) - 1) * q
    i, f = int(k), k - int(k)
    if i + 1 >= len(v):
        return v[i]
    a, b = v[i], v[i + 1]
    if a == float("inf") or b == float("inf"):
        return float("inf") if f > 0 or a == float("inf") else a
    return a + (b - a) * f


def bootstrap(ag: dict) -> dict:
    rng = random.Random(SEED_BOOTSTRAP)
    ids = sorted(ag)
    acum: dict[str, list[float]] = {}
    for _ in range(ITERATII):
        es = [rng.choice(ids) for _ in ids]
        for k, v in masuri(statistici(ag, es)).items():
            acum.setdefault(k, []).append(v)
    return {k: [percentila(v, 0.025), percentila(v, 0.975)] for k, v in acum.items()}


def verdict_reusita(ic: list[float]) -> tuple[str, str]:
    lo, hi = ic
    if lo > -PRAG_PP and hi < PRAG_PP:
        semn = " (IC exclude 0: diferenta reala, dar sub pragul practic)" if lo > 0 or hi < 0 else ""
        v = "practic echivalente" + semn
    elif lo > 0:
        v = "verificarea castiga"
    elif hi < 0:
        v = "modelul mai mare castiga"
    else:
        v = "neconcludent"
    opus = (f"Regula: 'verificarea castiga' cere limita inferioara > 0 (aici {lo:+.1f}); 'modelul mai mare "
            f"castiga' cere limita superioara < 0 (aici {hi:+.1f}); 'practic echivalente' cere IC complet in "
            f"(-{PRAG_PP:.0f}, +{PRAG_PP:.0f}) (aici [{lo:+.1f}, {hi:+.1f}]).")
    return v, opus


def verdict_timp(ic: list[float]) -> tuple[str, str]:
    lo, hi = ic
    if lo != lo or hi != hi:
        v = "neconcludent (raport de timp nedefinit)"
    elif hi < 1:
        v = "verificarea este mai ieftina pe reusita"
    elif lo > 1:
        v = "modelul mai mare este mai ieftin pe reusita"
    else:
        v = "neconcludent"
    opus = (f"Regula: 'verificarea mai ieftina' cere IC complet sub 1, 'modelul mai ieftin' IC complet peste 1; "
            f"aici IC = [{lo:.2f}, {hi:.2f}].")
    return v, opus


def concluzie_practica(vr: str, vt: str) -> str:
    if vr.startswith("verificarea"):
        return "Recomandare: verificarea (timpul se raporteaza ca pret)."
    if vr.startswith("modelul"):
        return "Recomandare: modelul mai mare (timpul se raporteaza ca pret)."
    if vr.startswith("practic echivalente"):
        if vt.startswith("verificarea"):
            return "Recomandare: verificarea (precizie echivalenta, cost mai mic)."
        if vt.startswith("modelul"):
            return "Recomandare: modelul mai mare (precizie echivalenta, cost mai mic)."
        return "Nicio preferinta: oricare dintre variante."
    return "Fara recomandare: se raporteaza estimarile."


def stat_verificator(obs: list[dict]) -> dict:
    out = {}
    for m in ("4B", "9B"):
        o = [x for x in obs if x["model"] == m]
        apel = [x for x in o if x["verificare"]["apelata"]]
        resp = [x for x in apel if x["verificare"]["corect"] is False]
        out[m] = {
            "rulari": len(o), "verificari": len(apel),
            "json_invalid": sum(x["verificare"]["json_invalid"] for x in apel),
            "respingeri": len(resp),
            "respingeri_cu_raspuns_nou": sum(x["reincercare"]["raspuns_nou_acceptat"] for x in resp),
            "reparate (esec->reusita)": sum((not x["reusita_h0"]) and x["reusita_h1"] for x in o),
            "stricate (reusita->esec)": sum(x["reusita_h0"] and (not x["reusita_h1"]) for x in o),
        }
    return out


def pe_familii(obs: list[dict]) -> dict:
    out = {}
    for fam in ("F", "C", "Q"):
        o = [x for x in obs if x["familie"] == fam]
        out[fam] = {}
        for m, h in CELULE:
            sel = [x for x in o if x["model"] == m]
            out[fam][nume_celula(m, h)] = round(100.0 * sum(x[f"reusita_{h}"] for x in sel) / len(sel), 1) if sel else None
    return out


def fmt(x: float, d: int = 1) -> str:
    if x != x:
        return "nedefinit"
    return "inf" if x == float("inf") else f"{x:.{d}f}"


def curat(x):
    """Pentru JSON: NaN si inf devin null."""
    if isinstance(x, float) and (x != x or x in (float("inf"), float("-inf"))):
        return None
    return round(x, 3) if isinstance(x, float) else x


def principal(partial: bool) -> int:
    out_dir = BASE / "rezultate"
    out_json = out_dir / "rezultate.json"
    if out_json.exists():
        print("OPRIT: analiza principala a fost deja rulata (rezultate/rezultate.json exista). Se ruleaza o singura data.")
        return 2
    ok, probleme, numar = verifica.integritate("principal")
    if not ok:
        print("OPRIT: integritatea datelor nu este OK:\n  " + "\n  ".join(probleme))
        return 2
    incomplet = numar["neinceputa"] + numar["de_reluat"]
    if incomplet and not partial:
        print(f"OPRIT: planul nu este complet ({numar}). Foloseste --partial doar daca opresti experimentul inainte de final (PROTOCOL 10.6).")
        return 2
    sarcini, obs = incarca("principal")
    ag = agrega_pe_sarcina(obs)
    st = statistici(ag, sorted(ag))
    m = masuri(st)
    ic = bootstrap(ag)
    vr, opus_r = verdict_reusita(ic["D"])
    vt, opus_t = verdict_timp(ic["R"])
    total = sum(numar.values())
    rezultat = {
        "partial": bool(incomplet), "stare_plan": numar,
        "invalide_definitiv_procent": round(100.0 * numar["invalida_definitiv"] / total, 2),
        "afectat_de_infrastructura": numar["invalida_definitiv"] / total > 0.05,
        "celule": {nume_celula(*c): {"n": st["n"][c], "reusite": st["reusite"][c], "p_procent": curat(st["p"][c]),
                                     "T_s_per_reusita": None if st["T"][c] == float("inf") else round(st["T"][c], 1)}
                   for c in CELULE},
        "masuri": {k: curat(v) for k, v in m.items()},
        "ic95": {k: [curat(a) for a in v] for k, v in ic.items()},
        "verdict_reusita": vr, "ce_ar_fi_produs_alt_verdict_reusita": opus_r,
        "verdict_timp": vt, "ce_ar_fi_produs_alt_verdict_timp": opus_t,
        "concluzie_practica": concluzie_practica(vr, vt),
        "pe_familii_procent": pe_familii(obs),
        "verificator": stat_verificator(obs),
        "parametri": {"iteratii": ITERATII, "seed_bootstrap": SEED_BOOTSTRAP, "prag_pp": PRAG_PP,
                      "unitate_reesantionare": "sarcina"},
    }
    out_dir.mkdir(exist_ok=True)
    out_json.write_text(json.dumps(rezultat, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    linii = [f"# Rezultate{' (PARTIAL)' if incomplet else ''}", "",
             "| Celula | n | reusite | p (%) | T (s/reusita) |", "|---|---|---|---|---|"]
    for c in CELULE:
        linii.append(f"| {nume_celula(*c)} | {st['n'][c]} | {st['reusite'][c]} | {fmt(st['p'][c])} | {fmt(st['T'][c])} |")
    linii += ["", f"D = p(4B-H1) - p(9B-H0) = {fmt(m['D'])} pp, IC95 [{fmt(ic['D'][0])}, {fmt(ic['D'][1])}]",
              f"Verdict reusita: **{vr}**", f"_{opus_r}_", "",
              f"R = T(4B-H1) / T(9B-H0) = {fmt(m['R'], 2)}, IC95 [{fmt(ic['R'][0], 2)}, {fmt(ic['R'][1], 2)}]",
              f"Verdict timp: **{vt}**", f"_{opus_t}_", "", f"**{concluzie_practica(vr, vt)}**", ""]
    (out_dir / "rezumat.md").write_text("\n".join(linii), encoding="utf-8", newline="\n")
    print("\n".join(linii))
    return 0


def pilot() -> int:
    sarcini, obs = incarca("pilot")
    inreg = verifica.citeste_rulari(verifica.cale_rulari("pilot"))
    out_dir = BASE / "rezultate" / "pilot"
    out_dir.mkdir(parents=True, exist_ok=True)
    linii = ["# Pilot (nu intra in analiza)", "",
             "Fiecare verdict al oracolului se verifica de mana in coloana „Raspuns”.", "",
             "| Rulare | H0 | H1 | Timp H1 (s) | Raspuns H0 | Raspuns H1 |", "|---|---|---|---|---|---|"]
    for r in inreg:
        if r["stare"] != "VALIDA":
            linii.append(f"| {r['id_rulare']} | INVALIDA | | | {r['motiv']} | |")
            continue
        s = sarcini[r["sarcina"]]
        e0 = oracol.evalueaza(s, r["rezultat"]["h0"]["raspuns"])["reusita"]
        e1 = oracol.evalueaza(s, r["rezultat"]["h1"]["raspuns"])["reusita"]
        a0 = (r["rezultat"]["h0"]["raspuns"] or "—").replace("|", "/").replace("\n", " ")
        a1 = (r["rezultat"]["h1"]["raspuns"] or "—").replace("|", "/").replace("\n", " ")
        linii.append(f"| {r['id_rulare']} | {'OK' if e0 else 'esec'} | {'OK' if e1 else 'esec'} | "
                     f"{r['rezultat']['h1']['timp_s']:.0f} | {a0} | {a1} |")
    ag = agrega_pe_sarcina(obs)
    if ag:
        st = statistici(ag, sorted(ag))
        linii += ["", "| Celula | reusite / n | timp total (s) |", "|---|---|---|"]
        for c in CELULE:
            timp = sum(ag[s][c][2] for s in ag)
            linii.append(f"| {nume_celula(*c)} | {st['reusite'][c]} / {st['n'][c]} | {timp:.0f} |")
        timp_rulari = sum(o["timp_h1"] for o in obs)
        n = len(obs)
        if n:
            proiectie_h = timp_rulari / n * 150 / 3600
            linii += ["", f"Timp mediu pe rulare: {timp_rulari / n:.0f} s. Durata estimata a rularii principale "
                          f"(150 de rulari): {proiectie_h:.1f} ore de calcul (informativ)."]
        r4 = st["reusite"][("4B", "h0")]
        linii.append(f"Prag de dificultate (PROTOCOL 8): 4B-H0 = {r4}/{st['n'][('4B', 'h0')]} "
                     f"(ajustare daca >= 23 sau <= 4).")
    (out_dir / "pilot.md").write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(linii))
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args()
    return pilot() if a.pilot else principal(a.partial)


if __name__ == "__main__":
    sys.exit(main())
