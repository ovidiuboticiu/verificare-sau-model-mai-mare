---
title: "Verificarea formatului prin cod sau modelul mai mare?"
subtitle: "Experimentul 2: o verificare deterministă a formatului pentru agenți locali, pe un laptop fără GPU dedicat"
author: "Ovidiu Boticiu"
date: "28 noiembrie 2026"
lang: ro-RO
---

\Needspace{6\baselineskip}

## Abstract

**Background.** In a first experiment (Experiment 1, same repository), a simple local file-reading agent running Qwen3 4B Instruct 2507 lost clearly to the larger Qwen3.5 9B model (D = −20.0 percentage points, 95% CI −36.0 to −4.0). Almost all of that gap came from output format: the 4B model omitted the required “RASPUNS:” prefix in 35 of 75 runs, often with a correct answer.

**Question.** Does a deterministic format check, done by code (no model call for the check itself) with one retry when an error is detected, close the gap between the 4B and the 9B model? How does it compare with an LLM-based verification and with the larger model?

**Design.** 25 synthetic Romanian tasks × 3 repetitions × 2 models = 150 runs on a CPU-only laptop. Each run yielded three results: the plain agent (H0), plus the code-based format check (HF), plus the LLM verification of Experiment 1 (HV), the last two as independent branches after H0. The question suffix was rewritten so that every example shows the exact required format. Scoring used the deterministic oracle of Experiment 1; a content-only score was preregistered as a secondary measure. Decision rules were symmetric (10-point threshold, task-level bootstrap). The protocol was audited, piloted, corrected once (with a verification mini-pilot) and frozen by a Git tag and SHA-256 hashes.

**Results.** All 150 runs were valid. Success rates: 4B 42.7%, 4B + format check 46.7%, 4B + LLM verification 46.7%, 9B 44.0%. The primary contrast D = p(4B + format check) − p(9B) was +2.7 points (95% CI −17.3 to +22.7): inconclusive. The format-check variant was cheaper per success (time ratio 0.53, 95% CI 0.33 to 0.84). Both secondary contrasts were inconclusive (both estimates 0.0). Without any verification the two models had close observed success rates (+1.3 points, CI −17.3 to +20.0), although the data do not establish their equivalence; the 4B model omitted the prefix in only 6 of 75 runs.

**Conclusion.** Under the preregistered rules there is no practical recommendation: success is inconclusive, so time alone does not decide. The “larger model wins” verdict of Experiment 1, which was reachable at this sample size, did not recur with the revised question suffix. Equivalence of the two models could not be shown; this was known in advance to be out of reach with 25 tasks. Whether the rewritten suffix caused the drop in prefix omissions was not tested and remains a hypothesis.

**Keywords:** local language models; agents; output format; deterministic verification; self-verification; model size; preregistration; bootstrap.

\clearpage

## 1. Întrebarea

Experimentul 1 din același repozitoriu (Boticiu, 2026) a comparat două căi de îmbunătățire pentru un agent local simplu, care citește fișiere text și răspunde cu citare: o verificare pe dovezi făcută de același model, cu o singură reîncercare, sau trecerea de la Qwen3 4B Instruct 2507 la Qwen3.5 9B. Modelul mai mare a câștigat clar (D = −20,0 pp, IC 95% [−36,0; −4,0]). Avantajul a venit însă aproape în întregime din formatul răspunsului: modelul 4B a omis prefixul obligatoriu „RASPUNS:” în 35 din 75 de rulări, adesea cu valoarea și citarea corecte. Într-o analiză exploratorie fără cerința prefixului, comparația a devenit neconcludentă.

De aici a pornit întrebarea experimentului 2: **o verificare deterministă a formatului, făcută prin cod, fără apelarea unui model pentru verificarea propriu-zisă și cu o singură reîncercare atunci când este detectată o eroare, închide diferența dintre 4B și 9B? Și cum se compară cu verificarea prin LLM și cu modelul mai mare?** Reîncercarea, atunci când are loc, presupune apeluri suplimentare la model; verificarea în sine, nu.

Experimentul testează o singură verificare de format, precis definită, pe aceleași 25 de sarcini, cu aceleași modele și același mediu ca experimentul 1. Nu testează alte forme de verificare și nici alte modele.

\Needspace{6\baselineskip}

## 2. Metodă

### 2.1 Design

Fiecare dintre cele 150 de rulări (25 de sarcini × 3 repetiții × 2 modele) a produs trei rezultate, pornind din aceeași stare:

- **H0:** agentul v0.1, identic cu cel din experimentul 1;
- **HF:** H0 plus verificarea formatului prin cod, cu o singură reîncercare;
- **HV:** H0 plus verificarea prin LLM din experimentul 1, cu o singură reîncercare.

