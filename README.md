# Verificare sau model mai mare?

**Summary (English, AI-assisted translation; the Romanian text is authoritative).**
Three preregistered experiments on an ordinary laptop (Ryzen 7 5825U, 32 GB RAM, no dedicated GPU), with a small local file-reading agent and 25 short tasks scored by a deterministic oracle, without AI judges.

- **Experiment 1** asked whether Qwen3 4B gains more from evidence-based self-verification (one retry) or from switching to Qwen3.5 9B. Under the preregistered rules the larger model won (D = −20.0 pp, 95% CI −36.0 to −4.0), but its advantage came almost entirely from output format: the 4B model often omitted the required “RASPUNS:” prefix while giving a correct value. Report: [rezultate/raport_verificare_sau_model_mai_mare.pdf](rezultate/raport_verificare_sau_model_mai_mare.pdf).
- **Experiment 2** asked whether a deterministic, code-based format check (no model call for the check itself; one retry when an error is detected) closes that gap, compared with LLM verification and with the larger model. With a rewritten prompt suffix the 4B model omitted the prefix in only 6 of 75 runs. The primary comparison was inconclusive (D = +2.7 pp, 95% CI −17.3 to +22.7); the format-check variant was cheaper per success (time ratio 0.53, 95% CI 0.33 to 0.84). Without any verification the two models had close observed success rates, although equivalence could not be established. Report: [experiment-2/rezultate/raport_experiment_2.pdf](experiment-2/rezultate/raport_experiment_2.pdf).

- **Experiment 3** tested that suffix directly: the 4B model only, the plain agent only, the same tasks and identical seeds, with the question suffix of Experiment 1 (S1) versus that of Experiment 2 (S2), both suffixes interleaved in the same blocks. The model omitted the prefix in 36 of 75 runs with S1 and in 6 of 75 with S2: dO = +40.0 points (95% CI +16.0 to +64.0), so under the preregistered rules the suffix of Experiment 1 increases prefix omission. Content-only success was inconclusive (−8.0 points, 95% CI −22.7 to +4.0). The two suffixes differ in three ways at once, so the design cannot say which part matters. Report: [experiment-3/rezultate/raport_experiment_3.pdf](experiment-3/rezultate/raport_experiment_3.pdf).

Taken together: the “larger model wins” verdict of Experiment 1 did not recur with the revised suffix (Experiment 2), and the suffix alone was shown to drive the 4B model's prefix omissions (Experiment 3). That the advantage of the larger model in Experiment 1 came mostly from the suffix is a plausible but exploratory inference, because Experiment 3 did not run the 9B model. *Status: all three experiments completed.*

---

## Despre ce este

Pornim de la un model mic (Qwen3 4B) cu un agent simplu care citește fișiere text și răspunde cu citare. Ce aduce mai mult: o verificare a răspunsului sau trecerea la un model mai mare (Qwen3.5 9B)? Și cu ce cost în timp?

Experimentele rulează local, în LM Studio, pe un laptop obișnuit, doar pe CPU. Folosesc aceleași 25 de sarcini scurte: navigare între fișiere, calcule și răspunsuri cu citare. Fiecare răspuns este verificat automat, fără evaluatori AI. Regulile de decizie sunt fixate înainte de rulare și sunt simetrice.

| | Experimentul 1 | Experimentul 2 | Experimentul 3 |
|---|---|---|---|
| Întrebarea | verificare pe dovezi (prin LLM) sau model mai mare? | verificare a formatului prin cod, verificare prin LLM sau model mai mare? | sufixul întrebării, singur, schimbă omisiunea prefixului la 4B? |
| Unde | rădăcina repo-ului | folderul [`experiment-2/`](experiment-2/) | folderul [`experiment-3/`](experiment-3/) |
| Protocol | [PROTOCOL.md](PROTOCOL.md) | [experiment-2/PROTOCOL.md](experiment-2/PROTOCOL.md) | [experiment-3/PROTOCOL.md](experiment-3/PROTOCOL.md) |
| Raport | [rezultate/raport_verificare_sau_model_mai_mare.pdf](rezultate/raport_verificare_sau_model_mai_mare.pdf) | [experiment-2/rezultate/raport_experiment_2.pdf](experiment-2/rezultate/raport_experiment_2.pdf) | [experiment-3/rezultate/raport_experiment_3.pdf](experiment-3/rezultate/raport_experiment_3.pdf) |
| Versiunea înghețată | tag `v1.0-inghetat` | tag `v2.0-inghetat` | tag `v3.0-inghetat` |
| Stare | încheiat (150/150 rulări valide) | încheiat (150/150 rulări valide) | încheiat (150/150 rulări valide) |

## Experimentul 1, pe scurt

| Condiția | Reușite din 75 | p (%) | Timp pe reușită (s) |
|---|---|---|---|
| 4B, agent simplu | 10 | 13,3 | 119,4 |
| 4B + verificare | 11 | 14,7 | 186,7 |
| 9B, agent simplu | 26 | 34,7 | 78,5 |
| 9B + verificare | 27 | 36,0 | 138,2 |

