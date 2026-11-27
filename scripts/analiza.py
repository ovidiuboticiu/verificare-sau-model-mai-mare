"""Analiza (PROTOCOL 7). Se ruleaza O SINGURA DATA, dupa verificarea finala a integritatii.

python scripts/analiza.py                 # analiza principala -> rezultate/rezultate.json + rezultate/rezumat.md
python scripts/analiza.py --pilot         # rezumatul pilotului (nu intra in analiza) -> rezultate/pilot/
python scripts/analiza.py --partial       # doar daca autorul opreste experimentul inainte de final (PROTOCOL 10.6): PARTIAL

Evaluarile se recalculeaza cu oracolul inghetat, din raspunsurile brute.
"""
from __future__ import annotations

import argparse
import json
import math
import os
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


INF, NAN = float("inf"), float("nan")


def statistici(ag: dict, ids: list[str]) -> dict:
    tot = {c: [0, 0, 0.0] for c in CELULE}
    for sid in ids:
        for c in CELULE:
            for k in range(3):
                tot[c][k] += ag[sid][c][k]
    # Celula fara observatii: p si T nedefinite (NaN). Celula observata fara reusite: T infinit (PROTOCOL 7.3).
    p = {c: (100.0 * tot[c][1] / tot[c][0]) if tot[c][0] else NAN for c in CELULE}
    t = {c: NAN if not tot[c][0] else (tot[c][2] / tot[c][1] if tot[c][1] else INF) for c in CELULE}
    return {"p": p, "T": t, "n": {c: tot[c][0] for c in CELULE}, "reusite": {c: tot[c][1] for c in CELULE}}


def raport(a: float, b: float) -> float:
    """a/b pe scala extinsa, aceeasi conventie in ambele sensuri: finit/inf = 0, inf/finit = inf,
    inf/inf = nedefinit, orice celula neobservata = nedefinit."""
    if a != a or b != b:
        return NAN
    if a == INF and b == INF:
        return NAN
    if b == INF:
        return 0.0
    if a == INF:
        return INF
    if b == 0:
        return NAN if a == 0 else INF
    return a / b


def masuri(st: dict) -> dict:
    p, t = st["p"], st["T"]
    return {
        "D": p[("4B", "h1")] - p[("9B", "h0")],
        "R": raport(t[("4B", "h1")], t[("9B", "h0")]),
        "efect_verificare_4B": p[("4B", "h1")] - p[("4B", "h0")],
        "efect_verificare_9B": p[("9B", "h1")] - p[("9B", "h0")],
        "efect_model_H0": p[("9B", "h0")] - p[("4B", "h0")],
        "interactiune": (p[("9B", "h1")] - p[("9B", "h0")]) - (p[("4B", "h1")] - p[("4B", "h0")]),
        "combinatie_9B_H1_vs_baza": p[("9B", "h1")] - p[("4B", "h0")],
    }


def percentila(valori: list[float], q: float) -> float:
    """Percentila cu interpolare liniara; valorile infinite sunt permise, NaN nu (vezi bootstrap)."""
    v = sorted(valori)
    k = (len(v) - 1) * q
    i, f = int(k), k - int(k)
    if i + 1 >= len(v) or f == 0:
        return v[i]
    a, b = v[i], v[i + 1]
    if a == INF or b == INF:
        return INF
    return a + (b - a) * f


def bootstrap(ag: dict) -> dict:
    """Pentru fiecare masura: IC 95% percentilic si numarul de extrageri nedefinite. Daca exista macar o
    extragere nedefinita, IC este nedefinit (nu se recalculeaza percentilele pe extragerile ramase)."""
    rng = random.Random(SEED_BOOTSTRAP)
    ids = sorted(ag)
    acum: dict[str, list[float]] = {}
    for _ in range(ITERATII):
        es = [rng.choice(ids) for _ in ids]
        for k, v in masuri(statistici(ag, es)).items():
            acum.setdefault(k, []).append(v)
    out = {}
    for k, v in acum.items():
        nedef = sum(1 for x in v if x != x)
        ic = [NAN, NAN] if nedef else [percentila(v, 0.025), percentila(v, 0.975)]
        out[k] = {"ic": ic, "nedefinite": nedef}
    return out