\noindent HF și HV încep amândouă după primul răspuns final acceptat al lui H0, ca două ramuri independente: fiecare primește propria copie a conversației și a listei de fișiere citite, iar ce se întâmplă într-o ramură nu se vede în cealaltă. Comparațiile H0–HF, H0–HV și HF–HV sunt astfel pereche, în aceeași rulare. Ordinea ramurilor (F apoi V sau V apoi F) a fost fixată în plan și a alternat, câte 12 sau 13 rulări de fiecare fel în fiecare bloc, ca un eventual avantaj de cache al serverului să se împartă egal. Timpul lui HF este timpul lui H0 plus durata ramurii F; analog pentru HV.

Un bloc a cuprins un model, o repetiție și cele 25 de sarcini, în ordine amestecată; ordinea blocurilor a fost 4B, 9B, 9B, 4B, 4B, 9B. Seed-urile au fost aceleași pentru 4B și 9B la aceeași sarcină și repetiție și diferite de toate seed-urile experimentului 1.

### 2.2 Verificarea formatului (HF)

După primul răspuns final acceptat de poarta de citare, codul verifică trei condiții: răspunsul conține marcajul „RASPUNS:” (sau „RĂSPUNS:”), textul de după marcaj nu este gol și există cel puțin o citare de forma `[fisier.txt:Ln]` sau, ca interval de linii, `[fisier.txt:Ln-Lm]` (fișiere `.txt` sau `.md`). Verificarea nu impune o singură formă textuală exactă a întregului răspuns, ci acest set de condiții. Sunt exact condițiile de format pe care le folosește oracolul. Verificarea nu folosește răspunsul corect, liniile-cheie sau alt model.

Dacă formatul este corect, răspunsul H0 rămâne final, iar ramura F nu face niciun apel. Altfel, agentul primește un mesaj fix („Raspuns respins de verificarea de format. Raspunsul final trebuie sa aiba exact forma: RASPUNS: \<valoare\> [fisier.txt:Ln]. Trimite din nou raspunsul final in aceasta forma.”) și are trei pași suplimentari. Un răspuns nou acceptat devine final, fără o nouă verificare; altfel rămâne H0.

### 2.3 Verificarea prin LLM (HV)

HV este identic cu varianta verificată din experimentul 1: același model primește, într-un context nou, întrebarea, răspunsul și doar liniile citate și întoarce un JSON cu un verdict și o problemă. La respingere, agentul are o reîncercare de trei pași, iar răspunsul reîncercat nu mai este verificat. Varianta a fost păstrată intenționat cu slăbiciunile observate în experimentul 1, pentru continuitate.

### 2.4 Sarcinile, sufixul și oracolul

Cele 25 de sarcini sunt cele din experimentul 1, cu fișierele verificate prin SHA-256: navigare între mai multe fișiere (familia F), calcule (C) și răspunsuri citate din documente (Q). O singură sarcină (Q05) cere abținerea, pentru că informația lipsește. Regula pentru sarcinile prea grele sau prea ușoare a fost fixată dinainte: nicio excludere și nicio înlocuire.

Singura modificare a sarcinilor este sufixul întrebării. Sufixul nou pune cerința de format prima și are fiecare exemplu în forma completă cerută:

> Răspunde în forma: RASPUNS: \<valoare\> [fisier.txt:Ln]\
> Dacă informația nu apare în fișiere, răspunde: RASPUNS: NECUNOSCUT [fisier.txt:L1], citând fișierul pe care l-ai verificat.

\noindent Forma de mai sus este cea de după corectura unică (secțiunea 3).

Scorarea **principală** folosește oracolul experimentului 1, neschimbat: valoarea corectă, citarea unei linii-cheie și prefixul. Scorarea **pe conținut** folosește același oracol, dar ignoră prefixul; a fost înregistrată dinainte ca măsură secundară confirmatorie. Fiecare răspuns final primește și două etichete descriptive: formatul (corect, greșit, fără răspuns) și tipul de rezultat pe conținut (corect, valoare greșită, citare greșită, abținere, limita de pași).

### 2.5 Mediul de rulare

Mediul a fost cel din experimentul 1: un laptop Acer Aspire Lite 15 (AMD Ryzen 7 5825U, 32 GB RAM), Windows 11, LM Studio 0.4.29, runtime-ul CPU llama.cpp v2.83.0, 8 fire, fără descărcare pe GPU, context 8192, ambele modele în cuantizarea Q4_K_M. Raționamentul intern a fost oprit și detectat automat la fiecare apel. Eșantionarea: temperatura 0,7, top-p 0,8, top-k 20.

### 2.6 Analiza și regulile de decizie