Conform regulilor fixate dinainte, **modelul mai mare câștigă**: D = p(4B + verificare) − p(9B) = −20,0 puncte procentuale (IC 95% −36,0 … −4,0), iar o reușită costă mai puțin timp cu 9B.

Avantajul a venit însă aproape în întregime din **formatul răspunsului**: 4B a omis prefixul cerut „RASPUNS:” în 35 din 75 de rulări, deși valoarea era adesea corectă. Într-o analiză exploratorie, fără această cerință, comparația devine neconcludentă (D = +10,7 pp, IC 95% −10,7 … +30,7). Omisiunea a crescut după corectura de formulare de după pilot, care nu a mai fost pilotată. Verificarea făcută de același model, pe baza liniilor citate, a adus câte o singură reușită la fiecare model.

## Experimentul 2, pe scurt

Experimentul 2 a pornit de la această constatare: **o verificare deterministă a formatului, făcută prin cod (fără apelarea unui model pentru verificarea propriu-zisă), cu o singură reîncercare atunci când este detectată o eroare, închide diferența dintre 4B și 9B?** Fiecare rulare a dat trei rezultate din același punct de plecare: agentul simplu (H0), agentul cu verificarea formatului (HF) și agentul cu verificarea prin LLM din experimentul 1 (HV). Sufixul întrebării a fost rescris, cu fiecare exemplu în forma exactă cerută.

| Condiția | Reușite din 75 | p (%) | Pe conținut (%) | Timp pe reușită (s) |
|---|---|---|---|---|
| 4B, agent simplu | 32 | 42,7 | 46,7 | 36,6 |
| 4B + verificarea formatului | 35 | 46,7 | 46,7 | 34,3 |
| 4B + verificare prin LLM | 35 | 46,7 | 50,7 | 63,3 |
| 9B, agent simplu | 33 | 44,0 | 46,7 | 64,3 |
| 9B + verificarea formatului | 33 | 44,0 | 46,7 | 64,8 |
| 9B + verificare prin LLM | 36 | 48,0 | 50,7 | 94,5 |

- Comparația principală, D = p(4B + verificarea formatului) − p(9B) = +2,7 pp (IC 95% −17,3 … +22,7): **neconcludent**. Verdictul „modelul mai mare câștigă” era accesibil la acest volum și nu a apărut; echivalența nu era, după estimarea făcută dinainte, accesibilă cu 25 de sarcini.
- Costul în timp: varianta cu verificarea formatului a fost **mai ieftină pe reușită** (R = 0,53, IC 95% 0,33 … 0,84). Cu reușita neconcludentă, regulile nu dau o recomandare practică.
- Comparațiile secundare (pe conținut; verificarea formatului față de verificarea prin LLM la 4B): ambele neconcludente, cu estimarea 0,0 pp.
- Cu sufixul nou, 4B a omis prefixul doar în 6 din 75 de rulări; verificarea formatului a adăugat prefixul în toate cele 6 cazuri (3 au devenit reușite) și nu a stricat niciun răspuns, dar nu a remediat cele 2 omisiuni ale lui 9B. Fără nicio verificare, cele două modele au obținut rate de reușită observate apropiate, fără ca datele să permită demonstrarea echivalenței lor.

Comparația dintre cele două experimente este **exploratorie**: între ele s-au schimbat sufixul, seed-urile și ziua rulării. Ideea că sufixul experimentului 1 a provocat omisiunile a rămas o ipoteză, testată direct în experimentul 3. Detaliile, limitele și lecțiile de proces sunt în raport.

## Experimentul 3, pe scurt

Experimentul 3 a testat direct această ipoteză: **schimbarea sufixului întrebării, singură, modifică frecvența cu care Qwen3 4B omite prefixul „RASPUNS:”?** Un singur model (4B), doar agentul simplu (H0), aceleași 25 de sarcini, sufixul experimentului 1 (S1) față de sufixul experimentului 2 (S2), fiecare folosit exact ca înainte. La aceeași sarcină și repetiție, S1 și S2 au avut același seed, iar cele două sufixe au rulat amestecate în aceleași blocuri.

| Sufix | Omisiuni din 75 | O (%) | Pe conținut (%) | Reușite principale (%) |
|---|---|---|---|---|
| S1 (exp. 1) | 36 | 48,0 | 38,7 | 12,0 |
| S2 (exp. 2) | 6 | 8,0 | 46,7 | 42,7 |

- Măsura principală, dO = O(S1) − O(S2) = +40,0 pp (IC 95% +16,0 … +64,0): **sufixul experimentului 1 crește omisiunea prefixului**.
- Măsura secundară, pe conținut: dC = −8,0 pp (IC 95% −22,7 … +4,0), **neconcludent**.
- Omisiunea ține puternic de sarcină: cu S1, 12 sarcini au omis prefixul de fiecare dată, iar celelalte 13 niciodată; cu S2, doar F02 și F07.
- Sufixele diferă prin trei lucruri deodată (ordinea rândurilor, un exemplu de citare fără prefix în S1, formularea instrucțiunii de abținere), deci experimentul nu spune care dintre ele contează.