def sarcini_necesare(D: float, ic: list[float], n_sarcini: int) -> int | None:
    """Estimare orientativa (PROTOCOL 7.2): cate sarcini ar fi necesare ca IC sa aiba semi-latimea
    w* = max(|D|, prag - |D|), presupunand ca latimea scade cu radacina numarului de sarcini."""
    lo, hi = ic
    if D != D or lo != lo or hi != hi:
        return None
    w_obs = (hi - lo) / 2
    w_tinta = max(abs(D), PRAG_PP - abs(D))
    if w_tinta <= 0:
        return None
    return math.ceil(n_sarcini * (w_obs / w_tinta) ** 2)


def verdict_reusita(D: float, b: dict) -> tuple[str, str]:
    lo, hi = b["ic"]
    if b["nedefinite"] or lo != lo or hi != hi:
        return (f"neconcludent (D nedefinit in {b['nedefinite']} din {ITERATII} extrageri bootstrap)",
                "Un IC definit pentru D cere observatii in toate celulele, in fiecare extragere.")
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


def verdict_timp(R: float, b: dict) -> tuple[str, str]:
    lo, hi = b["ic"]
    if b["nedefinite"] or R != R or lo != lo or hi != hi:
        return (f"neconcludent (raport de timp nedefinit in {b['nedefinite']} din {ITERATII} extrageri bootstrap)",
                "Un IC definit pentru R cere reusite in cel putin una dintre cele doua celule, in fiecare extragere.")
    if R < 1 and hi < 1:
        v = "verificarea este mai ieftina pe reusita"
    elif R > 1 and lo > 1:
        v = "modelul mai mare este mai ieftin pe reusita"
    else:
        v = "neconcludent"
    opus = (f"Regula: 'verificarea mai ieftina' cere R < 1 si IC complet sub 1; 'modelul mai ieftin' cere R > 1 si "
            f"IC complet peste 1; aici R = {fmt(R, 2)}, IC = [{fmt(lo, 2)}, {fmt(hi, 2)}].")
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


def fmt(x, d: int = 1) -> str:
    if isinstance(x, str):
        return x
    if x is None or x != x:
        return "nedefinit"
    return "infinit" if x == INF else f"{x:.{d}f}"


def jv(x):
    """Valoare pentru JSON: NaN -> "nedefinit", inf -> "infinit", float -> rotunjit."""
    if isinstance(x, float):
        if x != x:
            return "nedefinit"
        if x == INF:
            return "infinit"
        return round(x, 3)
    return x


def excluse_pe_model(faza: str) -> dict:
    plan = json.loads(verifica.cale_plan(faza).read_text(encoding="utf-8"))
    st = verifica.stare_plan(faza)
    out = {m: {"planificate": 0, "valide": 0, "invalide_definitiv": 0, "lipsa": 0} for m in ("4B", "9B")}
    for b in plan["blocuri"]:
        for r in b["rulari"]:
            o = out[b["model"]]
            o["planificate"] += 1
            v = st[r["id"]]
            o["valide" if v == "valida" else "invalide_definitiv" if v == "invalida_definitiv" else "lipsa"] += 1
    return out