Comparația principală este **D = p(4B-HF) − p(9B-H0)**: „adaug verificarea formatului” față de „trec la modelul mai mare”, ambele pornind de la 4B-H0. Costul în timp este **R = T(4B-HF) / T(9B-H0)**, unde T este timpul total al celulei împărțit la numărul de reușite. Comparațiile secundare confirmatorii sunt **Dc** (D pe scorarea pe conținut) și **E = p(4B-HF) − p(4B-HV)**.

Intervalele de încredere de 95% provin dintr-un bootstrap pe sarcini (10.000 de iterații, intervale percentilice), cu toate măsurile calculate pe aceleași extrageri (Efron și Tibshirani, 1993). Pragul de relevanță practică este de 10 puncte procentuale. Regula este simetrică și se aplică în această ordine: IC complet în (−10; +10) înseamnă „practic echivalente”; altfel, limita inferioară peste 0 înseamnă că primul termen câștigă; altfel, limita superioară sub 0 înseamnă că al doilea termen câștigă; altfel, rezultatul este neconcludent. Pentru R: IC complet sub 1 înseamnă că verificarea formatului este mai ieftină, IC complet peste 1 înseamnă că modelul mai mare este mai ieftin. Un tabel fixat dinainte combină cele două verdicte într-o concluzie practică; dacă reușita este neconcludentă, nu se face nicio recomandare.

Estimarea făcută dinainte, pe datele experimentului 1, a arătat o semi-lățime a IC pentru D de circa 15–19 pp la 25 de sarcini. Consecința a fost declarată în protocol: verdictul „practic echivalente” (diferența se închide) nu era accesibil la acest volum, iar dacă HF repara formatul, rezultatul cel mai probabil era „neconcludent”. Verdictul „modelul mai mare câștigă” era accesibil. Aceste concluzii, ca și numerele de sarcini menționate mai jos (circa 90–190 sau „de patru până la opt ori mai multe”), sunt estimări orientative ale preciziei, bazate pe variabilitatea observată anterior, nu un calcul formal al puterii statistice, o imposibilitate matematică sau o garanție că un volum mai mare ar produce un verdict.

\Needspace{6\baselineskip}

## 3. Desfășurare și integritate

Protocolul și codul au trecut printr-un singur audit extern (Codex), pe commitul `bc7ba45`. Auditul a găsit patru probleme blocante (de exemplu, un fișier în plus într-un folder de sarcină nu era detectat, iar pragul mini-pilotului putea fi evaluat pe date incomplete), cinci importante și două minore. Toate au fost corectate înainte de pilot, fiecare cu un test automat; niciuna nu a atins un text văzut de model.

**Pilotul** (50 de rulări, 27 noiembrie 2026) a avut toate rulările valide, iar fiecare verdict al oracolului a fost verificat de mână. Pilotul a scos la iveală un defect al sufixului: în exemplul de abținere scria `[fisier.txt:Ln]`, iar modelul 4B a copiat literal substituentul „Ln” în răspunsurile „NECUNOSCUT”. Poarta de citare le-a respins corect, iar agentul a ajuns la limita de pași. Toate cele 9 copieri literale au fost răspunsuri de abținere; în experimentul 1, cu exemplul `[fisier.txt:L1]`, din 66 de răspunsuri „NECUNOSCUT” niciunul nu copiase exemplul.

**Corectura unică**, aprobată de autor, a înlocuit în exemplul de abținere `Ln` cu `L1`. Pentru că a atins un text văzut de model, a urmat un **mini-pilot** de 50 de rulări, cu un prag fixat dinainte: o schimbare de cel puțin 5 din 25, pe oricare model, la omisiunea formatului sau la oricare tip de eșec. Pragul nu a fost atins: cea mai mare diferență a fost creșterea abținerilor 4B de la 0 la 3. Copierile literale au dispărut, iar sarcina de abținere Q05 a fost rezolvată de ambele modele.

Versiunea finală a fost înghețată prin manifestul `experiment-2/scripts/SHA256SUMS` și tagul Git `v2.0-inghetat` (commitul `0c15dba`), după ce autorul a confirmat pe laptop că fișierele locale sunt identice cu cele înghețate. **Rularea principală** s-a făcut într-o singură sesiune, pe 28 noiembrie 2026, între 05:25 și 07:01 UTC: 150 de rulări valide, nicio rulare invalidă, cu integritatea datelor, punctul de control și manifestul verificate la final. Timpul de calcul a fost de circa 37 de minute pentru 4B și 57 de minute pentru 9B. Analiza a fost rulată o singură dată. Toate cele 450 de răspunsuri finale au fost apoi citite manual, grupate pe sarcini; nu a fost găsită nicio eroare a oracolului.

\clearpage

## 4. Rezultate

### 4.1 Rezultatele pe celule

\Needspace{10\baselineskip}

**Tabelul 1. Reușite pe celule (75 de rulări fiecare)**