Exploratoriu, cifrele reproduc aproape exact pe cele ale modelului 4B din experimentele 1 (35 de omisiuni din 75) și 2 (6 din 75), pe aceleași sarcini. Este plauzibil că avantajul modelului mai mare din experimentul 1 a venit în mare parte din sufix, dar experimentul 3 nu a rulat modelul 9B, deci această concluzie rămâne exploratorie.

## Ce conține repo-ul

**Experimentul 1** (la rădăcină, înghețat):

- `scripts/` — agentul, oracolul, planul, rularea, verificarea integrității și analiza (hash-uri în `scripts/SHA256SUMS`)
- `data/` — sarcinile, planurile și datele brute: `pilot_rulari.jsonl`, `rulari.jsonl`, `sesiuni.jsonl`
- `rezultate/` — `rezultate.json`, `rezumat.md`, rezumatul pilotului, raportul PDF și, separat, analiza de sensibilitate exploratorie (`rezultate/sensibilitate/`, decisă după vederea datelor)

**Experimentul 2** (folderul `experiment-2/`, înghețat):

- `scripts/` — rularea ramificată (H0, HF, HV), verificarea formatului, scorările, planurile, verificarea integrității, analiza și testele automate (hash-uri în `experiment-2/scripts/SHA256SUMS`). Agentul, oracolul și sarcinile experimentului 1 sunt importate, nu copiate, și verificate prin SHA-256 înainte de fiecare sesiune.
- `data/` — sarcinile cu sufixul nou, planurile și datele brute ale pilotului, mini-pilotului și rulării principale
- `rezultate/` — `rezultate.json`, `rezumat.md`, `raspunsuri.md` (toate răspunsurile, pentru citirea manuală), rapoartele pilotului și mini-pilotului și raportul PDF
- `raport/` — sursa raportului și șablonul (pandoc + xelatex, font Tinos)

**Experimentul 3** (folderul `experiment-3/`, înghețat):

- `scripts/` — agentul H0 (importat din experimentele 1 și 2), planurile, rularea pe sesiuni, verificarea integrității și a dependențelor (inclusiv identitatea sufixelor), analiza, estimarea dinainte a lățimii intervalelor și testele automate (hash-uri în `experiment-3/scripts/SHA256SUMS`). Codul, oracolul și sarcinile experimentelor 1 și 2 sunt importate, nu copiate, și verificate prin SHA-256 înainte de fiecare sesiune.
- `data/` — planurile și datele brute ale pilotului și ale rulării principale, plus jurnalul sesiunilor; întrebările se citesc direct din sarcinile înghețate ale experimentelor 1 și 2
- `rezultate/` — `rezultate.json`, `rezumat.md`, `raspunsuri.md` (toate răspunsurile, cu perechile S1/S2 alăturate), raportul pilotului și raportul PDF
- `raport/` — sursa raportului și șablonul

## Cum se rulează (Windows, PowerShell)

Ai nevoie de Python 3.10+ și LM Studio cu serverul local pornit (port 1234). Nu sunt necesare biblioteci externe. Toate comenzile se dau din rădăcina repo-ului. Comenzile complete, cu ordinea pașilor, sunt în fiecare protocol: [PROTOCOL.md](PROTOCOL.md) pentru experimentul 1, [experiment-2/PROTOCOL.md](experiment-2/PROTOCOL.md), secțiunea 15, pentru experimentul 2 și [experiment-3/PROTOCOL.md](experiment-3/PROTOCOL.md), secțiunea 15, pentru experimentul 3.

```powershell
# Testele automate (fără LM Studio)
python -m unittest discover -s scripts -p "test_*.py"
python -m unittest discover -s experiment-2\scripts -p "test_*.py"
python -m unittest discover -s experiment-3\scripts -p "test_*.py"

# Verificarea versiunilor înghețate
python scripts\verifica.py hash
python experiment-2\scripts\verifica2.py hash
python experiment-3\scripts\verifica3.py hash
```

Atenție la PowerShell: un click în fereastră (QuickEdit) pune rularea pe pauză până apeși o tastă. O sesiune se oprește în siguranță cu Ctrl+C; rularea în curs se reface la sesiunea următoare, cu același seed.

## Autor și mod de lucru

Ovidiu Boticiu, cercetător independent. Cercetarea este **realizată cu AI, nu de AI**: întrebările, deciziile, aprobarea corecturilor, rularea și interpretarea rezultatelor aparțin autorului. Claude (Anthropic) a construit protocoalele, codul, analizele și rapoartele, la cererea și sub controlul autorului. Auditul unic dinaintea fiecărui experiment a fost făcut de Codex (OpenAI).

Agentul de bază (`scripts/agent_v0_1_original.py`) este o copie fidelă a agentului v0.1 al autorului, dintr-un proiect anterior. Este inclus integral, ca experimentele să poată fi reproduse doar din acest repo.
