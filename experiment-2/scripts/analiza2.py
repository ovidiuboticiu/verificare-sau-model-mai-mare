"""Analiza experimentului 2 (PROTOCOL 8). Analiza principala se ruleaza O SINGURA DATA.

python experiment-2/scripts/analiza2.py               # -> experiment-2/rezultate/rezultate.json, rezumat.md, raspunsuri.md
python experiment-2/scripts/analiza2.py --pilot       # -> experiment-2/rezultate/pilot/pilot.md (nu intra in analiza)
python experiment-2/scripts/analiza2.py --minipilot   # -> experiment-2/rezultate/minipilot/minipilot.md + pragul (PROTOCOL 9.4)
python experiment-2/scripts/analiza2.py --partial     # doar daca autorul opreste experimentul inainte de final: PARTIAL

Toate evaluarile se recalculeaza din raspunsurile brute, cu oracolul inghetat.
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
import comun2 as C  # noqa: E402
import oracol2  # noqa: E402
import verifica2  # noqa: E402

BASE = C.EXP2
SEED_BOOTSTRAP = 20261127
ITERATII = 10_000
PRAG_PP = 10.0
HS = ("h0", "hf", "hv")
CELULE = [(m, h) for m in ("4B", "9B") for h in HS]
TIPURI_CONTINUT = ("corect", "valoare", "citare", "abtinere", "limita_pasi")
TIPURI_FORMAT = ("corect", "gresit", "fara_raspuns")
PRAG_MINIPILOT = 5          # din 25 (PROTOCOL 9.4)
INF, NAN = float("inf"), float("nan")


def nume_celula(m: str, h: str) -> str:
    return f"{m}-{h.upper()}"


# ---------------------------------------------------------------- incarcare

def incarca(faza: str) -> tuple[dict, list[dict], list[dict]]:
    S = verifica2.sarcini()
    inreg = verifica2.citeste_rulari(verifica2.cale_rulari(faza))
    valide = {r["id_rulare"]: r for r in inreg if r["stare"] == "VALIDA"}
    obs = []
    for r in valide.values():
        s = S[r["sarcina"]]
        rez = r["rezultat"]
        o = {"id": r["id_rulare"], "sarcina": r["sarcina"], "familie": s["familie"], "model": r["model"],
             "repetitie": r["repetitie"], "ordine": r["ordine"], "timp_total": rez["timp_total_s"]}
        for h in HS:
            a = rez[h]["raspuns"]
            o[f"raspuns_{h}"] = a
            o[f"reusita_{h}"] = oracol2.evalueaza_principal(s, a)["reusita"]
            o[f"continut_{h}"] = oracol2.evalueaza_continut(s, a)["reusita"]
            o[f"tip_{h}"] = oracol2.tip_esec(s, a)
            o[f"timp_{h}"] = rez[h]["timp_s"]
        o["f"] = {k: rez["hf"][k] for k in ("declansata", "raspuns_nou_acceptat", "durata_ramura_s")}
        o["v"] = {"verificare": rez["hv"]["verificare"], "reincercare": rez["hv"]["reincercare"],
                  "durata_ramura_s": rez["hv"]["durata_ramura_s"]}
        obs.append(o)
    return S, obs, inreg


def sarcini_plan(faza: str) -> list[str]:
    """Toate sarcinile din planul fazei (audit, B2): lista de reesantionare nu depinde de rularile valide."""
    plan = json.loads(verifica2.cale_plan(faza).read_text(encoding="utf-8"))
    return sorted({r["sarcina"] for b in plan["blocuri"] for r in b["rulari"]})


def agrega_pe_sarcina(obs: list[dict], ids: list[str] | None = None) -> dict:
    """{sarcina: {(model,h): [n, reusite, reusite_continut, timp_total]}}. Cu `ids`, fiecare sarcina din lista
    apare chiar fara nicio rulare valida (cu zero observatii), ca sa ramana in bootstrap si in raport."""
    ag: dict = {sid: {c: [0, 0, 0, 0.0] for c in CELULE} for sid in (ids or [])}
    for o in obs:
        d = ag.setdefault(o["sarcina"], {c: [0, 0, 0, 0.0] for c in CELULE})
        for h in HS:
            c = d[(o["model"], h)]
            c[0] += 1
            c[1] += int(o[f"reusita_{h}"])
            c[2] += int(o[f"continut_{h}"])
            c[3] += o[f"timp_{h}"]
    return ag


# ---------------------------------------------------------------- statistici si masuri

def statistici(ag: dict, ids: list[str]) -> dict:
    tot = {c: [0, 0, 0, 0.0] for c in CELULE}
    for sid in ids:
        for c in CELULE:
            for k in range(4):
                tot[c][k] += ag[sid][c][k]
    p = {c: (100.0 * tot[c][1] / tot[c][0]) if tot[c][0] else NAN for c in CELULE}
    pc = {c: (100.0 * tot[c][2] / tot[c][0]) if tot[c][0] else NAN for c in CELULE}
    t = {c: NAN if not tot[c][0] else (tot[c][3] / tot[c][1] if tot[c][1] else INF) for c in CELULE}
    return {"p": p, "pc": pc, "T": t, "n": {c: tot[c][0] for c in CELULE},
            "reusite": {c: tot[c][1] for c in CELULE}, "reusite_continut": {c: tot[c][2] for c in CELULE}}


def raport(a: float, b: float) -> float:
    """a/b pe scala extinsa (ca in experimentul 1): finit/inf = 0, inf/finit = inf, inf/inf si NaN = nedefinit."""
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
    p, pc, t = st["p"], st["pc"], st["T"]
    return {
        # principale (8.2, 8.3)
        "D": p[("4B", "hf")] - p[("9B", "h0")],
        "R": raport(t[("4B", "hf")], t[("9B", "h0")]),
        # secundare confirmatorii (8.5)
        "Dc": pc[("4B", "hf")] - pc[("9B", "h0")],
        "E": p[("4B", "hf")] - p[("4B", "hv")],
        # descriptive (8.6)
        "D_HV": p[("4B", "hv")] - p[("9B", "h0")],
        "efect_F_4B": p[("4B", "hf")] - p[("4B", "h0")],
        "efect_F_9B": p[("9B", "hf")] - p[("9B", "h0")],
        "efect_V_4B": p[("4B", "hv")] - p[("4B", "h0")],
        "efect_V_9B": p[("9B", "hv")] - p[("9B", "h0")],
        "efect_model_H0": p[("9B", "h0")] - p[("4B", "h0")],
        "efect_model_H0_continut": pc[("9B", "h0")] - pc[("4B", "h0")],
    }


def percentila(valori: list[float], q: float) -> float:
    v = sorted(valori)
    k = (len(v) - 1) * q
    i, f = int(k), k - int(k)
    if i + 1 >= len(v) or f == 0:
        return v[i]
    a, b = v[i], v[i + 1]
    if a == INF or b == INF:
        return INF
    return a + (b - a) * f


def bootstrap(ag: dict, iteratii: int = ITERATII) -> dict:
    """Toate masurile pe aceleasi extrageri. O singura extragere nedefinita face IC nedefinit (ca in exp. 1)."""
    rng = random.Random(SEED_BOOTSTRAP)
    ids = sorted(ag)
    acum: dict[str, list[float]] = {}
    for _ in range(iteratii):
        es = [rng.choice(ids) for _ in ids]
        for k, v in masuri(statistici(ag, es)).items():
            acum.setdefault(k, []).append(v)
    out = {}
    for k, v in acum.items():
        nedef = sum(1 for x in v if x != x)
        out[k] = {"ic": [NAN, NAN] if nedef else [percentila(v, 0.025), percentila(v, 0.975)], "nedefinite": nedef}
    return out


def sarcini_necesare(D: float, ic: list[float], n_sarcini: int) -> int | None:
    lo, hi = ic
    if D != D or lo != lo or hi != hi:
        return None
    w_obs = (hi - lo) / 2
    w_tinta = max(abs(D), PRAG_PP - abs(D))
    if w_tinta <= 0:
        return None
    return math.ceil(n_sarcini * (w_obs / w_tinta) ** 2)


# ---------------------------------------------------------------- reguli de decizie

ETICHETE = {
    "D": ("verificarea formatului castiga", "modelul mai mare castiga",
          "practic echivalente: verificarea formatului inchide diferenta"),
    "Dc": ("4B cu verificarea formatului castiga pe continut", "modelul mai mare castiga pe continut",
           "practic echivalente pe continut"),
    "E": ("verificarea formatului castiga", "verificarea prin LLM castiga", "practic echivalente"),
}


def verdict_diferenta(masura: str, valoare: float, b: dict) -> tuple[str, str]:
    """PROTOCOL 8.2 / 8.5: aceeasi regula simetrica, prag 10 pp, echivalenta testata prima.
    Al doilea element: ce ar fi produs fiecare dintre celelalte verdicte, cu prioritatea echivalentei (audit, I4)."""
    poz, neg, ech = ETICHETE[masura]
    lo, hi = b["ic"]
    if b["nedefinite"] or lo != lo or hi != hi or valoare != valoare:
        return (f"neconcludent ({masura} nedefinit in {b['nedefinite']} din {ITERATII} extrageri bootstrap)",
                f"Un IC definit pentru {masura} cere ca, in fiecare extragere bootstrap, ambele celule comparate sa aiba "
                f"observatii; aici {b['nedefinite']} extrageri au avut o celula fara observatii.")
    P = PRAG_PP
    if lo > -P and hi < P:
        semn = " (IC exclude 0: diferenta reala, dar sub pragul practic)" if lo > 0 or hi < 0 else ""
        v, cheie = ech + semn, "ech"
    elif lo > 0:
        v, cheie = poz, "poz"
    elif hi < 0:
        v, cheie = neg, "neg"
    else:
        v, cheie = "neconcludent", "nec"
    conditii = {
        "ech": f"'{ech}' ar fi cerut IC complet in (-{P:.0f}, +{P:.0f}), adica limita inferioara > -{P:.0f} si "
               f"limita superioara < +{P:.0f}",
        "poz": f"'{poz}' ar fi cerut limita inferioara > 0 si, pentru ca echivalenta are prioritate, "
               f"limita superioara >= +{P:.0f}",
        "neg": f"'{neg}' ar fi cerut limita superioara < 0 si, pentru ca echivalenta are prioritate, "
               f"limita inferioara <= -{P:.0f}",
        "nec": f"'neconcludent' ar fi cerut un IC care contine 0 si iese din (-{P:.0f}, +{P:.0f})",
    }
    opus = (f"Regula, in ordine: (1) echivalenta, (2) limita inferioara > 0, (3) limita superioara < 0, (4) altfel "
            f"neconcludent. IC observat [{lo:+.1f}, {hi:+.1f}] -> '{v}'. "
            + "; ".join(t for k, t in conditii.items() if k != cheie) + ".")
    return v, opus


def verdict_timp(R: float, b: dict) -> tuple[str, str]:
    lo, hi = b["ic"]
    if b["nedefinite"] or R != R or lo != lo or hi != hi:
        return (f"neconcludent (raport de timp nedefinit in {b['nedefinite']} din {ITERATII} extrageri bootstrap)",
                "Un IC definit pentru R cere, in fiecare extragere bootstrap, observatii in ambele celule si cel putin "
                "o reusita in cel putin una dintre ele (infinit/infinit si celula neobservata sunt nedefinite); "
                f"aici {b['nedefinite']} extrageri au fost nedefinite.")
    if R < 1 and hi < 1:
        v, cheie = "verificarea formatului este mai ieftina pe reusita", "v"
    elif R > 1 and lo > 1:
        v, cheie = "modelul mai mare este mai ieftin pe reusita", "m"
    else:
        v, cheie = "neconcludent", "n"
    conditii = {"v": "'verificarea formatului mai ieftina' ar fi cerut R < 1 si IC complet sub 1",
                "m": "'modelul mai mare mai ieftin' ar fi cerut R > 1 si IC complet peste 1",
                "n": "'neconcludent' ar fi cerut un IC care contine 1"}
    opus = (f"R = {fmt(R, 2)}, IC = [{fmt(lo, 2)}, {fmt(hi, 2)}] -> '{v}'. "
            + "; ".join(t for k, t in conditii.items() if k != cheie) + ".")
    return v, opus


def concluzie_practica(vr: str, vt: str) -> str:
    if vr.startswith("verificarea formatului castiga"):
        return "Recomandare: verificarea formatului prin cod (timpul se raporteaza ca pret)."
    if vr.startswith("modelul mai mare"):
        return "Recomandare: modelul mai mare (timpul se raporteaza ca pret)."
    if vr.startswith("practic echivalente"):
        if vt.startswith("verificarea"):
            return "Recomandare: verificarea formatului prin cod (precizie echivalenta, cost mai mic)."
        if vt.startswith("modelul"):
            return "Recomandare: modelul mai mare (precizie echivalenta, cost mai mic)."
        return "Nicio preferinta: oricare dintre variante."
    return "Fara recomandare: se raporteaza estimarile."


# ---------------------------------------------------------------- descriptive

def tipuri_esec(obs: list[dict]) -> dict:
    out = {}
    for m, h in CELULE:
        sel = [o for o in obs if o["model"] == m]
        out[nume_celula(m, h)] = {
            "format": {t: sum(1 for o in sel if o[f"tip_{h}"][0] == t) for t in TIPURI_FORMAT},
            "continut": {t: sum(1 for o in sel if o[f"tip_{h}"][1] == t) for t in TIPURI_CONTINUT},
            # audit, I3: raspunsuri acceptate FARA marcajul RASPUNS: (subcategorie a formatului gresit)
            "fara_marcaj": sum(1 for o in sel if o[f"raspuns_{h}"] is not None
                               and not oracol2.are_marcaj(o[f"raspuns_{h}"])),
            "n": len(sel)}
    return out


def stat_format(obs: list[dict]) -> dict:
    out = {}
    for m in ("4B", "9B"):
        o = [x for x in obs if x["model"] == m]
        dec = [x for x in o if x["f"]["declansata"]]
        out[m] = {
            "rulari": len(o), "cu_raspuns_h0": sum(1 for x in o if x["raspuns_h0"] is not None),
            "declansari": len(dec),
            "reincercari_cu_raspuns_nou": sum(x["f"]["raspuns_nou_acceptat"] for x in dec),
            "raspuns_nou_cu_format_corect": sum(1 for x in dec if x["f"]["raspuns_nou_acceptat"] and x["tip_hf"][0] == "corect"),
            "reparate (esec->reusita)": sum((not x["reusita_h0"]) and x["reusita_hf"] for x in o),
            "stricate (reusita->esec)": sum(x["reusita_h0"] and (not x["reusita_hf"]) for x in o),
            "continut_schimbat_din_corect_in_gresit": sum(x["continut_h0"] and not x["continut_hf"] for x in o),
            "durata_medie_ramura_declansata_s": round(sum(x["f"]["durata_ramura_s"] for x in dec) / len(dec), 1) if dec else None,
        }
    return out


def stat_verificator(obs: list[dict]) -> dict:
    out = {}
    for m in ("4B", "9B"):
        o = [x for x in obs if x["model"] == m]
        apel = [x for x in o if x["v"]["verificare"]["apelata"]]
        resp = [x for x in apel if x["v"]["verificare"]["corect"] is False]
        out[m] = {
            "rulari": len(o), "verificari": len(apel),
            "json_invalid": sum(x["v"]["verificare"]["json_invalid"] for x in apel),
            "respingeri": len(resp),
            "respingeri_cu_raspuns_nou": sum(x["v"]["reincercare"]["raspuns_nou_acceptat"] for x in resp),
            "acceptari_ale_raspunsurilor_cu_format_gresit": sum(1 for x in apel if x["tip_h0"][0] == "gresit"
                                                               and x["v"]["verificare"]["corect"] is not False),
            "reparate (esec->reusita)": sum((not x["reusita_h0"]) and x["reusita_hv"] for x in o),
            "stricate (reusita->esec)": sum(x["reusita_h0"] and (not x["reusita_hv"]) for x in o),
        }
    return out


def pe_familii(obs: list[dict], cheie: str = "reusita") -> dict:
    out = {}
    for fam in ("F", "C", "Q"):
        o = [x for x in obs if x["familie"] == fam]
        out[fam] = {}
        for m, h in CELULE:
            sel = [x for x in o if x["model"] == m]
            out[fam][nume_celula(m, h)] = round(100.0 * sum(x[f"{cheie}_{h}"] for x in sel) / len(sel), 1) if sel else None
    return out


def pe_sarcini(ag: dict) -> dict:
    out = {}
    for sid in sorted(ag):
        d = ag[sid]
        out[sid] = {nume_celula(*c): f"{d[c][1]}/{d[c][0]}" for c in CELULE}
        reus = [d[c][1] for c in CELULE]
        n = [d[c][0] for c in CELULE]
        # Lipsa observatiilor (n = 0) nu este acelasi lucru cu 0% reusite (audit, B2).
        out[sid]["fara_observatii"] = [nume_celula(*c) for c in CELULE if d[c][0] == 0]
        observata = all(k > 0 for k in n)
        out[sid]["neinformativa"] = observata and ((sum(reus) == 0) or all(r == k for r, k in zip(reus, n)))
    return out


def fmt(x, d: int = 1) -> str:
    if isinstance(x, str):
        return x
    if x is None or x != x:
        return "nedefinit"
    return "infinit" if x == INF else f"{x:.{d}f}"


def jv(x):
    if isinstance(x, float):
        if x != x:
            return "nedefinit"
        if x == INF:
            return "infinit"
        return round(x, 3)
    return x


def excluse_pe_model(faza: str) -> dict:
    plan = json.loads(verifica2.cale_plan(faza).read_text(encoding="utf-8"))
    st = verifica2.stare_plan(faza)
    out = {m: {"planificate": 0, "valide": 0, "invalide_definitiv": 0, "lipsa": 0} for m in ("4B", "9B")}
    for b in plan["blocuri"]:
        for r in b["rulari"]:
            o = out[b["model"]]
            o["planificate"] += 1
            v = st[r["id"]]
            o["valide" if v == "valida" else "invalide_definitiv" if v == "invalida_definitiv" else "lipsa"] += 1
    return out


# ---------------------------------------------------------------- texte

def curat(a: str | None) -> str:
    return (a or "—").replace("|", "/").replace("\n", " ")


def tabel_tipuri(tip: dict) -> list[str]:
    linii = ["| Celula | n | format corect | format gresit | din care fara marcaj | fara raspuns | corect | valoare | "
             "citare | abtinere | limita pasi |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for nume, v in tip.items():
        f, c = v["format"], v["continut"]
        linii.append(f"| {nume} | {v['n']} | {f['corect']} | {f['gresit']} | {v['fara_marcaj']} | {f['fara_raspuns']} | "
                     f"{c['corect']} | "
                     f"{c['valoare']} | {c['citare']} | {c['abtinere']} | {c['limita_pasi']} |")
    return linii


def tabel_raspunsuri(obs: list[dict], inreg: list[dict]) -> list[str]:
    linii = ["| Rulare | Ordine | H0 | HF | HV | Raspuns H0 | Raspuns HF | Raspuns HV |", "|---|---|---|---|---|---|---|---|"]
    pe_id = {o["id"]: o for o in obs}
    for r in inreg:
        if r["stare"] != "VALIDA":
            linii.append(f"| {r['id_rulare']} | | INVALIDA | | | {curat(r['motiv'])} | | |")
            continue
        o = pe_id[r["id_rulare"]]
        e = lambda h: ("OK" if o[f"reusita_{h}"] else "esec") + f" ({o[f'tip_{h}'][0]}/{o[f'tip_{h}'][1]})"  # noqa: E731
        linii.append(f"| {o['id']} | {o['ordine']} | {e('h0')} | {e('hf')} | {e('hv')} | {curat(o['raspuns_h0'])} | "
                     f"{curat(o['raspuns_hf'])} | {curat(o['raspuns_hv'])} |")
    return linii


def rezumat_din(rez: dict) -> str:
    c, m, ic = rez["celule"], rez["masuri"], rez["ic95"]
    linii = [f"# Rezultate — experimentul 2{' (PARTIAL)' if rez['partial'] else ''}", "",
             "| Celula | n | reusite | p (%) | reusite pe continut | pc (%) | T (s/reusita) |", "|---|---|---|---|---|---|---|"]
    for nume, v in c.items():
        linii.append(f"| {nume} | {v['n']} | {v['reusite']} | {fmt(v['p_procent'])} | {v['reusite_continut']} | "
                     f"{fmt(v['pc_procent'])} | {fmt(v['T_s_per_reusita'])} |")
    linii += ["", "## Comparatia principala", "",
              f"D = p(4B-HF) - p(9B-H0) = {fmt(m['D'])} pp, IC95 [{fmt(ic['D'][0])}, {fmt(ic['D'][1])}]",
              f"Verdict reusita: **{rez['verdicte']['D']['verdict']}**", f"_{rez['verdicte']['D']['opus']}_"]
    if rez["verdicte"]["D"].get("sarcini_necesare_orientativ"):
        linii.append(f"Estimare orientativa: circa {rez['verdicte']['D']['sarcini_necesare_orientativ']} de sarcini "
                     f"pentru un verdict definit (PROTOCOL 8.2).")
    linii += ["", f"R = T(4B-HF) / T(9B-H0) = {fmt(m['R'], 2)}, IC95 [{fmt(ic['R'][0], 2)}, {fmt(ic['R'][1], 2)}]",
              f"Verdict timp: **{rez['verdicte']['R']['verdict']}**", f"_{rez['verdicte']['R']['opus']}_", "",
              f"**{rez['concluzie_practica']}**"]
    if rez["afectat_de_infrastructura"]:       # audit, I5
        linii.append(f"**Atentie: rezultat afectat de infrastructura** ({fmt(rez['invalide_definitiv_procent'], 2)}% "
                     f"rulari invalide definitiv, peste pragul de 5%; PROTOCOL 7.4).")
    linii += ["", "## Comparatii secundare confirmatorii", ""]
    for k, titlu in (("Dc", "Dc = pc(4B-HF) - pc(9B-H0) (pe continut)"), ("E", "E = p(4B-HF) - p(4B-HV)")):
        linii += [f"{titlu} = {fmt(m[k])} pp, IC95 [{fmt(ic[k][0])}, {fmt(ic[k][1])}]",
                  f"Verdict: **{rez['verdicte'][k]['verdict']}**", f"_{rez['verdicte'][k]['opus']}_", ""]
    linii += ["## Descriptive (fara verdict)", ""]
    for k in ("D_HV", "efect_F_4B", "efect_F_9B", "efect_V_4B", "efect_V_9B", "efect_model_H0", "efect_model_H0_continut"):
        linii.append(f"- {k} = {fmt(m[k])} pp, IC95 [{fmt(ic[k][0])}, {fmt(ic[k][1])}]")
    linii += ["", "Tipuri de esec (format / continut):", ""] + tabel_tipuri(rez["tipuri_esec"])
    neinf = [s for s, v in rez["pe_sarcini"].items() if v["neinformativa"]]
    fara_obs = [f"{s} ({', '.join(v['fara_observatii'])})" for s, v in rez["pe_sarcini"].items() if v["fara_observatii"]]
    linii += ["", f"Sarcini neinformative (raman in analiza): {', '.join(neinf) if neinf else 'niciuna'}",
              f"Sarcini cu celule fara nicio observatie valida (raman in bootstrap): "
              f"{'; '.join(fara_obs) if fara_obs else 'niciuna'}", "",
              "Rulari excluse (invalide de doua ori) pe model: " +
              ", ".join(f"{k}: {v['invalide_definitiv']} din {v['planificate']}" for k, v in rez["excluse_pe_model"].items()),
              ""]
    return "\n".join(linii)


def scrie_atomic(cale: Path, text: str) -> None:
    tmp = cale.with_suffix(cale.suffix + f".{os.getpid()}.tmp")     # fisier temporar propriu procesului (audit, I2)
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, cale)


# ---------------------------------------------------------------- analiza principala

def text_raspunsuri(obs: list[dict], inreg: list[dict]) -> str:
    return "\n".join(["# Raspunsurile rularii principale (pentru citirea manuala)", "",
                      "Coloane: verdictul oracolului si (format/continut), apoi raspunsurile finale.", ""]
                     + tabel_raspunsuri(obs, inreg)) + "\n"


def verificari_inainte_de_analiza() -> list[str]:
    """Versiunea inghetata (exp. 1 si 2), acelasi manifest la toate sesiunile, jurnalul identic cu ultimul punct
    de control si integritatea datelor (PROTOCOL 8.8, 10; audit, I1)."""
    probleme = verifica2.verifica_exp1()
    probleme += verifica2.verifica_sums()
    probleme += verifica2.verifica_manifest_sesiuni("principal")
    probleme += verifica2.verifica_checkpoint("principal", exact=True)
    if not probleme:
        ok, p_int, _ = verifica2.integritate("principal")
        probleme += [] if ok else p_int
    return probleme


def principal(partial: bool, iteratii: int = ITERATII) -> int:
    out_dir = BASE / "rezultate"
    out_json, out_md, out_rasp = out_dir / "rezultate.json", out_dir / "rezumat.md", out_dir / "raspunsuri.md"
    blocare = out_dir / ".analiza.lock"
    probleme = verificari_inainte_de_analiza()
    if probleme:
        print("OPRIT: verificarile dinaintea analizei nu au trecut:\n  " + "\n  ".join(probleme))
        return 2
    if out_json.exists():
        # Analiza a fost deja publicata: se refac doar documentele lipsa, fara bootstrap (audit, I2).
        lipsa = [p for p in (out_md, out_rasp) if not p.exists()]
        if not lipsa:
            print("OPRIT: analiza principala a fost deja rulata (experiment-2/rezultate/rezultate.json exista). "
                  "Se ruleaza o singura data.")
            return 2
        rez = json.loads(out_json.read_text(encoding="utf-8"))
        if out_md in lipsa:
            scrie_atomic(out_md, rezumat_din(rez))
        if out_rasp in lipsa:
            _, obs_r, inreg_r = incarca("principal")
            scrie_atomic(out_rasp, text_raspunsuri(obs_r, inreg_r))
        print("Refacut din rezultate.json si din jurnalul validat (analiza nu a fost repetata): "
              + ", ".join(p.name for p in lipsa))
        if blocare.exists():
            blocare.unlink()
        return 0
    numar = {k: v for k, v in verifica2.integritate("principal")[2].items()}
    incomplet = numar["neinceputa"] + numar["de_reluat"]
    if incomplet and not partial:
        print(f"OPRIT: planul nu este complet ({numar}). Foloseste --partial doar daca opresti experimentul inainte de final.")
        return 2
    # Rezervare exclusiva, inainte de bootstrap (audit, I2): un al doilea proces nu poate porni analiza.
    out_dir.mkdir(exist_ok=True)
    try:
        fd = os.open(blocare, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print("OPRIT: o analiza a fost deja pornita (experiment-2/rezultate/.analiza.lock exista) si nu a publicat "
              "rezultate.json. Daca nu ruleaza alt proces, analiza a fost intrerupta: sterge manual fisierul .lock, "
              "consemneaza intreruperea in raport si porneste din nou.")
        return 2
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(f"pid {os.getpid()}\n")
    _, obs, inreg = incarca("principal")
    ag = agrega_pe_sarcina(obs, sarcini_plan("principal"))      # toate sarcinile planului (audit, B2)
    st = statistici(ag, sorted(ag))
    m = masuri(st)
    bs = bootstrap(ag, iteratii)
    verdicte = {}
    for k in ("D", "Dc", "E"):
        v, opus = verdict_diferenta(k, m[k], bs[k])
        verdicte[k] = {"verdict": v, "opus": opus,
                       "sarcini_necesare_orientativ": sarcini_necesare(m[k], bs[k]["ic"], len(ag))
                       if v.startswith("neconcludent") else None}
    vt, opus_t = verdict_timp(m["R"], bs["R"])
    verdicte["R"] = {"verdict": vt, "opus": opus_t}
    total = sum(numar.values())
    rezultat = {
        "partial": bool(incomplet), "stare_plan": numar,
        "invalide_definitiv_procent": round(100.0 * numar["invalida_definitiv"] / total, 2),
        "afectat_de_infrastructura": numar["invalida_definitiv"] / total > 0.05,
        "excluse_pe_model": excluse_pe_model("principal"),
        "celule": {nume_celula(*c): {"n": st["n"][c], "reusite": st["reusite"][c], "p_procent": jv(st["p"][c]),
                                     "reusite_continut": st["reusite_continut"][c], "pc_procent": jv(st["pc"][c]),
                                     "T_s_per_reusita": jv(st["T"][c])} for c in CELULE},
        "masuri": {k: jv(v) for k, v in m.items()},
        "ic95": {k: [jv(a) for a in v["ic"]] for k, v in bs.items()},
        "extrageri_nedefinite": {k: v["nedefinite"] for k, v in bs.items()},
        "statut": {"D": "principala", "R": "principala (timp)", "Dc": "secundara confirmatorie",
                   "E": "secundara confirmatorie", "restul": "descriptiv"},
        "verdicte": verdicte,
        "concluzie_practica": concluzie_practica(verdicte["D"]["verdict"], vt),
        "tipuri_esec": tipuri_esec(obs),
        "verificare_format": stat_format(obs),
        "verificator_llm": stat_verificator(obs),
        "pe_familii_procent": pe_familii(obs, "reusita"),
        "pe_familii_continut_procent": pe_familii(obs, "continut"),
        "pe_sarcini": pe_sarcini(ag),
        "parametri": {"iteratii": iteratii, "seed_bootstrap": SEED_BOOTSTRAP, "prag_pp": PRAG_PP,
                      "unitate_reesantionare": "sarcina"},
    }
    scrie_atomic(out_json, json.dumps(rezultat, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
    scrie_atomic(out_rasp, text_raspunsuri(obs, inreg))
    text = rezumat_din(rezultat)
    scrie_atomic(out_md, text)
    blocare.unlink()
    print(text)
    return 0


# ---------------------------------------------------------------- pilot si mini-pilot

def contori_h0(obs: list[dict]) -> dict:
    """Pentru pragul mini-pilotului (PROTOCOL 9.4): pe model, in H0."""
    out = {}
    for m in ("4B", "9B"):
        sel = [o for o in obs if o["model"] == m]
        d = {"format_gresit": sum(1 for o in sel if o["tip_h0"][0] == "gresit"),
             "fara_marcaj": sum(1 for o in sel if o["raspuns_h0"] is not None and not oracol2.are_marcaj(o["raspuns_h0"]))}
        for t in ("valoare", "citare", "abtinere", "limita_pasi"):
            d[t] = sum(1 for o in sel if o["tip_h0"][1] == t)
        d["n"] = len(sel)
        out[m] = d
    return out


def raport_faza(faza: str) -> tuple[list[str], list[dict]]:
    _, obs, inreg = incarca(faza)
    linii = [f"# {'Pilot' if faza == 'pilot' else 'Mini-pilot'} (nu intra in analiza)", "",
             "## Tipuri de esec pe model si celula (PROTOCOL 6.4, 9.2)", ""]
    linii += tabel_tipuri(tipuri_esec(obs))
    linii += ["", "## Verificarea formatului (HF)", "", "```", json.dumps(stat_format(obs), ensure_ascii=False, indent=1), "```",
              "", "## Verificarea prin LLM (HV)", "", "```", json.dumps(stat_verificator(obs), ensure_ascii=False, indent=1),
              "```", ""]
    ag = agrega_pe_sarcina(obs)
    if obs:
        st = statistici(ag, sorted(ag))
        linii += ["| Celula | reusite / n | pe continut / n | timp total (s) |", "|---|---|---|---|"]
        for c in CELULE:
            timp = sum(ag[s][c][3] for s in ag)
            linii.append(f"| {nume_celula(*c)} | {st['reusite'][c]} / {st['n'][c]} | "
                         f"{st['reusite_continut'][c]} / {st['n'][c]} | {timp:.0f} |")
        n = len(obs)
        timp_rulari = sum(o["timp_total"] for o in obs)
        linii += ["", f"Timp mediu pe rulare (H0 + ambele ramuri): {timp_rulari / n:.0f} s. Durata estimata a rularii "
                      f"principale (150 de rulari): {timp_rulari / n * 150 / 3600:.1f} ore de calcul (informativ).", ""]
    linii += ["## Raspunsurile (verificare manuala a oracolului)", ""] + tabel_raspunsuri(obs, inreg)
    return linii, obs


def pilot() -> int:
    linii, _ = raport_faza("pilot")
    out_dir = BASE / "rezultate" / "pilot"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pilot.md").write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(linii))
    return 0


CONTORI_PRAG = ("format_gresit", "valoare", "citare", "abtinere", "limita_pasi")


def compara_minipilot(c_pilot: dict, c_mini: dict) -> tuple[bool, list[str]]:
    """PROTOCOL 9.4: schimbare mare = |diferenta| >= 5 (din 25) la oricare contor H0, la oricare model.
    Omisiunea marcajului se afiseaza informativ (este inclusa in „format_gresit”)."""
    mare, linii = False, ["| Model | Contor (H0) | Pilot | Mini-pilot | Diferenta | Peste prag |", "|---|---|---|---|---|---|"]
    for m in ("4B", "9B"):
        for k in CONTORI_PRAG:
            a, b = c_pilot[m][k], c_mini[m][k]
            peste = abs(b - a) >= PRAG_MINIPILOT
            mare |= peste
            linii.append(f"| {m} | {k} | {a} | {b} | {b - a:+d} | {'DA' if peste else 'nu'} |")
        a, b = c_pilot[m]["fara_marcaj"], c_mini[m]["fara_marcaj"]
        linii.append(f"| {m} | din care fara marcaj (informativ) | {a} | {b} | {b - a:+d} | — |")
    return mare, linii


def acoperire(faza: str) -> list[str]:
    """Audit, B1: o faza se poate compara doar daca sesiunile sunt inchise, datele sunt integre si fiecare model are
    cate o rulare valida pentru fiecare sarcina din plan."""
    probleme = [f"{faza}: {p}" for p in verifica2.verifica_checkpoint(faza, exact=True)]
    ok, p_int, _ = verifica2.integritate(faza)
    probleme += [] if ok else [f"{faza}: {p}" for p in p_int]
    if probleme:
        return probleme
    plan = json.loads(verifica2.cale_plan(faza).read_text(encoding="utf-8"))
    valide = {(r["model"], r["sarcina"]) for r in verifica2.citeste_rulari(verifica2.cale_rulari(faza))
              if r["stare"] == "VALIDA"}
    for b in plan["blocuri"]:
        lipsa = sorted(r["sarcina"] for r in b["rulari"] if (b["model"], r["sarcina"]) not in valide)
        if lipsa:
            probleme.append(f"{faza}: modelul {b['model']} nu are rulari valide pentru {len(lipsa)} sarcini: "
                            + ", ".join(lipsa))
    return probleme


def minipilot() -> int:
    probleme = acoperire("pilot") + acoperire("minipilot")
    linii, obs = raport_faza("minipilot")
    _, obs_p, _ = incarca("pilot")
    mare, tabel = compara_minipilot(contori_h0(obs_p), contori_h0(obs))
    comparatie = ["## Comparatia cu pilotul (PROTOCOL 9.4)", ""] + tabel + [""]
    if probleme:
        comparatie += ["**Pragul NU poate fi evaluat (NEEVALUABIL):** fazele nu au aceleasi 25 de sarcini, complete si "
                       "integre, pentru fiecare model. Contoarele de mai sus sunt doar informative.", ""]
        comparatie += [f"- {p}" for p in probleme]
    else:
        comparatie.append(f"**Schimbare mare de comportament: {'DA' if mare else 'NU'}** (prag: diferenta de cel putin "
                          f"{PRAG_MINIPILOT} din 25 la oricare contor, la oricare model).")
        if mare:
            comparatie.append("Decizia autorului: revenirea la textul pilotat sau inghetarea textului corectat, cu limita "
                              "declarata. Nu exista a doua corectura.")
    linii = linii[:2] + comparatie + [""] + linii[2:]
    out_dir = BASE / "rezultate" / "minipilot"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "minipilot.md").write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(linii))
    return 1 if probleme else 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--pilot", action="store_true")
    g.add_argument("--minipilot", action="store_true")
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args()
    if a.pilot:
        return pilot()
    if a.minipilot:
        return minipilot()
    return principal(a.partial)


if __name__ == "__main__":
    sys.exit(main())