| Celula | Reușite | p (%) | Reușite pe conținut | pc (%) | T (s/reușită) |
|:--|--:|--:|--:|--:|--:|
| 4B-H0 | 32 | 42,7 | 35 | 46,7 | 36,6 |
| 4B-HF | 35 | 46,7 | 35 | 46,7 | 34,3 |
| 4B-HV | 35 | 46,7 | 38 | 50,7 | 63,3 |
| 9B-H0 | 33 | 44,0 | 35 | 46,7 | 64,3 |
| 9B-HF | 33 | 44,0 | 35 | 46,7 | 64,8 |
| 9B-HV | 36 | 48,0 | 38 | 50,7 | 94,5 |

\noindent La 4B, HF a ridicat reușita principală până la nivelul reușitei pe conținut (35 din 75): după HF nu a mai rămas niciun răspuns cu formatul greșit. La 9B, HF nu a schimbat nimic.

### 4.2 Comparația principală: reușita

**D = p(4B-HF) − p(9B-H0) = +2,7 pp, IC 95% [−17,3; +22,7]. Verdict: neconcludent.**

Ce ar fi produs celelalte verdicte: „verificarea formatului câștigă” ar fi cerut o limită inferioară peste 0 (și, cum echivalența are prioritate, o limită superioară de cel puțin +10); „modelul mai mare câștigă” ar fi cerut o limită superioară sub 0 (și o limită inferioară de cel mult −10), adică un rezultat ca în experimentul 1; „practic echivalente” ar fi cerut un IC complet în (−10; +10). După estimarea orientativă din protocol, un verdict definit la această estimare ar cere circa 186 de sarcini (estimare orientativă, secțiunea 2.6).

### 4.3 Comparația principală: costul în timp

**R = T(4B-HF) / T(9B-H0) = 0,53, IC 95% [0,33; 0,84]. Verdict: verificarea formatului este mai ieftină pe reușită.**

Verdictul opus („modelul mai mare mai ieftin”) ar fi cerut un IC complet peste 1; un rezultat neconcludent ar fi cerut un IC care conține 1. Diferența vine în principal din viteza de generare: modelul 9B a fost de circa două ori mai lent pe apel, iar HF a adăugat timp doar în cele 6 rulări 4B în care s-a declanșat (în medie 4,8 s pe declanșare).

### 4.4 Concluzia practică

Conform tabelului fixat dinainte, cu reușita neconcludentă **nu se face nicio recomandare**, indiferent de verdictul pentru timp. Avantajul de cost al lui HF este real, dar nu poate decide singur, fiindcă datele nu arată că cele două variante au aceeași reușită.

### 4.5 Comparațiile secundare confirmatorii

**Dc = pc(4B-HF) − pc(9B-H0) = 0,0 pp, IC 95% [−18,7; +18,7]. Verdict: neconcludent.** Pe conținut, ambele celule au exact 35 de reușite din 75.

**E = p(4B-HF) − p(4B-HV) = 0,0 pp, IC 95% [−13,3; +12,0]. Verdict: neconcludent.** Cele două verificări au dat la 4B aceeași reușită principală (35 din 75), dar pe căi diferite (secțiunea 4.6), iar HV a costat aproape dublu în timp.

Pentru ambele comparații, celelalte verdicte ar fi cerut aceleași condiții ca la D: o limită inferioară peste 0, o limită superioară sub 0 sau un IC complet în (−10; +10).

### 4.6 Analize descriptive

Analizele din această secțiune au fost fixate dinainte, dar fără regulă de decizie.

\Needspace{10\baselineskip}

**Tabelul 2. Efecte descriptive (pp, IC 95% bootstrap pe sarcini)**

| Efect | Estimare | IC 95% |
|:--|--:|:--|
| Efectul HF la 4B (4B-HF − 4B-H0) | +4,0 | [0,0; +12,0] |
| Efectul HF la 9B | 0,0 | [0,0; 0,0] |
| Efectul HV la 4B | +4,0 | [−4,0; +14,7] |
| Efectul HV la 9B | +4,0 | [−5,3; +14,7] |
| Efectul modelului fără verificare (9B-H0 − 4B-H0) | +1,3 | [−17,3; +20,0] |
| Efectul modelului pe conținut, fără verificare | 0,0 | [−18,7; +18,7] |
| D cu verificarea prin LLM (4B-HV − 9B-H0) | +2,7 | [−16,0; +21,3] |

**Verificarea formatului.** La 4B, HF s-a declanșat în 6 rulări din 75, toate la două sarcini. La F07 (de 3 ori), modelul răspunsese „RAL 7016 [paleta.txt:L2]” fără prefix; după mesaj a adăugat prefixul, iar toate cele 3 rulări au devenit reușite. La F02 (de 3 ori), răspunsul fără prefix era „NECUNOSCUT”; după mesaj modelul a adăugat prefixul, dar răspunsul a rămas o abținere greșită. HF nu a stricat niciun răspuns. La 9B, HF s-a declanșat de 2 ori, ambele la Q08: modelul a răspuns „NU [conditii_comanda.txt:L9]” fără prefix, iar după mesajul de format a repetat același răspuns, tot fără prefix. HF nu a reparat nimic la 9B.

