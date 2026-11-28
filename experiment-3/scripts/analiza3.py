"""Analiza experimentului 3 (PROTOCOL 8). Analiza principala se ruleaza O SINGURA DATA.

python experiment-3/scripts/analiza3.py             # -> experiment-3/rezultate/rezultate.json, rezumat.md, raspunsuri.md
python experiment-3/scripts/analiza3.py --pilot     # -> experiment-3/rezultate/pilot/pilot.md (nu intra in analiza)
python experiment-3/scripts/analiza3.py --partial   # doar daca autorul opreste experimentul inainte de final: PARTIAL

Toate evaluarile se recalculeaza din raspunsurile brute, cu oracolul inghetat (experimentele 1 si 2).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun3 as C  # noqa: E402
import oracol2  # noqa: E402  (experimentul 2, inghetat)
import verifica3  # noqa: E402
from analiza2 import percentila, fmt, jv, curat, scrie_atomic  # noqa: E402  (experimentul 2, inghetat)

BASE = C.EXP3
SEED_BOOTSTRAP = 20261128
ITERATII = 10_000
PRAG_PP = 10.0
SUFIXE = C.SUFIXE
TIPURI_CONTINUT = ("corect", "valoare", "citare", "abtinere", "limita_pasi")
TIPURI_FORMAT = ("corect", "gresit", "fara_raspuns")
NAN = float("nan")
# Copiere literala a unui exemplu din sufix (lectia din exp. 2): raspunsul contine exact, cu aceleasi majuscule,
# unul dintre subsirurile „fisier.txt”, „:Ln” sau „<valoare>” (PROTOCOL 8.4; audit, M7).
COPIERE = re.compile(r"fisier\.txt|:Ln|<valoare>")


# ---------------------------------------------------------------- incarcare

def omis(raspuns: str | None) -> bool:
    """Masura principala (PROTOCOL 8.1): raspuns final existent, fara marcajul RASPUNS: (oriunde, ca in oracol).
    O rulare fara raspuns final (limita de pasi) NU este omisiune."""
    return raspuns is not None and not oracol2.are_marcaj(raspuns)


def incarca(faza: str) -> tuple[list[dict], list[dict]]:
    S = C.sarcini()
    inreg = verifica3.citeste_rulari(verifica3.cale_rulari(faza))
    obs = []
    for r in inreg:
        if r["stare"] != "VALIDA":
            continue
        s = verifica3.sarcina_scorare(r["sarcina"], S)
        a = r["rezultat"]["h0"]["raspuns"]
        obs.append({"id": r["id_rulare"], "sarcina": r["sarcina"], "familie": s["familie"], "sufix": r["sufix"],
                    "repetitie": r["repetitie"], "raspuns": a, "omis": omis(a), "cu_raspuns": a is not None,
                    "reusita": oracol2.evalueaza_principal(s, a)["reusita"],
                    "continut": oracol2.evalueaza_continut(s, a)["reusita"],
                    "tip": oracol2.tip_esec(s, a), "copiere": bool(a) and bool(COPIERE.search(a)),
                    "timp": r["rezultat"]["timp_total_s"]})
    return obs, inreg


def sarcini_plan(faza: str) -> list[str]:
    """Toate sarcinile din planul fazei: lista de reesantionare nu depinde de rularile valide."""
    plan = json.loads(verifica3.cale_plan(faza).read_text(encoding="utf-8"))
    return sorted({r["sarcina"] for b in plan["blocuri"] for r in b["rulari"]})


CHEI = ("n", "omis", "cu_raspuns", "reusita", "continut")


def agrega_pe_sarcina(obs: list[dict], ids: list[str] | None = None) -> dict:
    """{sarcina: {sufix: {n, omis, cu_raspuns, reusita, continut}}}. Cu `ids`, fiecare sarcina din lista apare
    chiar fara nicio rulare valida (zero observatii), ca sa ramana in bootstrap si in raport."""
    gol = lambda: {x: dict.fromkeys(CHEI, 0) for x in SUFIXE}  # noqa: E731
    ag: dict = {sid: gol() for sid in (ids or [])}
    for o in obs:
        c = ag.setdefault(o["sarcina"], gol())[o["sufix"]]
        c["n"] += 1
        for k in CHEI[1:]:
            c[k] += int(o[k])
    return ag


# ---------------------------------------------------------------- statistici si masuri

def statistici(ag: dict, ids: list[str]) -> dict:
    tot = {x: dict.fromkeys(CHEI, 0) for x in SUFIXE}
    for sid in ids:
        for x in SUFIXE:
            for k in CHEI:
                tot[x][k] += ag[sid][x][k]
    pr = lambda a, b: 100.0 * a / b if b else NAN  # noqa: E731
    return {"O": {x: pr(tot[x]["omis"], tot[x]["n"]) for x in SUFIXE},
            "O_cu_raspuns": {x: pr(tot[x]["omis"], tot[x]["cu_raspuns"]) for x in SUFIXE},
            "pc": {x: pr(tot[x]["continut"], tot[x]["n"]) for x in SUFIXE},
            "p": {x: pr(tot[x]["reusita"], tot[x]["n"]) for x in SUFIXE},
            "tot": tot}


def masuri(st: dict) -> dict:
    O, Oc, pc, p = st["O"], st["O_cu_raspuns"], st["pc"], st["p"]
    return {
        "dO": O["S1"] - O["S2"],                     # principala
        "dC": pc["S1"] - pc["S2"],                   # secundara confirmatorie
        "dP": p["S1"] - p["S2"],                     # descriptive
        "dO_cu_raspuns": Oc["S1"] - Oc["S2"],
        "O_cu_raspuns_S1": Oc["S1"], "O_cu_raspuns_S2": Oc["S2"],
        "O_S1": O["S1"], "O_S2": O["S2"], "pc_S1": pc["S1"], "pc_S2": pc["S2"], "p_S1": p["S1"], "p_S2": p["S2"],
    }


def bootstrap(ag: dict, iteratii: int = ITERATII) -> dict:
    """Toate masurile pe aceleasi extrageri (reesantionare pe sarcini, cu ambele sufixe si toate repetitiile).
    O singura extragere nedefinita face IC nedefinit."""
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
    w_tinta = max(abs(D), PRAG_PP - abs(D))
    return math.ceil(n_sarcini * (((hi - lo) / 2) / w_tinta) ** 2) if w_tinta > 0 else None


# ---------------------------------------------------------------- reguli de decizie (PROTOCOL 8.2, 8.3)

ETICHETE = {
    "dO": ("sufixul experimentului 1 creste omisiunea prefixului",
           "sufixul experimentului 1 scade omisiunea prefixului",
           "practic fara efect: sufixul nu schimba relevant omisiunea prefixului"),
    "dC": ("sufixul experimentului 1 creste reusita pe continut",
           "sufixul experimentului 1 scade reusita pe continut",
           "practic fara efect asupra reusitei pe continut"),
}


def verdict_diferenta(masura: str, valoare: float, b: dict, iteratii: int = ITERATII) -> tuple[str, str]:
    """Regula simetrica, prag 10 pp, echivalenta testata prima (ca in experimentul 2).
    Al doilea element: ce ar fi produs fiecare dintre celelalte verdicte."""
    poz, neg, ech = ETICHETE[masura]
    lo, hi = b["ic"]
    P = PRAG_PP
    conditii = {
        "ech": f"'{ech}' ar fi cerut IC complet in (-{P:.0f}, +{P:.0f}), adica limita inferioara > -{P:.0f} si "
               f"limita superioara < +{P:.0f}",
        "poz": f"'{poz}' ar fi cerut limita inferioara > 0 si, pentru ca echivalenta are prioritate, "
               f"limita superioara >= +{P:.0f}",
        "neg": f"'{neg}' ar fi cerut limita superioara < 0 si, pentru ca echivalenta are prioritate, "
               f"limita inferioara <= -{P:.0f}",
        "nec": f"'neconcludent' ar fi cerut un IC care contine 0 si iese din (-{P:.0f}, +{P:.0f})",
    }
    if b["nedefinite"] or lo != lo or hi != hi or valoare != valoare:
        # Audit, M4: si in acest caz se dau conditiile celorlalte trei verdicte.
        return (f"neconcludent ({masura} nedefinit in {b['nedefinite']} din {iteratii} extrageri bootstrap)",
                f"IC observat nedefinit: {b['nedefinite']} extrageri bootstrap au avut un sufix fara observatii, "
                f"iar un IC definit cere observatii la ambele sufixe in fiecare extragere. Cu un IC definit: "
                + "; ".join(t for k, t in conditii.items() if k != "nec") + ".")
    if lo > -P and hi < P:
        semn = " (IC exclude 0: diferenta reala, dar sub pragul practic)" if lo > 0 or hi < 0 else ""
        v, cheie = ech + semn, "ech"
    elif lo > 0:
        v, cheie = poz, "poz"
    elif hi < 0:
        v, cheie = neg, "neg"
    else:
        v, cheie = "neconcludent", "nec"
    opus = (f"Regula, in ordine: (1) practic fara efect, (2) limita inferioara > 0, (3) limita superioara < 0, "
            f"(4) altfel neconcludent. IC observat [{lo:+.1f}, {hi:+.1f}] -> '{v}'. "
            + "; ".join(t for k, t in conditii.items() if k != cheie) + ".")
    return v, opus


# ---------------------------------------------------------------- descriptive

def tipuri_esec(obs: list[dict]) -> dict:
    out = {}
    for x in SUFIXE:
        sel = [o for o in obs if o["sufix"] == x]
        out[x] = {"n": len(sel),
                  "format": {t: sum(1 for o in sel if o["tip"][0] == t) for t in TIPURI_FORMAT},
                  "fara_marcaj": sum(o["omis"] for o in sel),
                  "continut": {t: sum(1 for o in sel if o["tip"][1] == t) for t in TIPURI_CONTINUT},
                  "copieri_literale": sum(o["copiere"] for o in sel)}
    return out


def perechi(obs: list[dict]) -> dict:
    """Perechile (sarcina, repetitie) cu ambele rulari valide: omisiune la S1 / la S2."""
    d: dict = {}
    for o in obs:
        d.setdefault((o["sarcina"], o["repetitie"]), {})[o["sufix"]] = o["omis"]
    out = {"perechi": 0, "ambele": 0, "doar_S1": 0, "doar_S2": 0, "niciuna": 0}
    for v in d.values():
        if len(v) == 2:
            out["perechi"] += 1
            k = "ambele" if v["S1"] and v["S2"] else "doar_S1" if v["S1"] else "doar_S2" if v["S2"] else "niciuna"
            out[k] += 1
    return out


def pe_familii(obs: list[dict]) -> dict:
    out = {}
    for fam in ("F", "C", "Q"):
        out[fam] = {}
        for x in SUFIXE:
            sel = [o for o in obs if o["familie"] == fam and o["sufix"] == x]
            out[fam][x] = {"n": len(sel), "omisiuni": sum(o["omis"] for o in sel),
                           "reusite_continut": sum(o["continut"] for o in sel)}
    return out


def pe_sarcini(ag: dict) -> dict:
    out = {}
    for sid in sorted(ag):
        d = ag[sid]
        out[sid] = {f"omis_{x}": f"{d[x]['omis']}/{d[x]['n']}" for x in SUFIXE}
        out[sid].update({f"continut_{x}": f"{d[x]['continut']}/{d[x]['n']}" for x in SUFIXE})
        out[sid]["fara_observatii"] = [x for x in SUFIXE if d[x]["n"] == 0]
        observata = all(d[x]["n"] > 0 for x in SUFIXE)
        # PROTOCOL 4.3: neinformativa = 0% sau 100% omisiuni la ambele sufixe (ramane in analiza).
        out[sid]["neinformativa"] = observata and (all(d[x]["omis"] == 0 for x in SUFIXE)
                                                   or all(d[x]["omis"] == d[x]["n"] for x in SUFIXE))
    return out


def timp_mediu(obs: list[dict]) -> dict:
    out = {}
    for x in SUFIXE:
        sel = [o["timp"] for o in obs if o["sufix"] == x]
        out[x] = round(sum(sel) / len(sel), 1) if sel else None
    return out


def excluse(faza: str) -> dict:
    plan = json.loads(verifica3.cale_plan(faza).read_text(encoding="utf-8"))
    st = verifica3.stare_plan(faza)
    out = {x: {"planificate": 0, "valide": 0, "invalide_definitiv": 0, "lipsa": 0} for x in SUFIXE}
    for b in plan["blocuri"]:
        for r in b["rulari"]:
            o = out[r["sufix"]]
            o["planificate"] += 1
            v = st[r["id"]]
            o["valide" if v == "valida" else "invalide_definitiv" if v == "invalida_definitiv" else "lipsa"] += 1
    return out


# ---------------------------------------------------------------- texte

def tabel_tipuri(tip: dict) -> list[str]:
    linii = ["| Sufix | n | format corect | format gresit | din care fara marcaj | fara raspuns | corect | valoare | "
             "citare | abtinere | limita pasi | copieri literale |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x, v in tip.items():
        f, c = v["format"], v["continut"]
        linii.append(f"| {x} | {v['n']} | {f['corect']} | {f['gresit']} | {v['fara_marcaj']} | {f['fara_raspuns']} | "
                     f"{c['corect']} | {c['valoare']} | {c['citare']} | {c['abtinere']} | {c['limita_pasi']} | "
                     f"{v['copieri_literale']} |")
    return linii


def tabel_sarcini(ps: dict) -> list[str]:
    linii = ["| Sarcina | omis S1 | omis S2 | continut S1 | continut S2 | neinformativa |", "|---|---|---|---|---|---|"]
    for sid, v in ps.items():
        linii.append(f"| {sid} | {v['omis_S1']} | {v['omis_S2']} | {v['continut_S1']} | {v['continut_S2']} | "
                     f"{'da' if v['neinformativa'] else ''} |")
    return linii


def tabel_raspunsuri(obs: list[dict], inreg: list[dict]) -> list[str]:
    linii = ["| Rulare | Sufix | Verdict | Marcaj | Raspuns |", "|---|---|---|---|---|"]
    pe_id = {o["id"]: o for o in obs}
    for r in sorted(inreg, key=lambda r: (r["sarcina"], r["repetitie"], r["sufix"], r["incercare"])):
        if r["stare"] != "VALIDA":
            linii.append(f"| {r['id_rulare']} | {r['sufix']} | INVALIDA | | {curat(r['motiv'])} |")
            continue
        o = pe_id[r["id_rulare"]]
        verdict = ("OK" if o["reusita"] else "esec") + f" ({o['tip'][0]}/{o['tip'][1]})"
        marcaj = "fara raspuns" if not o["cu_raspuns"] else ("OMIS" if o["omis"] else "da")
        linii.append(f"| {o['id']} | {o['sufix']} | {verdict} | {marcaj} | {curat(o['raspuns'])} |")
    return linii


def rezumat_din(rez: dict) -> str:
    m, ic, v = rez["masuri"], rez["ic95"], rez["verdicte"]
    t = rez["totaluri"]
    linii = [f"# Rezultate — experimentul 3{' (PARTIAL)' if rez['partial'] else ''}", "",
             "| Sufix | n | omisiuni | O (%) | reusite pe continut | pc (%) | reusite | p (%) |",
             "|---|---|---|---|---|---|---|---|"]
    for x in SUFIXE:
        linii.append(f"| {x} | {t[x]['n']} | {t[x]['omis']} | {fmt(m[f'O_{x}'])} | {t[x]['continut']} | "
                     f"{fmt(m[f'pc_{x}'])} | {t[x]['reusita']} | {fmt(m[f'p_{x}'])} |")
    linii += ["", "## Masura principala", "",
              f"dO = O(S1) - O(S2) = {fmt(m['dO'])} pp, IC95 [{fmt(ic['dO'][0])}, {fmt(ic['dO'][1])}]",
              f"Verdict: **{v['dO']['verdict']}**", f"_{v['dO']['opus']}_"]
    if v["dO"].get("sarcini_necesare_orientativ"):
        linii.append(f"Estimare orientativa: circa {v['dO']['sarcini_necesare_orientativ']} de sarcini pentru un "
                     f"verdict definit.")
    if rez["afectat_de_infrastructura"]:
        linii.append(f"**Atentie: rezultat afectat de infrastructura** ({fmt(rez['invalide_definitiv_procent'], 2)}% "
                     f"rulari invalide definitiv, peste pragul de 5%; PROTOCOL 7).")
    linii += ["", "## Masura secundara confirmatorie", "",
              f"dC = pc(S1) - pc(S2) = {fmt(m['dC'])} pp, IC95 [{fmt(ic['dC'][0])}, {fmt(ic['dC'][1])}]",
              f"Verdict: **{v['dC']['verdict']}**", f"_{v['dC']['opus']}_", "",
              "## Descriptive (fara verdict)", ""]
    for k in ("dP", "dO_cu_raspuns", "O_S1", "O_S2", "pc_S1", "pc_S2", "p_S1", "p_S2"):
        linii.append(f"- {k} = {fmt(m[k])}, IC95 [{fmt(ic[k][0])}, {fmt(ic[k][1])}]")
    for x in SUFIXE:      # audit, M3: ambele rate conditionate, cu numitorii
        linii.append(f"- omisiunea intre rularile cu raspuns, {x}: {t[x]['omis']}/{t[x]['cu_raspuns']} = "
                     f"{fmt(m[f'O_cu_raspuns_{x}'])}%")
    p = rez["perechi"]
    linii += ["", f"Perechi (sarcina, repetitie) cu ambele rulari valide: {p['perechi']}; omisiune la ambele "
                  f"{p['ambele']}, doar la S1 {p['doar_S1']}, doar la S2 {p['doar_S2']}, la niciunul {p['niciuna']}.",
              "", "Tipuri de esec (format / continut):", ""] + tabel_tipuri(rez["tipuri_esec"])
    neinf = [s for s, x in rez["pe_sarcini"].items() if x["neinformativa"]]
    fara_obs = [f"{s} ({', '.join(x['fara_observatii'])})" for s, x in rez["pe_sarcini"].items() if x["fara_observatii"]]
    linii += ["", f"Sarcini neinformative pentru omisiune (raman in analiza): {', '.join(neinf) if neinf else 'niciuna'}",
              f"Sarcini cu un sufix fara nicio observatie valida (raman in bootstrap): "
              f"{'; '.join(fara_obs) if fara_obs else 'niciuna'}", "",
              "Rulari excluse (invalide de doua ori) pe sufix: " +
              ", ".join(f"{k}: {x['invalide_definitiv']} din {x['planificate']}" for k, x in rez["excluse_pe_sufix"].items()),
              "", "## Pe sarcini", ""] + tabel_sarcini(rez["pe_sarcini"]) + [""]
    return "\n".join(linii)


def text_raspunsuri(obs: list[dict], inreg: list[dict], partial: bool = False) -> str:
    return "\n".join([f"# Raspunsurile rularii principale{' (PARTIAL)' if partial else ''} (pentru citirea manuala)", "",
                      "Ordonate pe sarcina, repetitie si sufix, ca perechile S1/S2 sa stea alaturi.", ""]
                     + tabel_raspunsuri(obs, inreg)) + "\n"


# ---------------------------------------------------------------- analiza principala

def verificari_inainte_de_analiza() -> list[str]:
    probleme = verifica3.verifica_dependente()
    probleme += verifica3.verifica_sums()
    probleme += verifica3.verifica_manifest_sesiuni("principal")
    probleme += verifica3.verifica_checkpoint("principal", exact=True)
    if not probleme:
        ok, p_int, _ = verifica3.integritate("principal")
        probleme += [] if ok else p_int
    return probleme


def jurnal_analizat() -> dict:
    date = verifica3.cale_rulari("principal").read_bytes()
    return {"sha256": hashlib.sha256(date).hexdigest(), "octeti": len(date)}


def principal(partial: bool, iteratii: int = ITERATII) -> int:
    """Audit, B3: rezervarea exclusiva se ia INAINTE de alegerea intre calcul, refacere si refuz; existenta
    rezultatului se verifica sub rezervare; se elibereaza doar rezervarea acestei executii. Daca executia este
    intrerupta (exceptie), rezervarea ramane si semnaleaza intreruperea."""
    out_dir = BASE / "rezultate"
    out_dir.mkdir(exist_ok=True)
    blocare = out_dir / ".analiza.lock"
    jeton = verifica3.rezerva(blocare)
    if jeton is None:
        print("OPRIT: o analiza este in curs sau a fost intrerupta (experiment-3/rezultate/.analiza.lock exista). "
              "Daca nu ruleaza alt proces, analiza a fost intrerupta: sterge manual fisierul .lock, consemneaza "
              "intreruperea in raport si porneste din nou.")
        return 2
    rc = _principal_sub_rezervare(partial, iteratii, out_dir)     # o exceptie lasa rezervarea pe loc
    verifica3.elibereaza(blocare, jeton)
    return rc


def _principal_sub_rezervare(partial: bool, iteratii: int, out_dir: Path) -> int:
    out_json, out_md, out_rasp = out_dir / "rezultate.json", out_dir / "rezumat.md", out_dir / "raspunsuri.md"
    probleme = verificari_inainte_de_analiza()
    if probleme:
        print("OPRIT: verificarile dinaintea analizei nu au trecut:\n  " + "\n  ".join(probleme))
        return 2
    if out_json.exists():
        # Analiza a fost deja publicata: se refac doar documentele lipsa, fara bootstrap, si doar din ACELASI
        # jurnal pe care l-a analizat analiza publicata (audit, I2).
        lipsa = [p for p in (out_md, out_rasp) if not p.exists()]
        if not lipsa:
            print("OPRIT: analiza principala a fost deja rulata (experiment-3/rezultate/rezultate.json exista). "
                  "Se ruleaza o singura data.")
            return 2
        rez = json.loads(out_json.read_text(encoding="utf-8"))
        if rez.get("jurnal_analizat") != jurnal_analizat():
            print("OPRIT: jurnalul principal difera de cel analizat in rezultate.json; documentele nu se refac "
                  "dintr-un alt instantaneu.")
            return 2
        if out_md in lipsa:
            scrie_atomic(out_md, rezumat_din(rez))
        if out_rasp in lipsa:
            obs_r, inreg_r = incarca("principal")
            scrie_atomic(out_rasp, text_raspunsuri(obs_r, inreg_r, rez["partial"]))
        print("Refacut din rezultate.json si din jurnalul validat (analiza nu a fost repetata): "
              + ", ".join(p.name for p in lipsa))
        return 0
    numar = verifica3.integritate("principal")[2]
    incomplet = numar["neinceputa"] + numar["de_reluat"]
    if incomplet and not partial:
        print(f"OPRIT: planul nu este complet ({numar}). Foloseste --partial doar daca opresti experimentul inainte de final.")
        return 2
    instantaneu = jurnal_analizat()
    obs, inreg = incarca("principal")
    ag = agrega_pe_sarcina(obs, sarcini_plan("principal"))
    st = statistici(ag, sorted(ag))
    m = masuri(st)
    bs = bootstrap(ag, iteratii)
    verdicte = {}
    for k in ("dO", "dC"):
        v, opus = verdict_diferenta(k, m[k], bs[k], iteratii)
        verdicte[k] = {"verdict": v, "opus": opus,
                       "sarcini_necesare_orientativ": sarcini_necesare(m[k], bs[k]["ic"], len(ag))
                       if v.startswith("neconcludent") else None}
    total = sum(numar.values())
    rezultat = {
        "partial": bool(incomplet), "stare_plan": numar,
        "jurnal_analizat": instantaneu,
        "invalide_definitiv_procent": round(100.0 * numar["invalida_definitiv"] / total, 2),
        "afectat_de_infrastructura": numar["invalida_definitiv"] / total > 0.05,
        "excluse_pe_sufix": excluse("principal"),
        "totaluri": st["tot"],
        "masuri": {k: jv(v) for k, v in m.items()},
        "ic95": {k: [jv(a) for a in v["ic"]] for k, v in bs.items()},
        "extrageri_nedefinite": {k: v["nedefinite"] for k, v in bs.items()},
        "statut": {"dO": "principala", "dC": "secundara confirmatorie", "restul": "descriptiv"},
        "verdicte": verdicte,
        "perechi": perechi(obs),
        "tipuri_esec": tipuri_esec(obs),
        "pe_familii": pe_familii(obs),
        "pe_sarcini": pe_sarcini(ag),
        "timp_mediu_pe_rulare_s": timp_mediu(obs),
        "parametri": {"iteratii": iteratii, "seed_bootstrap": SEED_BOOTSTRAP, "prag_pp": PRAG_PP,
                      "unitate_reesantionare": "sarcina"},
    }
    scrie_atomic(out_json, json.dumps(rezultat, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
    scrie_atomic(out_rasp, text_raspunsuri(obs, inreg, rezultat["partial"]))
    text = rezumat_din(rezultat)
    scrie_atomic(out_md, text)
    print(text)
    return 0


# ---------------------------------------------------------------- pilot

def stare_pilot() -> tuple[list[str], bool, list[dict]]:
    """Audit, B1. Intoarce (probleme care opresc raportul, plan complet?, invalide definitive).
    Opresc raportul: dependentele modificate, nicio sesiune inchisa, jurnalul diferit de ultimul punct de control,
    problemele de integritate (inclusiv o evaluare refacuta diferit de cea consemnata)."""
    probleme = verifica3.verifica_dependente()
    if probleme:
        return probleme, False, []
    if verifica3.ultimul_checkpoint("pilot") is None:
        return ["nu exista nicio sesiune de pilot inchisa"], False, []
    probleme = verifica3.verifica_checkpoint("pilot", exact=True)
    ok, p_int, numar = verifica3.integritate("pilot")
    probleme += [] if ok else p_int
    if probleme:
        return probleme, False, []
    complet = numar["neinceputa"] + numar["de_reluat"] == 0
    st = verifica3.stare_plan("pilot")
    ultimele: dict[str, dict] = {}
    for r in verifica3.citeste_rulari(verifica3.cale_rulari("pilot")):
        ultimele[r["id_rulare"]] = r
    invalide = [{"id": rid, "motiv": ultimele[rid]["motiv"]} for rid, v in sorted(st.items()) if v == "invalida_definitiv"]
    return [], complet, invalide


def pilot() -> int:
    """Cod de iesire: 0 = raportul final al pilotului; 1 = raport INCOMPLET (plan neincheiat); 2 = refuzat."""
    probleme, complet, invalide = stare_pilot()
    if probleme:
        print("OPRIT: raportul pilotului nu se poate scrie:\n  " + "\n  ".join(probleme))
        return 2
    obs, inreg = incarca("pilot")
    titlu = "# Pilot (nu intra in analiza)" if complet else \
        "# Pilot INCOMPLET (nu este raportul final al pilotului; nu intra in analiza)"
    linii = [titlu, ""]
    if not complet:
        linii += ["**Planul pilotului nu este incheiat**: exista pozitii neincepute sau rulari invalide de reluat. "
                  "Decizia de corectura se ia doar pe raportul final.", ""]
    linii += ["## Rulari invalide definitiv (excluse)", ""]
    linii += [f"- {x['id']}: {x['motiv']}" for x in invalide] or ["- niciuna"]
    linii += ["", "## Tipuri de esec pe sufix (PROTOCOL 4.4, 10.1)", ""] + tabel_tipuri(tipuri_esec(obs))
    ag = agrega_pe_sarcina(obs, sarcini_plan("pilot"))
    st = statistici(ag, sorted(ag))
    linii += ["", "| Sufix | rulari valide | omisiuni | reusite pe continut | reusite |", "|---|---|---|---|---|"]
    for x in SUFIXE:
        t = st["tot"][x]
        linii.append(f"| {x} | {t['n']} | {t['omis']} | {t['continut']} | {t['reusita']} |")
    if obs:
        medie = sum(o["timp"] for o in obs) / len(obs)
        linii += ["", f"Timp mediu pe rulare: {medie:.0f} s. Durata estimata a rularii principale (150 de rulari): "
                      f"{medie * 150 / 60:.0f} minute de calcul (informativ).", ""]
    linii += ["## Pe sarcini", ""] + tabel_sarcini(pe_sarcini(ag))
    linii += ["", "## Raspunsurile (verificare manuala a oracolului)", ""] + tabel_raspunsuri(obs, inreg)
    out_dir = BASE / "rezultate" / "pilot"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pilot.md").write_text("\n".join(linii) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(linii))
    return 0 if complet else 1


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
