# Verificare sau model mai mare?

**Summary (English, AI-assisted translation; the Romanian text is authoritative).**
On an ordinary laptop (Ryzen 7 5825U, 32 GB RAM, no dedicated GPU), does a small local agent (Qwen3 4B) gain more from one harness improvement — evidence-based self-verification with a single retry — or from switching to a larger model (Qwen3.5 9B)? A 2 × 2 experiment, with 25 short file-reading and calculation tasks checked automatically, without AI judges; 150 runs, each yielding both the baseline and the verified result. We measure success rate and time per success, with symmetric decision rules fixed before data collection.

**Result.** Success rates: 13.3% (4B), 14.7% (4B + verification), 34.7% (9B), 36.0% (9B + verification). Under the preregistered rules the larger model wins (D = −20.0 pp, 95% CI −36.0 to −4.0) and is cheaper per success. However, its advantage came almost entirely from output-format compliance: the 4B model often omitted the required “RASPUNS:” prefix while giving a correct value. In an exploratory re-scoring without that requirement the comparison is inconclusive (D = +10.7 pp, 95% CI −10.7 to +30.7). Self-verification by the same model, seeing only the cited lines, added one success per model. Full report (Romanian, with an English abstract): [rezultate/raport_verificare_sau_model_mai_mare.pdf](rezultate/raport_verificare_sau_model_mai_mare.pdf). *Status: completed.*

---

## Despre ce este

Pornim de la un model mic (Qwen3 4B) cu un agent simplu. Ce aduce mai mult: o verificare a răspunsului pe dovezi, cu o singură reîncercare, sau trecerea la un model mai mare (Qwen3.5 9B)? Și cu ce cost în timp?

Experimentul rulează local, în LM Studio, pe un laptop obișnuit. Folosește 25 de sarcini scurte: navigare între fișiere, calcule și răspunsuri cu citare. Fiecare răspuns este verificat automat, fără evaluatori AI. Regulile de decizie sunt fixate înainte de rulare și sunt simetrice.

- Protocolul complet (înghețat): [PROTOCOL.md](PROTOCOL.md)
- Raportul final: [rezultate/raport_verificare_sau_model_mai_mare.pdf](rezultate/raport_verificare_sau_model_mai_mare.pdf)
- Stare: **încheiat** — auditat, pilotat, înghețat (tag `v1.0-inghetat`), rulat (150/150 rulări valide) și analizat

## Rezultatul pe scurt

| Condiția | Reușite din 75 | p (%) | Timp pe reușită (s) |
|---|---|---|---|
| 4B, agent simplu | 10 | 13,3 | 119,4 |
| 4B + verificare | 11 | 14,7 | 186,7 |
| 9B, agent simplu | 26 | 34,7 | 78,5 |
| 9B + verificare | 27 | 36,0 | 138,2 |

Conform regulilor fixate dinainte, **modelul mai mare câștigă**: D = p(4B + verificare) − p(9B) = −20,0 puncte procentuale (IC 95% −36,0 … −4,0), iar o reușită costă mai puțin timp cu 9B.

Avantajul a venit însă aproape în întregime din **formatul răspunsului**: 4B a omis des prefixul cerut „RASPUNS:”, deși valoarea era corectă. Într-o analiză exploratorie, fără această cerință, comparația devine neconcludentă (D = +10,7 pp, IC 95% −10,7 … +30,7). Omisiunea a crescut după corectura de formulare de după pilot, care nu a mai fost pilotată. Verificarea făcută de același model, pe baza liniilor citate, a adus câte o singură reușită la fiecare model. Detaliile, limitele și lecțiile sunt în raport.

## Ce conține repo-ul

- `scripts/` — agentul, oracolul, planul, rularea, verificarea integrității și analiza (înghețate; hash-uri în `scripts/SHA256SUMS`)
- `data/` — sarcinile, planurile și datele brute: `pilot_rulari.jsonl`, `rulari.jsonl`, `sesiuni.jsonl`
- `rezultate/` — `rezultate.json`, `rezumat.md`, rezumatul pilotului, raportul PDF și, separat, analiza de sensibilitate exploratorie (`rezultate/sensibilitate/`, neînghețată, decisă după vederea datelor)

## Cum se rulează (Windows, PowerShell)

Ai nevoie de Python 3.10+ și LM Studio cu serverul local pornit (port 1234). Nu sunt necesare biblioteci externe. Toate comenzile se dau din folderul repo-ului.

```powershell
# 1. Testele automate (fără LM Studio) – trebuie să treacă înainte de pilot
python -m unittest discover -s scripts -p "test_*.py"

# 2. Pilotul (50 de rulări, nu intră în analiză) și rezumatul lui
python scripts\ruleaza.py --faza pilot
python scripts\analiza.py --pilot

# 3. Înghețarea (o singură dată, după corectura unică) – apoi tag Git v1.0-inghetat
python scripts\verifica.py hash --scrie

# 4. Rularea principală, pe sesiuni (se reia automat de unde a rămas)
python scripts\verifica.py hash
python scripts\ruleaza.py --faza principal

# 5. Analiza – o singură dată, după ce planul este complet
python scripts\analiza.py

# 6. Analiza de sensibilitate exploratorie (fără cerința prefixului)
python rezultate\sensibilitate\analiza_sensibilitate.py
```

Atenție la PowerShell: un click în fereastră (QuickEdit) pune rularea pe pauză până apeși o tastă. O sesiune se oprește în siguranță cu Ctrl+C; rularea în curs se reface la sesiunea următoare, cu același seed.

## Autor și mod de lucru

Ovidiu Boticiu, cercetare independentă **asistată de AI**. Întrebarea, deciziile și rularea sunt ale autorului. Claude a construit protocolul, codul, analiza și raportul, iar auditul unic, înainte de rulare, a fost făcut de Codex.

Agentul de bază (`scripts/agent_v0_1_original.py`) este o copie fidelă a agentului v0.1 al autorului, dintr-un proiect anterior. Este inclus integral, ca experimentul să poată fi reprodus doar din acest repo.