**Verificarea prin LLM.** Verificatorul a respins 33 de răspunsuri la 4B și 28 la 9B. A reparat 5 răspunsuri la 4B și 6 la 9B și a stricat 2, respectiv 3. La 4B, HV a dublat abținerile (de la 7 la 15): unele respingeri au transformat valori greșite în „NECUNOSCUT”. Verificatorul a acceptat 3 răspunsuri 4B și 2 răspunsuri 9B fără prefix, deci nu a funcționat ca verificare de format.

\Needspace{10\baselineskip}

**Tabelul 3. Tipurile de rezultat ale răspunsurilor finale (din 75)**

| Celula | Format greșit | Corect pe conținut | Valoare greșită | Citare greșită | Abținere | Limita de pași |
|:--|--:|--:|--:|--:|--:|--:|
| 4B-H0 | 6 | 35 | 30 | 3 | 7 | 0 |
| 4B-HF | 0 | 35 | 30 | 3 | 7 | 0 |
| 4B-HV | 6 | 38 | 21 | 1 | 15 | 0 |
| 9B-H0 | 2 | 35 | 18 | 3 | 15 | 4 |
| 9B-HF | 2 | 35 | 18 | 3 | 15 | 4 |
| 9B-HV | 2 | 38 | 22 | 0 | 11 | 4 |

\noindent Formatul greșit înseamnă aici, în toate cazurile, lipsa marcajului „RASPUNS:”. Cele 4 rulări 9B ajunse la limita de pași au avut citări combinate pe care poarta de citare nu le acceptă (de exemplu `[facturi.txt:L1-L3,L5]`), aceeași greșeală ca în pilot și mini-pilot; în toate patru, valoarea propusă era oricum greșită.

**Familii de sarcini și sarcini individuale.** Fără verificare, 9B a fost mai bun la răspunsurile citate din documente (Q: 87,5% față de 75,0%), iar 4B la navigarea între fișiere (F: 20,8% față de 12,5%); la calcule, cele două modele au fost egale (C: 33,3%). Treisprezece din cele 25 de sarcini au fost neinformative, cu același rezultat în toate cele 6 celule: șase rezolvate de fiecare dată (C04, Q01, Q04–Q07) și șapte niciodată (C02, C05, C09, F01–F03, F05). Printre sarcinile informative, diferențele dintre modele au mers în ambele sensuri (de exemplu C06, Q02 și Q03 în favoarea lui 9B; C03, F06 și Q08 în favoarea lui 4B), ceea ce explică în parte lățimea intervalelor. Rezultatele pe fiecare sarcină sunt în Anexa A.

\Needspace{6\baselineskip}

## 5. Comparația cu experimentul 1 (exploratorie)

Comparația din această secțiune a fost decisă după vederea datelor și **nu este confirmatorie**. Cele două experimente au folosit aceleași sarcini, aceleași modele, același agent, același oracol și același calculator, dar au diferit prin sufixul întrebării, prin seed-uri și prin ziua rulării. Experimentul 2 nu a testat sufixul ca factor.

\Needspace{10\baselineskip}

**Tabelul 4. H0 în cele două experimente (din 75 de rulări)**

| Măsură | Exp. 1, 4B | Exp. 2, 4B | Exp. 1, 9B | Exp. 2, 9B |
|:--|--:|--:|--:|--:|
| Reușită principală | 10 (13,3%) | 32 (42,7%) | 26 (34,7%) | 33 (44,0%) |
| Reușită pe conținut | 31 (41,3%) | 35 (46,7%) | 28 (37,3%) | 35 (46,7%) |
| Răspunsuri fără prefix | 35 | 6 | 2 | 2 |

\noindent În experimentul 1, diferența principală dintre modele (H0) a fost de +21,3 pp în favoarea lui 9B; în experimentul 2, de +1,3 pp. Pe conținut, diferența a fost mică în ambele experimente. Datele sunt compatibile cu ipoteza că sufixul experimentului 1, care conținea un exemplu de citare fără prefix, a provocat omisiunile modelului 4B, iar sufixul nou, cu exemple în forma completă, le-a redus. Ipoteza nu este demonstrată de aceste date: diferența ar putea proveni, cel puțin în parte, din alte diferențe dintre rulări. Un experiment care variază doar sufixul ar putea o testa direct.

\Needspace{6\baselineskip}

## 6. Discuție

### 6.1 Ce arată experimentul

Cu regulile fixate dinainte, experimentul nu poate spune dacă verificarea formatului prin cod închide diferența dintre 4B și 9B: comparația principală este neconcludentă. Arată însă trei lucruri.

