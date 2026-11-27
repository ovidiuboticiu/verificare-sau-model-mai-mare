"""Test de viteza pentru alegerea configuratiei LM Studio, INAINTE de pilot (PROTOCOL 6.1).

Ruleaza agentul real (H0 + H1) pe 3 sarcini (cate una din fiecare familie), cu ambele modele, pentru
configuratia setata acum in LM Studio. Masoara doar viteza si erorile; reusita NU se interpreteaza aici.

Pentru fiecare configuratie de testat:
  1. seteaza in LM Studio motorul (CPU / Vulkan) si numarul de fire;
  2. descarca modelele din memorie (Eject sau, in PowerShell: lms unload --all);
  3. python scripts\\banc_viteza.py --eticheta CPU-8
La final:   python scripts\\banc_viteza.py --rezumat
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_h  # noqa: E402
import plan  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
FISIER = BASE / "data" / "banc_viteza.jsonl"
SARCINI_BANC = ["F02", "C02", "Q03"]


def ruleaza(eticheta: str, apel=agent_h.apel_lmstudio) -> None:
    sarcini = {s["id"]: s for s in json.loads((BASE / "data" / "sarcini.json").read_text(encoding="utf-8"))["sarcini"]}
    for model in plan.MODELE.values():
        print(f"\n{eticheta} | {model}: incalzire (incarcarea modelului nu se masoara)...")
        t0 = time.perf_counter()
        try:
            apel([{"role": "user", "content": "Raspunde cu JSON: action=finish, file=\"\", answer=\"OK\"."}],
                 model, 1, agent_h.v01.SCHEMA)
        except agent_h.EroareInfrastructura as exc:
            print(f"  EROARE la incalzire: {exc}")
            continue
        print(f"  incarcare + incalzire: {time.perf_counter() - t0:.0f} s")
        for sid in SARCINI_BANC:
            s = sarcini[sid]
            seed = plan.seed_rulare("banc", sid, 1)
            linie = {"eticheta": eticheta, "model": model, "sarcina": sid, "ora_utc":
                     datetime.now(timezone.utc).isoformat(timespec="seconds")}
            try:
                r = agent_h.ruleaza_sarcina(s["intrebare"], BASE / "data" / "sarcini" / sid, model, seed, apel=apel)
                ap = r["apeluri"]
                linie.update({"eroare": None, "timp_rulare_s": r["h1"]["timp_s"], "apeluri": len(ap),
                              "tokeni_completare": sum(a["tokeni_completare"] or 0 for a in ap),
                              "timp_apeluri_s": round(sum(a["timp_s"] for a in ap), 2)})
                print(f"  {sid}: {r['h1']['timp_s']:.0f} s, {len(ap)} apeluri")
            except agent_h.EroareInfrastructura as exc:
                linie.update({"eroare": str(exc)})
                print(f"  {sid}: EROARE {exc}")
            with FISIER.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(linie, ensure_ascii=False) + "\n")


def rezumat() -> None:
    if not FISIER.exists():
        print("Nu exista masuratori.")
        return
    linii = [json.loads(l) for l in FISIER.read_text(encoding="utf-8").splitlines() if l.strip()]
    etichete = list(dict.fromkeys(l["eticheta"] for l in linii))
    print(f"{'Configuratie':<14}{'Model':<26}{'rulari':>7}{'erori':>7}{'s/rulare':>10}{'s/apel':>9}{'tok/s gen':>11}")
    totaluri = {}
    for e in etichete:
        for m in plan.MODELE.values():
            sel = [l for l in linii if l["eticheta"] == e and l["model"] == m]
            if not sel:
                continue
            ok = [l for l in sel if not l["eroare"]]
            err = len(sel) - len(ok)
            if ok:
                sr = statistics.mean(l["timp_rulare_s"] for l in ok)
                sa = sum(l["timp_apeluri_s"] for l in ok) / max(1, sum(l["apeluri"] for l in ok))
                tps = sum(l["tokeni_completare"] for l in ok) / max(1e-9, sum(l["timp_apeluri_s"] for l in ok))
                totaluri.setdefault(e, []).append(sr)
                print(f"{e:<14}{m:<26}{len(sel):>7}{err:>7}{sr:>10.1f}{sa:>9.1f}{tps:>11.1f}")
            else:
                print(f"{e:<14}{m:<26}{len(sel):>7}{err:>7}{'—':>10}")
    print("\nTimp mediu pe rulare, ambele modele adunate (mai mic = mai bine):")
    for e, v in sorted(totaluri.items(), key=lambda kv: sum(kv[1])):
        complet = " (incomplet: lipseste un model)" if len(v) < len(plan.MODELE) else ""
        print(f"  {e:<14}{sum(v):8.1f} s{complet}")
    print("\nObs.: 's/apel' include si procesarea promptului; 'tok/s gen' e aproximativ (tokeni generati / timp total).")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--eticheta", help="numele configuratiei setate acum in LM Studio, ex. CPU-8 sau Vulkan")
    ap.add_argument("--rezumat", action="store_true")
    a = ap.parse_args()
    if a.rezumat:
        rezumat()
    elif a.eticheta:
        ruleaza(a.eticheta)
    else:
        ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