def rezumat_din(rez: dict) -> str:
    c, m, ic = rez["celule"], rez["masuri"], rez["ic95"]
    linii = [f"# Rezultate{' (PARTIAL)' if rez['partial'] else ''}", "",
             "| Celula | n | reusite | p (%) | T (s/reusita) |", "|---|---|---|---|---|"]
    for nume, v in c.items():
        linii.append(f"| {nume} | {v['n']} | {v['reusite']} | {fmt(v['p_procent'])} | {fmt(v['T_s_per_reusita'])} |")
    linii += ["", f"D = p(4B-H1) - p(9B-H0) = {fmt(m['D'])} pp, IC95 [{fmt(ic['D'][0])}, {fmt(ic['D'][1])}]",
              f"Verdict reusita: **{rez['verdict_reusita']}**", f"_{rez['ce_ar_fi_produs_alt_verdict_reusita']}_"]
    if rez.get("sarcini_necesare_orientativ"):
        linii.append(f"Estimare orientativa: circa {rez['sarcini_necesare_orientativ']} de sarcini pentru un verdict "
                     f"definit (PROTOCOL 7.2).")
    linii += ["", f"R = T(4B-H1) / T(9B-H0) = {fmt(m['R'], 2)}, IC95 [{fmt(ic['R'][0], 2)}, {fmt(ic['R'][1], 2)}]",
              f"Verdict timp: **{rez['verdict_timp']}**", f"_{rez['ce_ar_fi_produs_alt_verdict_timp']}_", "",
              f"**{rez['concluzie_practica']}**", "",
              "Rulari excluse (invalide de doua ori) pe model: " +
              ", ".join(f"{k}: {v['invalide_definitiv']} din {v['planificate']}" for k, v in rez["excluse_pe_model"].items()),
              ""]
    return "\n".join(linii)


def scrie_atomic(cale, text: str) -> None:
    tmp = cale.with_suffix(cale.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, cale)


def principal(partial: bool) -> int:
    out_dir = BASE / "rezultate"
    out_json = out_dir / "rezultate.json"
    out_md = out_dir / "rezumat.md"
    if out_json.exists():
        if out_md.exists():
            print("OPRIT: analiza principala a fost deja rulata (rezultate/rezultate.json exista). Se ruleaza o singura data.")
            return 2
        # Analiza a fost publicata, dar rezumatul lipseste (intrerupere): se reface doar rezumatul, fara bootstrap.
        rez = json.loads(out_json.read_text(encoding="utf-8"))
        scrie_atomic(out_md, rezumat_din(rez))
        print("Rezumatul a fost refacut din rezultate.json (analiza nu a fost repetata).")
        return 0
    probleme_cp = verifica.verifica_checkpoint("principal", exact=True)
    if probleme_cp:
        print("OPRIT: jurnalul de rulari nu corespunde ultimei sesiuni inchise:\n  " + "\n  ".join(probleme_cp))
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
    bs = bootstrap(ag)
    vr, opus_r = verdict_reusita(m["D"], bs["D"])
    vt, opus_t = verdict_timp(m["R"], bs["R"])
    total = sum(numar.values())
    rezultat = {
        "partial": bool(incomplet), "stare_plan": numar,
        "invalide_definitiv_procent": round(100.0 * numar["invalida_definitiv"] / total, 2),
        "afectat_de_infrastructura": numar["invalida_definitiv"] / total > 0.05,
        "excluse_pe_model": excluse_pe_model("principal"),
        "celule": {nume_celula(*c): {"n": st["n"][c], "reusite": st["reusite"][c], "p_procent": jv(st["p"][c]),
                                     "T_s_per_reusita": jv(st["T"][c])} for c in CELULE},
        "masuri": {k: jv(v) for k, v in m.items()},
        "ic95": {k: [jv(a) for a in v["ic"]] for k, v in bs.items()},
        "extrageri_nedefinite": {k: v["nedefinite"] for k, v in bs.items()},
        "verdict_reusita": vr, "ce_ar_fi_produs_alt_verdict_reusita": opus_r,
        "verdict_timp": vt, "ce_ar_fi_produs_alt_verdict_timp": opus_t,
        "concluzie_practica": concluzie_practica(vr, vt),
        "sarcini_necesare_orientativ": sarcini_necesare(m["D"], bs["D"]["ic"], len(ag)) if vr.startswith("neconcludent") else None,
        "pe_familii_procent": pe_familii(obs),
        "verificator": stat_verificator(obs),
        "parametri": {"iteratii": ITERATII, "seed_bootstrap": SEED_BOOTSTRAP, "prag_pp": PRAG_PP,
                      "unitate_reesantionare": "sarcina"},
    }
    out_dir.mkdir(exist_ok=True)
    scrie_atomic(out_json, json.dumps(rezultat, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
    text = rezumat_din(rezultat)
    scrie_atomic(out_md, text)
    print(text)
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