Primul: verdictul experimentului 1, „modelul mai mare câștigă”, nu s-a repetat. Acest verdict era accesibil la volumul de față, iar estimarea a ieșit aproape de zero (+2,7 pp), cu un IC care conține 0. Avantajul de 20 pp al modelului 9B din experimentul 1 nu s-a dovedit o proprietate robustă a modelului pe aceste sarcini.

Al doilea: costul în timp. Cu verificarea formatului, modelul 4B a ajuns la o reușită cu circa jumătate din timpul modelului 9B, iar intervalul de încredere exclude egalitatea. Fără o diferență demonstrată la reușită, acest avantaj nu devine recomandare, dar este un rezultat confirmator.

Al treilea: cele două verificări se comportă diferit. Verificarea formatului este ieftină și, în rulările observate, nu a stricat niciun răspuns; a remediat toate cele 6 omisiuni ale prefixului la 4B, dar nu și cele 2 ale lui 9B, iar la conținut nu ajută. Detecția deterministă a unei erori nu garantează și remedierea ei: corectura o face tot modelul, iar răspunsul reîncercat nu este reverificat. Verificarea prin LLM a schimbat conținutul în ambele direcții (a reparat și a stricat răspunsuri și a crescut abținerile la 4B), cu un cost în timp aproape dublu, și a acceptat răspunsuri fără prefix. Rezultatul este compatibil cu literatura despre limitele auto-corectării fără feedback extern (Huang et al., 2024; Kamoi et al., 2024), dar experimentul nu a fost proiectat să testeze această ipoteză.

### 6.2 Ce nu arată experimentul

Experimentul nu arată că cele două modele sunt echivalente: un IC de la −17 la +23 pp este compatibil și cu o diferență practic importantă în oricare direcție. Nu arată că sufixul a cauzat scăderea omisiunilor (secțiunea 5). Nu se extinde la alte sarcini, alte modele, alte cuantizări, alte calculatoare sau la verificări de format mai complexe. Diferența dintre modele nu izolează nici efectul numărului de parametri, pentru că cele două modele aparțin unor generații Qwen diferite.

### 6.3 Ce ar fi schimbat concluzia

Dacă 4B ar fi omis prefixul la fel de des ca în experimentul 1, HF ar fi avut mult de reparat, iar D ar fi depins de cât de bine repară; scenariul era prevăzut în protocol și ar fi dus probabil tot la un rezultat neconcludent, dar cu un efect HF mare. Dacă 9B ar fi rămas la fel de bun pe conținut ca 4B, dar mai disciplinat ca format, verdictul „modelul mai mare câștigă” ar fi rămas posibil; nu s-a întâmplat. Pentru verdictul „practic echivalente” ar fi fost nevoie de un set de sarcini de patru până la opt ori mai mare.

### 6.4 Lecții de proces

Lista de verificare formulată după experimentul 1 a funcționat. Pilotul raportează acum tipurile de eșec, iar așa a fost găsit defectul exemplului de abținere. Corectura a fost urmată de un mini-pilot cu prag fixat dinainte, care a confirmat că a eliminat defectul fără o schimbare mare de comportament. Măsura pe conținut a fost înregistrată dinainte. Auditul extern a găsit probleme reale de infrastructură, care ar fi putut produce rezultate greșite în situații de întrerupere sau de date incomplete. O lecție nouă: un substituent abstract într-un exemplu („Ln”) poate fi copiat literal de un model mic, mai ales acolo unde modelul nu are o valoare reală de pus în locul lui.

### 6.5 Întrebări deschise și direcții de cercetare

Experimentul lasă câteva întrebări pe care datele de față le ridică, dar nu le pot rezolva. Le enumerăm în ordinea în care ni se par cele mai utile; niciuna nu a fost testată aici.

