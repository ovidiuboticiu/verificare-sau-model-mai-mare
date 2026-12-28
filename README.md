# Verificare sau model mai mare?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25490993.svg)](https://doi.org/10.5281/zenodo.25490993)

**Pagina experimentului:** [ovidiuboticiu.github.io/verificare-sau-model-mai-mare.html](https://ovidiuboticiu.github.io/verificare-sau-model-mai-mare.html) – rezultatul, metoda și limitele, raportul complet.

**Summary (English, AI-assisted translation; the Romanian text is authoritative).**
Three preregistered experiments on an ordinary laptop (Ryzen 7 5825U, 32 GB RAM, no dedicated GPU), with a small local file-reading agent and 25 short tasks scored by a deterministic oracle, without AI judges.

- **Experiment 1** asked whether Qwen3 4B gains more from evidence-based self-verification (one retry) or from switching to Qwen3.5 9B. Under the preregistered rules the larger model won (D = −20.0 pp, 95% CI −36.0 to −4.0), but its advantage came almost entirely from output format: the 4B model often omitted the required “RASPUNS:” prefix while giving a correct value. Report: [rezultate/raport_verificare_sau_model_mai_mare.pdf](rezultate/raport_verificare_sau_model_mai_mare.pdf).
- **Experiment 2** asked whether a deterministic, code-based format check (no model call for the check itself; one retry when an error is detected) closes that gap, compared with LLM verification and with the larger model. With a rewritten prompt suffix the 4B model omitted the prefix in only 6 of 75 runs. The primary comparison was inconclusive (D = +2.7 pp, 95% CI −17.3 to +22.7); the format-check variant was cheaper per success (time ratio 0.53, 95% CI 0.33 to 0.84). Without any verification the two models had close observed success rates, although equivalence could not be established. Report: [experiment-2/rezultate/raport_experiment_2.pdf](experiment-2/rezultate/raport_experiment_2.pdf).

- **Experiment 3** tested that suffix directly: the 4B model only and the baseline agent H0 only (retaining its citation gate, without additional post-answer verification branches or retries), the same tasks, and the question suffix of Experiment 1 (S1) versus that of Experiment 2 (S2). S1 and S2 used the same seed within each task–repetition pair, with new seeds relative to Experiments 1 and 2, and both suffixes were interleaved in the same blocks. Omission was defined as absence of the marker anywhere in an existing final answer; runs without a final answer (5 with S1, 0 with S2) stayed in the denominator as non-omissions. The model omitted the prefix in 36 of 75 runs with S1 and in 6 of 75 with S2: dO = +40.0 percentage points (pp) (95% CI +16.0 to +64.0), so under the preregistered rules the suffix of Experiment 1 increases prefix omission. Content-only success was inconclusive (dC = −8.0 pp, 95% CI −22.7 to +4.0). The two suffixes differ in three ways at once, so the design cannot say which part matters. The results concern these two suffixes, one model, one agent and the same 25 reused synthetic Romanian tasks. Report: [experiment-3/rezultate/raport_experiment_3.pdf](experiment-3/rezultate/raport_experiment_3.pdf).

Taken together: the “larger model wins” verdict of Experiment 1 did not recur in Experiment 2. Experiment 3 showed that changing S1 to S2 substantially reduced prefix omission for the tested 4B model and tasks under its controlled design. The close historical counts support, but do not establish, the hypothesis that the suffix contributed substantially to the earlier difference. The exploratory comparison also supports the hypothesis that the 4B model's sensitivity to S1 contributed substantially to the larger model's observed advantage in Experiment 1; this does not overturn its preregistered verdict, and Experiment 3 tested neither the 9B model nor the evidence-verification condition, nor did it estimate a model-by-suffix interaction. *Status: all three experiments completed.*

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

Comparația dintre cele două experimente este **exploratorie**: între ele s-au schimbat sufixul, seed-urile și ziua rulării. Ideea că sufixul experimentului 1 a contribuit la omisiuni a rămas o ipoteză, testată direct în experimentul 3. Detaliile, limitele și lecțiile de proces sunt în raport.

## Experimentul 3, pe scurt

Experimentul 3 a testat direct această ipoteză: **schimbarea sufixului întrebării, singură, modifică frecvența cu care Qwen3 4B omite prefixul „RASPUNS:”?** Un singur model (4B), doar agentul de bază H0 (cu poarta de citare, fără verificări sau reîncercări după răspunsul final acceptat), aceleași 25 de sarcini, sufixul experimentului 1 (S1) față de sufixul experimentului 2 (S2), fiecare folosit exact ca înainte. La aceeași sarcină și repetiție, S1 și S2 au avut același seed (nou față de experimentele 1 și 2), iar cele două sufixe au rulat amestecate în aceleași blocuri. Omisiunea înseamnă lipsa marcajului „RASPUNS:” oriunde într-un răspuns final existent; rulările fără răspuns final (5 la S1, 0 la S2) rămân în numitor ca neomisiuni.

| Sufix | Omisiuni din 75 | O (%) | Pe conținut (%) | Reușite principale (%) |
|---|---|---|---|---|
| S1 (exp. 1) | 36 | 48,0 | 38,7 | 12,0 |
| S2 (exp. 2) | 6 | 8,0 | 46,7 | 42,7 |

- Măsura principală, dO = O(S1) − O(S2) = +40,0 pp (IC 95% +16,0 … +64,0): **sufixul experimentului 1 crește omisiunea prefixului**.
- Măsura secundară, pe conținut: dC = −8,0 pp (IC 95% −22,7 … +4,0), **neconcludent**.
- Diferența s-a concentrat pe 12 sarcini, consecvent în toate cele 3 repetiții: 11 au omis prefixul doar cu S1, una (F02) doar cu S2; F07 l-a omis cu ambele sufixe, iar celelalte 12 sarcini cu niciunul.
- Sufixele diferă prin trei lucruri deodată (ordinea rândurilor, un exemplu de citare fără prefix în S1, formularea instrucțiunii de abținere), deci experimentul nu spune care dintre ele contează.

Rezultatele privesc aceste două sufixe, un singur model, un singur agent și aceleași 25 de sarcini sintetice, folosite a treia oară. Exploratoriu, numărătorile sunt apropiate de cele ale modelului 4B din experimentele 1 (35 de omisiuni din 75) și 2 (6 din 75), pe aceleași sarcini; este o concordanță pe aceiași itemi, nu o replicare pe sarcini noi. Ea susține, fără să o stabilească, ipoteza că sufixul a contribuit substanțial la diferența dintre experimentele 1 și 2 și la avantajul observat al modelului 9B în experimentul 1. Verdictul preînregistrat al experimentului 1 rămâne neschimbat, iar experimentul 3 nu a testat modelul 9B, nici condiția cu verificare pe dovezi.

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

## Cum se rulează

### Windows (PowerShell)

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

### Linux și macOS

Scripturile folosesc doar biblioteca standard Python, deci merg la fel, cu `python3` și căi cu `/`. Testele, verificarea versiunilor înghețate și refacerea analizelor au fost verificate pe Linux; pe macOS nu au fost încercate.

```bash
# Testele automate (fără LM Studio)
python3 -m unittest discover -s scripts -p "test_*.py"
python3 -m unittest discover -s experiment-2/scripts -p "test_*.py"
python3 -m unittest discover -s experiment-3/scripts -p "test_*.py"

# Verificarea versiunilor înghețate
python3 scripts/verifica.py hash
python3 experiment-2/scripts/verifica2.py hash
python3 experiment-3/scripts/verifica3.py hash
```

Rularea cu modelul folosește aceleași comenzi ca în protocoale, cu `python3` și `/` (de exemplu `python3 experiment-3/scripts/ruleaza3.py --faza pilot`). LM Studio există și pentru Linux și macOS; la pornirea fiecărei sesiuni, scriptul cere versiunea LM Studio, runtime-ul și numărul de fire, iar valorile introduse se consemnează în jurnalul sesiunilor.

### Reproducere și replicare

- **Analizele se reproduc exact.** Din datele brute publicate, fiecare analiză dă aceleași cifre și aceleași intervale (bootstrap cu seed fix), pe orice sistem. Analizele refuză să ruleze a doua oară peste rezultatele publicate; pentru o verificare independentă, într-o copie a repo-ului se șterg `rezultate.json`, `rezumat.md` și (la experimentele 2 și 3) `raspunsuri.md` din folderul de rezultate al experimentului, apoi se rulează scriptul de analiză. Pe Linux, cele trei analize au refăcut fișiere identice octet cu octet.
- **Rulările cu modelul nu se reproduc identic.** Pe alt sistem de operare, alt runtime llama.cpp sau alt procesor, mici diferențe numerice pot schimba textul generat, chiar cu aceleași seed-uri. O rulare nouă este deci o **replicare** a experimentului într-un mediu diferit, nu o reproducere identică, iar diferențele de mediu se raportează.

## Citare

Seria este arhivată pe Zenodo. DOI-ul pentru toate versiunile: [10.5281/zenodo.25490993](https://doi.org/10.5281/zenodo.25490993); versiunea 1.1: [10.5281/zenodo.25490996](https://doi.org/10.5281/zenodo.25490996). Datele de citare sunt și în [CITATION.cff](CITATION.cff).

## Licență

Rapoartele, protocoalele, documentația, sarcinile și datele sunt publicate sub **CC BY 4.0**, iar codul Python din `scripts/`, `experiment-2/scripts/` și `experiment-3/scripts/` sub **MIT**. Detaliile sunt în [LICENSES.md](LICENSES.md).

## Autor și mod de lucru

Ovidiu Boticiu, România. Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, aprobarea corecturilor, rularea și interpretarea rezultatelor aparțin autorului. Claude (Anthropic) a construit protocoalele, codul, analizele și rapoartele, la cererea și sub controlul autorului. Auditul unic dinaintea fiecărui experiment a fost făcut de Codex (OpenAI), un instrument AI distinct; nu este o evaluare inter pares umană.

Agentul de bază (`scripts/agent_v0_1_original.py`) este o copie fidelă a agentului v0.1 al autorului, dintr-un proiect anterior. Este inclus integral, ca experimentele să poată fi reproduse doar din acest repo.