1. **A cauzat sufixul omisiunea prefixului?** Comparația cu experimentul 1 (secțiunea 5) sugerează acest lucru, dar nu îl demonstrează. Un experiment mic ar putea răspunde direct: doar modelul 4B și agentul simplu, aceleași 25 de sarcini, sufixul experimentului 1 față de sufixul experimentului 2, măsurând omisiunea prefixului. Diferența observată între experimente este mare (35 față de 6 din 75), deci probabil ar ajunge același volum pentru un verdict definit.
2. **De ce se abține modelul 9B la întrebări care au răspuns?** Abținerile au fost unul dintre principalele tipuri de eșec ale lui 9B (15 din 75 de rulări, după cele 18 valori greșite). Rămâne de aflat dacă le încurajează chiar instrucțiunea de abținere din sufix, de exemplu printr-o comparație cu și fără această frază.
3. **Merită extinsă verificarea prin cod la sintaxa citărilor?** Toate rulările 9B ajunse la limita de pași au avut citări combinate pe care poarta de citare nu le acceptă, iar modelul a repetat aceeași citare până la limită. O verificare deterministă care să explice forma corectă a citării, nu doar a prefixului, ar transforma aceste rulări în răspunsuri evaluabile, la fel de ieftin ca HF. În datele de față câștigul ar fi fost doar de format: în toate cele 4 rulări valoarea era oricum greșită.
4. **Ce face verificatorul LLM cu răspunsurile corecte?** La 4B, verificarea prin LLM a dublat abținerile (de la 7 la 15) și a stricat câteva răspunsuri corecte. Ar merita testat un verificator care vede fișierele întregi sau un verificator mai mare decât agentul.
5. **Mărimea modelului, separat de generație.** Diferența dintre Qwen3 4B și Qwen3.5 9B amestecă numărul de parametri cu generația modelului. O comparație între două modele din aceeași generație (de exemplu Qwen3.5 4B și Qwen3.5 9B) ar izola mai bine efectul mărimii.
6. **Sunt cele două modele echivalente?** Pentru un verdict de echivalență în ±10 pp ar fi nevoie, orientativ, de aproximativ 90–190 de sarcini (secțiunea 2.6), deci de sarcini noi, construite independent de rezultatele de până acum. Ar fi și un test al generalizării, nu doar al preciziei.

\Needspace{6\baselineskip}

## 7. Limite

- Cele 25 de sarcini sunt scurte, sintetice și în limba română, iar ipoteza experimentului 2 s-a născut din datele experimentului 1, pe aceleași sarcini; rezultatele nu se generalizează la sarcini noi, lungi sau reale.
- Două modele din generații Qwen diferite, o singură cuantizare, un singur laptop, doar CPU.
- Volumul permite confirmarea faptului că diferența rămâne, nu și a faptului că se închide; 13 din 25 de sarcini au fost neinformative.
- Promptul de sistem al agentului v0.1 conține un exemplu de citare fără prefix; a fost păstrat neschimbat, ca agentul de bază să rămână cel din experimentul 1.
- HV păstrează slăbiciunile din experimentul 1: verificatorul vede doar liniile citate, iar răspunsul reîncercat nu este reverificat.
- Comparația dintre modele se face între blocuri diferite; comparațiile H0–HF–HV, în aceeași rulare. Ramurile rulează una după alta, iar ordinea alternată reduce, dar nu elimină, un eventual efect de cache asupra timpilor.
- Două comparații secundare confirmatorii, fără corecție pentru comparații multiple.
- Comparația cu experimentul 1 (secțiunea 5) este exploratorie.
- Oracolul aplică reguli fixe: de exemplu, „7-10 zile lucrătoare” este considerat greșit la întrebarea despre durata maximă, iar o abținere este recunoscută doar dacă primul cuvânt al valorii este „necunoscut”.

\Needspace{6\baselineskip}

## 8. Transparență, reproducere și rolul instrumentelor AI

Protocolul, scripturile, sarcinile, planurile, datele brute ale pilotului, mini-pilotului și rulării principale, jurnalul sesiunilor, rezultatele și tabelul tuturor răspunsurilor sunt publicate în repozitoriul `ovidiuboticiu/verificare-sau-model-mai-mare` (https://github.com/ovidiuboticiu/verificare-sau-model-mai-mare), în folderul `experiment-2`; versiunea înghețată are tagul `v2.0-inghetat`. Experimentul 1 se află în același repozitoriu, la rădăcină, cu tagul `v1.0-inghetat`. Testele automate și comenzile de rulare sunt descrise în protocolul experimentului 2.

Cercetare independentă, asistată de AI. Întrebarea de cercetare, deciziile asupra designului și a protocolului, aprobarea corecturilor, rularea experimentului și interpretarea rezultatelor aparțin autorului. Claude (Anthropic) a asistat la redactarea protocolului, a codului, a analizei și a acestui raport, la cererea și sub controlul autorului. Codex (OpenAI) a efectuat auditul pre-execuție. Modelele testate sunt instrumente de măsurare, nu autori. Rezumatul în engleză este o traducere asistată de AI; textul de referință este cel în română.

\Needspace{6\baselineskip}

## 9. Concluzie

În rulările observate, verificarea deterministă a formatului a adăugat prefixul în toate cele 6 răspunsuri 4B care îl omiseseră (3 dintre ele au devenit reușite), nu a stricat niciun răspuns și a avut un cost de timp neglijabil. Nu a remediat însă cele 2 omisiuni ale modelului 9B: mecanismul detectează eroarea în mod determinist, dar remedierea depinde de model, iar răspunsul reîncercat nu este reverificat. Pentru că modelul 4B a omis prefixul rar în acest experiment (6 din 75 de rulări), câștigul a fost mic (+4 pp). Comparația principală cu modelul mai mare a fost neconcludentă (D = +2,7 pp, IC 95% [−17,3; +22,7]), iar varianta cu verificarea formatului a fost mai ieftină pe reușită (R = 0,53, IC 95% [0,33; 0,84]). Conform regulilor fixate dinainte, nu rezultă nicio recomandare practică.

Rezultatul cel mai informativ privește experimentul 1: verdictul „modelul mai mare câștigă”, accesibil la acest volum, nu s-a repetat cu sufixul revizuit al întrebării, iar fără nicio verificare cele două modele au obținut rate de reușită observate apropiate, fără ca datele să permită demonstrarea echivalenței lor. Datele sunt compatibile cu ideea că avantajul aparent al modelului mai mare din experimentul 1 a venit din formatul promptului, nu din competență, dar această idee rămâne o ipoteză, de testat printr-un experiment care variază doar sufixul. Pentru cine rulează agenți locali, lecția practică este modestă și concretă: înainte de a trece la un model mai mare, merită verificat dacă promptul cere formatul fără ambiguități și dacă o verificare a formatului prin cod nu rezolvă deja problema.

\Needspace{16\baselineskip}

## Bibliografie

\noindent\hangindent=1.27cm Boticiu, O. (2026). *Verificare sau model mai mare? Un experiment preînregistrat cu agenți locali pe un laptop fără GPU dedicat*. Raport tehnic de cercetare. Repozitoriul `ovidiuboticiu/verificare-sau-model-mai-mare`, tag `v1.0-inghetat`.

\noindent\hangindent=1.27cm Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.

\noindent\hangindent=1.27cm Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A. W., Song, X., & Zhou, D. (2024). Large Language Models Cannot Self-Correct Reasoning Yet. În *The Twelfth International Conference on Learning Representations (ICLR 2024)*. [arXiv:2310.01798](https://arxiv.org/abs/2310.01798)

\noindent\hangindent=1.27cm Kamoi, R., Zhang, Y., Zhang, N., Han, J., & Zhang, R. (2024). When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs. *Transactions of the Association for Computational Linguistics*, 12, 1417–1440. [doi:10.1162/tacl_a_00713](https://doi.org/10.1162/tacl_a_00713)

\clearpage

## Anexa A. Reușite pe sarcini

\Needspace{6\baselineskip}

**Tabelul A1. Reușite din 3 pe sarcină și celulă (scorarea principală)**

Sarcinile marcate cu * au fost neinformative (același rezultat în toate cele 6 celule).

| Sarcina | 4B-H0 | 4B-HF | 4B-HV | 9B-H0 | 9B-HF | 9B-HV |
|:--|--:|--:|--:|--:|--:|--:|
| C01 | 3 | 3 | 2 | 3 | 3 | 2 |
| C02* | 0 | 0 | 0 | 0 | 0 | 0 |
| C03 | 2 | 2 | 2 | 0 | 0 | 0 |
| C04* | 3 | 3 | 3 | 3 | 3 | 3 |
| C05* | 0 | 0 | 0 | 0 | 0 | 0 |
| C06 | 0 | 0 | 0 | 3 | 3 | 1 |
| C07 | 0 | 0 | 0 | 0 | 0 | 1 |
| C08 | 1 | 1 | 1 | 0 | 0 | 0 |
| C09* | 0 | 0 | 0 | 0 | 0 | 0 |
| F01* | 0 | 0 | 0 | 0 | 0 | 0 |
| F02* | 0 | 0 | 0 | 0 | 0 | 0 |
| F03* | 0 | 0 | 0 | 0 | 0 | 0 |
| F04 | 2 | 2 | 2 | 3 | 3 | 3 |
| F05* | 0 | 0 | 0 | 0 | 0 | 0 |
| F06 | 3 | 3 | 2 | 0 | 0 | 0 |
| F07 | 0 | 3 | 0 | 0 | 0 | 1 |
| F08 | 0 | 0 | 3 | 0 | 0 | 3 |
| Q01* | 3 | 3 | 3 | 3 | 3 | 3 |
| Q02 | 0 | 0 | 0 | 3 | 3 | 3 |
| Q03 | 0 | 0 | 2 | 3 | 3 | 3 |
| Q04* | 3 | 3 | 3 | 3 | 3 | 3 |
| Q05* | 3 | 3 | 3 | 3 | 3 | 3 |
| Q06* | 3 | 3 | 3 | 3 | 3 | 3 |
| Q07* | 3 | 3 | 3 | 3 | 3 | 3 |
| Q08 | 3 | 3 | 3 | 0 | 0 | 1 |
| **Total** | **32** | **35** | **35** | **33** | **33** | **36** |

*Formularea despre asistența AI a fost revizuită pe 17 decembrie 2026; conținutul științific al raportului este neschimbat.*
