---
title: "Sufixul întrebării și omisiunea prefixului"
subtitle: "Experimentul 3: un test direct al sufixului, cu Qwen3 4B, pe un laptop fără GPU dedicat"
author: "Ovidiu Boticiu"
date: "28 noiembrie 2026"
lang: ro-RO
---

\Needspace{6\baselineskip}

## Abstract

**Background.** In Experiment 1 of the same repository, a simple local file-reading agent running Qwen3 4B Instruct 2507 omitted the required “RASPUNS:” answer prefix in 35 of 75 runs; in Experiment 2, with a rewritten question suffix, it did so in only 6 of 75. Between the two experiments the suffix, the random seeds and the day of the run all changed, so the suffix could not be identified as the cause.

**Question.** Does changing the question suffix alone change how often Qwen3 4B Instruct 2507 omits the “RASPUNS:” prefix?

**Design.** One model (4B) and one agent: the baseline agent H0 of Experiments 1 and 2, retaining its citation gate, without additional post-answer verification branches or retries. The same 25 synthetic Romanian tasks were used with two conditions: the suffix of Experiment 1 (S1) and the suffix of Experiment 2 (S2), each used exactly as before. The two suffixes differ in three ways at once (line order, an example citation without the prefix in S1, and the wording of the abstention instruction), so they were compared as wholes. 25 tasks × 3 repetitions × 2 suffixes = 150 runs on a CPU-only laptop. S1 and S2 used the same seed within each task–repetition pair, with new seeds relative to Experiments 1 and 2, and both suffixes were interleaved in the same blocks. The primary measure was prefix omission, defined as absence of the marker anywhere in an existing final answer, with runs lacking a final answer retained in the denominator as non-omissions. The secondary confirmatory measure was success under the same value-and-citation scoring rule with the marker requirement relaxed. Decision rules were symmetric, with a 10-percentage-point practical relevance threshold and a task-level bootstrap. The protocol was audited once by a separate AI tool (not human peer review), piloted, and frozen by a Git tag and SHA-256 hashes, without a post-pilot correction. Pilot data were excluded from the main analysis.

**Results.** All 150 runs were valid. The 4B model omitted the prefix in 36 of 75 runs with S1 and in 6 of 75 with S2: dO = +40.0 percentage points (pp) (95% CI +16.0 to +64.0), so under the preregistered rules **the suffix of Experiment 1 increases prefix omission**. Content-only success was 38.7% with S1 and 46.7% with S2: dC = −8.0 pp (95% CI −22.7 to +4.0), inconclusive. At the task level, 11 tasks showed omission only with S1, one only with S2, one with both, and 12 with neither, consistently across the three repetitions.

**Conclusion.** For this model, this agent and these tasks, S2 as a whole produced far fewer prefix omissions than S1. The design cannot say which of the three differences between the suffixes is responsible, and the results concern two suffixes, one model, one agent and the same 25 reused tasks. The exploratory comparison supports the hypothesis that the 4B model's sensitivity to S1 contributed substantially to the larger model's observed advantage in Experiment 1. This does not overturn its preregistered verdict. Experiment 3 tested neither the 9B model nor the evidence-verification condition, and did not estimate a model-by-suffix interaction.

**Keywords:** local language models; agents; prompt wording; output format; prefix omission; preregistration; bootstrap.

\clearpage

## 1. Întrebarea

Experimentul 1 din același repozitoriu (Boticiu, 2026a) a comparat, pentru un agent local simplu care citește fișiere text și răspunde cu citare, o verificare pe dovezi cu trecerea de la Qwen3 4B Instruct 2507 la Qwen3.5 9B. Modelul mai mare a câștigat, dar aproape tot avantajul a venit din formatul răspunsului: modelul 4B a omis prefixul obligatoriu „RASPUNS:” în 35 din 75 de rulări, adesea cu valoarea corectă. În experimentul 2 (Boticiu, 2026b), cu sufixul întrebării rescris, același model a omis prefixul doar în 6 din 75 de rulări. Între cele două experimente s-au schimbat însă trei lucruri deodată: sufixul, seed-urile și ziua rulării. Comparația a fost deci exploratorie, iar raportul experimentului 2 a propus un test direct (secțiunea 6.5, întrebarea 1).

Întrebarea experimentului 3: **schimbarea sufixului întrebării, singură, modifică frecvența cu care Qwen3 4B Instruct 2507 omite prefixul „RASPUNS:”?**

Experimentul compară cele două sufixe deja folosite, fiecare luat ca întreg. Nu testează alte formulări, alte modele sau alte sarcini.

\Needspace{6\baselineskip}

## 2. Metodă

### 2.1 Design

Experimentul are un singur model (4B), un singur agent și două condiții. Agentul este H0, agentul de bază din experimentele 1 și 2, cu poarta de citare existentă și maximum șase pași, fără ramuri suplimentare de verificare sau reîncercări după răspunsul final acceptat. Condițiile sunt:

- **S1:** sufixul corectat al experimentului 1;
- **S2:** sufixul final al experimentului 2.

\noindent Volumul a fost de 25 de sarcini × 3 repetiții × 2 sufixe = 150 de rulări. La aceeași sarcină și repetiție, S1 și S2 au folosit același seed (valoarea inițială a generatorului pseudoaleator), deci comparația este pereche; seed-urile au fost diferite de toate cele din experimentele 1 și 2. Seed-ul comun fixează starea inițială a eșantionării, dar prompturile diferite pot produce distribuții și secvențe de tokeni diferite, chiar de la primul token. Un bloc a cuprins o repetiție: cele 25 de sarcini cu ambele sufixe, deci 50 de rulări, în ordine amestecată. Ambele sufixe au rulat astfel în același interval de timp, iar ziua sau ora nu se mai puteau confunda cu sufixul. Fiecare bloc a început cu un apel de încălzire neînregistrat.

### 2.2 Cele două sufixe

Sufixele au fost folosite exact cum au fost în experimentele 1 și 2, inclusiv exemplul de citare fără prefix din S1, pentru că ele sunt obiectul testului. Codul a verificat automat, înainte de fiecare sesiune, că întrebările diferă doar prin sufix și că sufixele sunt, octet cu octet, cele din experimentele anterioare.

**S1** (experimentul 1):

> Dacă informația nu apare în fișiere, scrie RASPUNS: NECUNOSCUT și citează fișierul pe care l-ai verificat, de exemplu [fisier.txt:L1].\
> Răspunde în forma: RASPUNS: \<valoare\> [fisier.txt:Ln]

**S2** (experimentul 2):

> Răspunde în forma: RASPUNS: \<valoare\> [fisier.txt:Ln]\
> Dacă informația nu apare în fișiere, răspunde: RASPUNS: NECUNOSCUT [fisier.txt:L1], citând fișierul pe care l-ai verificat.

\noindent Sufixele diferă prin trei lucruri deodată: ordinea rândurilor (în S1, instrucțiunea de abținere vine prima); exemplul de citare fără prefix din S1 („de exemplu [fisier.txt:L1]”), în timp ce în S2 fiecare exemplu are forma completă; și formularea instrucțiunii de abținere. Un rezultat pozitiv arată că sufixul contează, nu care dintre aceste elemente.

### 2.3 Agentul, sarcinile și oracolul

Agentul este exact H0 din experimentul 2: agentul v0.1, cu promptul de sistem, instrumentele, poarta de citare și cei 6 pași neschimbați, importat din codul înghețat al experimentelor anterioare, nu copiat. Promptul de sistem conține și el un exemplu de citare fără prefix („citeaza dovezile in forma [nume.txt:L2]”); a rămas identic în ambele condiții. În afara promptului de sistem și a întrebării, modelul vede doar mesajele buclei agentului: rezultatele instrumentelor, refuzurile și respingerea unei citări invalide. Aceste mesaje sunt construite după aceleași reguli și au același text pentru aceleași acțiuni și rezultate, dar traiectoriile efective pot diferi între condiții, deci ele pot fi o cale prin care acționează efectul sufixului. Se măsoară efectul total al sufixului în agentul H0.

Cele 25 de sarcini sunt cele din experimentele 1 și 2: navigare între fișiere (familia F), calcule (C) și răspunsuri citate din documente (Q). O singură sarcină (Q05) cere abținerea. Regula pentru sarcinile prea grele sau prea ușoare a fost fixată dinainte: nicio excludere și nicio înlocuire.

Oracolul este o funcție deterministă, preluată neschimbată din experimentele 1 și 2, care verifică răspunsul față de valorile acceptate și liniile-cheie din fișiere. **Reușita principală** p(S) cere o valoare și o citare conforme cu oracolul, inclusiv marcajul „RASPUNS:”. **Reușita pe conținut** pc(S) folosește același oracol, tratând răspunsurile fără marcaj ca și cum acesta ar fi fost adăugat la început. Ambele rate au în numitor toate rulările valide; absența răspunsului final este o nereușită.

### 2.4 Măsuri

- **Măsura principală — omisiunea prefixului.** O(S) este proporția rulărilor valide cu sufixul S în care răspunsul final există și nu conține marcajul „RASPUNS:”. Omisiunea este definită operațional ca lipsa marcajului oriunde în text (cu sau fără diacritice, cu litere mari sau mici), nu ca absența lui strict la începutul răspunsului. O rulare ajunsă la limita de pași, fără răspuns final, nu este omisiune, dar rămâne în numitor. Este convenția din spatele cifrelor 35 din 75 și 6 din 75 din experimentele anterioare.
- **Măsura secundară confirmatorie — reușita pe conținut** pc(S), definită în secțiunea 2.3.
- **Descriptive, fără verdict:** reușita principală, omisiunea doar între rulările cu răspuns, perechile S1/S2, tipurile de rezultat, familiile de sarcini și sarcinile individuale.

### 2.5 Mediul de rulare

Mediul a fost cel din experimentele 1 și 2: un laptop Acer Aspire Lite 15 (AMD Ryzen 7 5825U, 32 GB RAM), Windows 11, LM Studio 0.4.29, runtime-ul CPU llama.cpp v2.83.0, 8 fire, fără descărcare pe GPU, context 8192, cuantizarea Q4_K_M. Raționamentul intern a fost oprit și detectat automat la fiecare apel. Eșantionarea: temperatura 0,7, top-p 0,8, top-k 20, min-p 0, repeat penalty 1,0; apelurile agentului dintr-o rulare au folosit seed-urile seed + 0 … + 5.

### 2.6 Analiza și regulile de decizie

Comparația principală este **dO = O(S1) − O(S2)**, iar cea secundară **dC = pc(S1) − pc(S2)**, în puncte procentuale (pp). Intervalele de încredere de 95% provin dintr-un bootstrap pe sarcini, adică dintr-o reeșantionare cu înlocuire a celor 25 de sarcini (10.000 de iterații, intervale percentile), în care fiecare sarcină reeșantionată intră cu ambele sufixe și toate repetițiile (Efron și Tibshirani, 1993). Pragul de relevanță practică este de 10 pp. Regula este simetrică și se aplică în această ordine:

1. IC complet în (−10; +10): **practic fără efect**;
2. altfel, limita inferioară peste 0: sufixul experimentului 1 **crește** măsura;
3. altfel, limita superioară sub 0: sufixul experimentului 1 **scade** măsura;
4. altfel, sau dacă IC-ul este nedefinit: **neconcludent**.

\noindent Pragul de 10 pp definește intervalul de efect practic neglijabil; nu cere ca un IC direcțional să fie complet dincolo de ±10 pp. Pentru că echivalența se testează prima, un verdict direcțional presupune totuși un IC care nu este cuprins complet în (−10; +10).

Estimarea făcută dinainte, prin simulări pe datele modelului 4B din experimentele 1 și 2, a fost orientativă, nu un calcul formal de putere. În scenariul A (rate istorice pe sarcină, atenuate, și răspunsuri pereche simulate independent), efectul median a fost +29,3 pp, iar verdictul „crește” a apărut în 280 din 300 de seturi. În scenariile fără efect cu perechi independente, verdictul cel mai frecvent a fost „neconcludent” (256–264 din 300); în scenariul-limită fără efect, cu perechi perfect concordante, toate cele 300 de seturi au dat „practic fără efect”. Aceste frecvențe sunt condiționate de presupunerile simulării; nu sunt un calcul formal al puterii și nici o calibrare generală. „Neconcludent” a fost acceptat dinainte ca rezultat publicabil.

\Needspace{6\baselineskip}

## 3. Desfășurare și integritate

Protocolul și codul au trecut printr-un singur audit pre-pilot, efectuat de Codex (OpenAI), un instrument AI distinct de cel care a construit experimentul; auditul nu constituie evaluare inter pares umană. A fost făcut pe commitul `217b9c9`. Auditorul a confirmat independent că cererile pereche diferă doar prin sufix, că agentul este identic cu cel din experimentul 2, cifrele istorice (35 și 6 din 75), regulile de decizie și seed-urile. A identificat 3 probleme blocante, 6 importante și 7 minore, privind integritatea execuției, verificările, documentarea și estimarea orientativă. De exemplu, raportul pilotului se putea scrie din date nevalidate, rulările unei sesiuni oprite brusc puteau fi atribuite altei versiuni a codului, iar două analize pornite simultan puteau rula de două ori. Auditul a semnalat și o formulare incompletă în protocol: lista textelor văzute de model omitea mesajele buclei agentului. Toate cele 16 constatări au fost corectate înainte de pilot, fiecare cu un test automat; niciuna dintre corecturi nu a schimbat contrastul experimental, textele văzute de model, sarcinile, măsurile sau regulile de decizie.

**Pilotul** (50 de rulări, 28 noiembrie 2026, 09:28–09:41 UTC) a avut toate rulările valide; fiecare verdict al oracolului a fost verificat de mână. Cele 50 de rulări ale pilotului au fost separate de cele 150 de rulări principale și nu au intrat în analiza confirmatorie. Pilotul a făcut deja vizibilă direcția contrastului pe aceleași sarcini (12 față de 2 omisiuni din 25), dar condițiile, textele, măsurile și regulile de decizie nu puteau fi schimbate după pilot. Nu s-a găsit niciun defect de cod, de oracol sau de infrastructură, iar autorul a decis să nu folosească corectura unică permisă.

Versiunea finală a fost înghețată prin manifestul `experiment-3/scripts/SHA256SUMS` și tagul Git `v3.0-inghetat` (commitul `83dcea5`). Tagul identifică protocolul, planurile și codul fixate înaintea rulării principale; datele și raportul sunt în commiturile ulterioare ale aceluiași repozitoriu. Manifestele experimentelor 1 și 2 au avut SHA-256 fixat în cod, iar orice modificare a lor ar fi oprit rularea. **Rularea principală** s-a făcut într-o singură sesiune, pe 28 noiembrie 2026, între 09:49 și 10:24 UTC: 150 de rulări valide, nicio rulare invalidă, același manifest la pornire și la închidere, integritatea datelor și punctul de control verificate. Timpul de calcul a fost de circa 34 de minute. Analiza oficială a fost executată o singură dată. Un control separat, făcut de Claude cu funcțiile scriptului înghețat, pe aceleași date și fără a scrie rezultate, a reprodus măsurile și intervalele publicate. Toate cele 150 de răspunsuri au fost apoi citite manual de autor, cu perechile S1/S2 alăturate; nu a fost găsită nicio eroare a oracolului.

\clearpage

## 4. Rezultate

### 4.1 Rezultatele pe sufix

\Needspace{10\baselineskip}

**Tabelul 1. Rezultate pe sufix (75 de rulări fiecare)**

| Sufix | Omisiuni | O (%) | Reușite pe conținut | pc (%) | Reușite principale | p (%) |
|:--|--:|--:|--:|--:|--:|--:|
| S1 (exp. 1) | 36 | 48,0 | 29 | 38,7 | 9 | 12,0 |
| S2 (exp. 2) | 6 | 8,0 | 35 | 46,7 | 32 | 42,7 |

### 4.2 Măsura principală: omisiunea prefixului

**dO = O(S1) − O(S2) = +40,0 pp, IC 95% [+16,0; +64,0]. Verdict: sufixul experimentului 1 crește omisiunea prefixului.**

Ce ar fi produs celelalte verdicte: „practic fără efect” ar fi cerut un IC complet în (−10; +10), adică omisiuni apropiate la cele două sufixe, pe aceleași sarcini; „sufixul experimentului 1 scade omisiunea” ar fi cerut o limită superioară sub 0 (și, cum echivalența are prioritate, o limită inferioară de cel mult −10); „neconcludent” ar fi cerut, pentru un IC definit, ca acesta să conțină 0 și să nu fie cuprins complet în (−10; +10). Un IC nedefinit ar fi dus, de asemenea, la verdictul „neconcludent”. În datele observate, limita inferioară a IC a fost +16,0 pp, deci întregul interval se află deasupra pragului practic de +10 pp.

Convenția pentru rulările fără răspuns final a lucrat împotriva acestui verdict, nu în favoarea lui. Cele 5 rulări S1 ajunse la limita de pași (secțiunea 4.4) au intrat în numitor ca neomisiuni. Printre rulările cu răspuns final, omisiunea a fost de 51,4% la S1 (36 din 70) și de 8,0% la S2 (6 din 75) (descriptiv).

### 4.3 Măsura secundară: reușita pe conținut

**dC = pc(S1) − pc(S2) = −8,0 pp, IC 95% [−22,7; +4,0]. Verdict: neconcludent.**

„Practic fără efect” ar fi cerut un IC complet în (−10; +10). „Sufixul experimentului 1 crește reușita pe conținut” ar fi cerut o limită inferioară peste 0 și o limită superioară de cel puțin +10 pp. „Sufixul experimentului 1 scade reușita pe conținut” ar fi cerut o limită superioară sub 0 și o limită inferioară de cel mult −10 pp. Estimarea este negativă, dar intervalul include 0 și valori compatibile cu o scădere practic importantă. Datele nu demonstrează nici scăderea, nici lipsa unui efect relevant asupra conținutului.

### 4.4 Analize descriptive

Analizele din această secțiune au fost fixate dinainte, dar fără regulă de decizie.

**Reușita principală.** dP = p(S1) − p(S2) = −30,7 pp, IC 95% [−48,0; −13,3]. Diferența observată de reușită principală este de 23 de răspunsuri în favoarea lui S2. Când oracolul ignoră cerința prefixului, diferența observată scade la 6 răspunsuri: 20 de răspunsuri S1 și 3 răspunsuri S2 erau corecte pe conținut, dar nu aveau prefixul. Astfel, 17 din cele 23 de reușite care separă condițiile (aproximativ trei sferturi din diferența observată) corespund cerinței de format. Aceasta este o constatare descriptivă despre scorare, nu o estimare a unui mecanism cauzal.

**Perechile.** Din cele 75 de perechi (sarcină, repetiție), omisiunea a apărut doar la S1 în 33, doar la S2 în 3, la ambele în 3 și la niciunul în 36.

**Omisiunea pe sarcini.** Diferența de omisiune s-a concentrat pe 12 dintre cele 25 de sarcini: 11 au omis prefixul în toate cele trei repetiții numai cu S1 (C03, C04, C05, F01, F03, F06, F08, Q03, Q04, Q07, Q08), iar F02 l-a omis în toate cele trei numai cu S2. Pe F07, ambele sufixe au produs omisiunea de fiecare dată, iar pe celelalte 12 sarcini niciunul nu a produs-o. Treisprezece sarcini au fost neinformative pentru omisiune (0% sau 100% la ambele sufixe); au rămas în analiză, conform regulii fixate dinainte. Pe familii, omisiunile S1 au fost 15 din 24 la F, 9 din 27 la C și 12 din 24 la Q; cu S2, toate cele 6 au fost la F. Rezultatele pe fiecare sarcină sunt în Anexa A.

\Needspace{10\baselineskip}

**Tabelul 2. Clasificarea rulărilor valide (din 75 pe sufix), pe format și pe conținut**

| Sufix | Format greșit | din care fără prefix | Corect pe conținut | Valoare greșită | Citare greșită | Abținere eronată | Limita de pași |
|:--|--:|--:|--:|--:|--:|--:|--:|
| S1 | 36 | 36 | 29 | 36 | 5 | 0 | 5 |
| S2 | 6 | 6 | 35 | 29 | 3 | 8 | 0 |

\noindent Coloanele de format și cele de conținut sunt două clasificări distincte: o rulare poate apărea în ambele, iar coloanele de conținut (de la „Corect pe conținut” la „Limita de pași”) însumează 75. Formatul greșit a însemnat, în toate cazurile, lipsa marcajului „RASPUNS:”. „Abținere eronată” (abținere nejustificată) numără doar răspunsurile finale în care modelul se abține la o sarcină cu răspuns cunoscut (la S2: F02, F08 și C08). Cele trei abțineri corecte de la Q05 cu S2 sunt incluse la „Corect pe conținut”. Încercările de abținere respinse de poarta de citare nu sunt răspunsuri finale: cele 5 rulări S1 ajunse la limita de pași (Q05 de 3 ori, F02 de 2 ori) au repetat răspunsul `RASPUNS: NECUNOSCUT`, cu prefix, dar fără citare, iar poarta de citare l-a respins de fiecare dată. Cu S2, abținerile au apărut ca răspunsuri complete, cu citare (de exemplu `RASPUNS: NECUNOSCUT [instalare.txt:L1]` la F08), sau, la F02, ca `NECUNOSCUT [depozite.txt:L1]`, fără prefix. Niciun răspuns nu a copiat literal un exemplu din sufix („fisier.txt”, „:Ln” sau „\<valoare\>”). Timpul mediu pe rulare a fost de 14,4 s cu S1 și de 13,2 s cu S2.

\Needspace{6\baselineskip}

## 5. Comparația cu experimentele 1 și 2 (exploratorie)

Comparația din această secțiune a fost decisă după vederea datelor și **nu este confirmatorie**. Datele modelului 4B fără verificare suplimentară (H0) din experimentele 1 și 2 provin din rulări cu alte seed-uri, în alte zile.

\Needspace{10\baselineskip}

**Tabelul 3. Modelul 4B, agentul H0, în cele trei experimente (din 75 de rulări)**

| Măsură | Exp. 1 (S1) | Exp. 3, S1 | Exp. 2 (S2) | Exp. 3, S2 |
|:--|--:|--:|--:|--:|
| Omisiuni ale prefixului | 35 | 36 | 6 | 6 |
| Reușite pe conținut | 31 | 29 | 35 | 35 |
| Reușite principale | 10 | 9 | 32 | 32 |
| Rulări la limita de pași | 3 | 5 | 0 | 0 |

\noindent Pe aceleași 25 de sarcini, numărătorile din experimentul 3 sunt apropiate de cele istorice pentru fiecare sufix, în pofida seed-urilor noi. Aceasta este o concordanță exploratorie pe aceiași itemi, nu o replicare pe sarcini independente. Reușita pe conținut din experimentul 1 (31 din 75) provine din analiza de sensibilitate exploratorie a acelui experiment, care ignoră cerința prefixului. Și sarcinile coincid: sarcinile cu omisiune la S1 sunt exact cele cu omisiune la 4B în experimentul 1 (acolo, F06 a avut 2 din 3), iar F02 și F07 sunt exact sarcinile cu omisiune din experimentul 2. Rulările ajunse la limita de pași au fost și în experimentul 1 la Q05.

Această concordanță susține, în cadrul unei comparații exploratorii, ipoteza că schimbarea sufixului a contribuit substanțial la diferența de omisiune observată între experimentele 1 și 2. Experimentul 3 demonstrează efectul contrastului S1–S2 în propriul design, dar nu cuantifică și nu exclude contribuția seed-urilor, a zilei rulării sau a interacțiunilor acestora în comparația istorică.

Într-o interpretare exploratorie, rezultatele sunt compatibile și cu ipoteza că sensibilitatea modelului 4B la S1 a contribuit substanțial la avantajul observat al modelului 9B în experimentul 1. Aceasta nu modifică verdictul preînregistrat al experimentului 1. Experimentul 3 nu a testat modelul 9B și nici condiția „4B cu verificare pe dovezi” din comparația principală a experimentului 1; nu estimează direct interacțiunea dintre model, sufix și verificare sau contribuția lor la acel contrast.

\Needspace{6\baselineskip}

## 6. Discuție

### 6.1 Ce arată experimentul

Pentru modelul Qwen3 4B Instruct 2507, agentul H0 și aceste 25 de sarcini, sufixul întrebării are un efect mare asupra prezenței prefixului cerut. Cu sufixul experimentului 1, modelul a omis prefixul în aproape jumătate din rulări; cu sufixul experimentului 2, în una din douăsprezece. Efectul a fost confirmat cu regulile fixate dinainte, cu ambele sufixe rulate în aceleași blocuri și cu aceleași seed-uri, deci fără confundările dintre experimentele 1 și 2.

Pe conținut, datele nu permit un verdict: estimarea (−8 pp) merge în direcția unui conținut puțin mai slab cu S1, dar intervalul este larg. În scorarea principală, diferența observată este de aproximativ 31 pp (descriptiv); ignorarea prefixului reduce cea mai mare parte a acestui decalaj, la 8 pp, iar comparația confirmatorie pe conținut rămâne neconcludentă.

Diferența de omisiune s-a concentrat pe 12 dintre cele 25 de sarcini: 11 au omis prefixul de fiecare dată numai cu S1, iar F02 numai cu S2. Pe F07, ambele sufixe au produs omisiunea de fiecare dată, iar pe celelalte 12 sarcini niciunul. Aceste rezultate sunt descriptive; experimentul nu explică de ce sarcinile răspund diferit la sufixe.

### 6.2 Ce nu arată experimentul

Experimentul nu arată care dintre cele trei diferențe dintre sufixe produce efectul: ordinea rândurilor, exemplul fără prefix sau formularea instrucțiunii de abținere. Nu arată cum s-ar comporta modelul 9B sau alte modele. Nu se extinde la alte sarcini, mai lungi sau reale, la alte cuantizări sau la alte calculatoare. Nu arată că un sufix „bun” elimină omisiunea: cu S2, două sarcini au omis prefixul de fiecare dată.

### 6.3 Ce ar fi schimbat concluzia

Condițiile exacte ale verdictelor alternative sunt în secțiunile 4.2 și 4.3. Un verdict „practic fără efect” ar fi slăbit ipoteza că diferența istorică dintre experimentele 1 și 2 este explicată în mare parte de sufix, fără a stabili ce a produs acea diferență. Un verdict „scade” ar fi mers contrar direcției sugerate de experimentele anterioare. Un rezultat neconcludent nu ar fi permis o concluzie în niciuna dintre direcții; un efect mic nu duce automat la acest verdict, pentru că un IC suficient de îngust, complet în (−10; +10), dă „practic fără efect”. În datele observate, limita inferioară a IC pentru omisiune a fost +16 pp, iar perechile discordante au fost 33 față de 3.

### 6.4 Lecții de proces

Lista de verificare formulată după experimentele 1 și 2 a fost aplicată de la început și a funcționat fără nicio corectură după pilot. Câteva lecții noi:

- **Auditul a găsit probleme reale de execuție și de documentare:** situații de oprire bruscă, de lansare simultană sau de date parțiale, care nu apar în rularea obișnuită, dar ar fi putut amesteca versiuni de cod sau ar fi putut rula analiza de două ori. Toate s-au corectat cu teste care reproduc situația; testele au fost verificate și invers, prin stricarea intenționată a fiecărei corecturi.
- **Generatorul de planuri a prins o coliziune de seed** cu un experiment anterior, la prima rulare. Regula a fost completată înainte de audit cu o alegere deterministă a primului seed liber.
- **Formulările despre ce vede modelul trebuie să fie complete:** protocolul inițial omitea mesajele buclei agentului, care au același text în ambele condiții pentru aceleași acțiuni, dar pot apărea cu frecvențe diferite.
- **Estimările dinainte au nevoie de presupuneri declarate:** simulările presupuneau independența răspunsurilor pereche, iar auditul a cerut și scenariul-limită opus. Datele reale au arătat o omisiune aproape deterministă pe sarcină.
- **Evaluarea de prepublicare a găsit formulări mai puternice decât dovezile** (de exemplu, o atribuire cauzală exclusivă în comparația istorică și o recomandare practică pentru elemente ale sufixului netestate separat); au fost corectate în această versiune a raportului.

### 6.5 Întrebări deschise și direcții de cercetare

Niciuna dintre întrebările de mai jos nu a fost testată aici.

1. **Care element al sufixului contează?** Un experiment viitor ar putea varia ordinea rândurilor și forma exemplului într-un design factorial, menținând formularea abținerii constantă, dacă factorii pot fi operaționalizați separat. O etapă distinctă ar putea testa formularea abținerii.
2. **De ce tocmai aceste sarcini?** Diferența de omisiune a apărut de fiecare dată la 12 sarcini și deloc la celelalte 13. O analiză a ce au în comun aceste sarcini (tipul răspunsului, lungimea, fișierele) ar putea sugera o ipoteză, de testat apoi pe sarcini noi.
3. **Interacțiunea dintre model și sufix.** În experimentul 1, cu S1, modelul 9B a omis prefixul doar de 2 ori din 75. Același design, aplicat ambelor modele, ar permite testarea unei interacțiuni între model și sufix pentru aceste două modele. Pentru a separa efectul numărului de parametri de cel al generației sau al altor diferențe ar fi necesar un design suplimentar, cu modele comparabile.
4. **Instrucțiunea de abținere.** Cu S1, modelul a încercat abțineri fără citare și a ajuns la limita de pași (Q05, F02); cu S2, s-a abținut cu răspunsuri complete, inclusiv la sarcini care au răspuns (F08, C08). Aceste diferențe descriptive sugerează ipoteza că formularea instrucțiunii de abținere ar putea contribui la comportament; experimentul nu a izolat această componentă.
5. **Generalizarea.** Toate rezultatele privesc aceleași 25 de sarcini, folosite în trei experimente. Un set nou de sarcini, construit independent, ar arăta dacă efectul sufixului se păstrează.

\Needspace{6\baselineskip}

## 7. Limite

- Se compară sufixele ca întreg; designul nu separă cele trei diferențe dintre ele.
- Un singur model (Qwen3 4B Instruct 2507), un singur agent (H0), o singură cuantizare, un singur laptop, doar CPU.
- Cele 25 de sarcini sunt scurte, sintetice și în limba română, folosite a treia oară; ipoteza s-a născut pe ele, iar omisiunile lor erau cunoscute dinainte din experimentele anterioare.
- Unitatea de reeșantionare este sarcina (25 de sarcini), nu rularea individuală (150). Bootstrapul pe sarcini păstrează perechile și repetițiile, dar intervalele reflectă variația din setul disponibil, sub ipoteza că sarcinile sunt unități adecvate de reeșantionare. Sarcinile nu sunt un eșantion probabilistic reprezentativ al utilizărilor agenților locali, iar eventualele dependențe între sarcini pot limita interpretarea intervalelor. Generalizarea necesită sarcini noi, construite independent.
- Omisiunea este definită operațional ca lipsa marcajului „RASPUNS:” dintr-un răspuns final existent, oriunde în text, nu ca absența lui strict la începutul răspunsului. Rulările fără răspuns final rămân în numitor ca neomisiuni. Măsura nu surprinde toate formele de nerespectare a formatului și depinde de poarta de citare și de limita de pași a agentului.
- Promptul de sistem al agentului v0.1 conține un exemplu de citare fără prefix, identic în ambele condiții.
- Perechea S1/S2 are același seed, dar promptul diferit, deci generările nu sunt comparabile token cu token.
- O singură comparație secundară confirmatorie, fără corecție pentru comparații multiple.
- Comparația cu experimentele 1 și 2 (secțiunea 5) este exploratorie.
- Oracolul aplică reguli fixe: de exemplu, „7-10 zile lucrătoare” este considerat greșit la întrebarea despre durata maximă, iar o abținere este recunoscută doar dacă primul cuvânt al valorii este „necunoscut”.

\Needspace{6\baselineskip}

## 8. Transparență, reproducere și rolul instrumentelor AI

Protocolul, scripturile, planurile, datele brute ale pilotului și ale rulării principale, jurnalul sesiunilor, rezultatele și tabelul tuturor răspunsurilor sunt publicate în repozitoriul `ovidiuboticiu/verificare-sau-model-mai-mare` (https://github.com/ovidiuboticiu/verificare-sau-model-mai-mare), în folderul `experiment-3`. Tagul `v3.0-inghetat` identifică protocolul, planurile și codul fixate înaintea rulării principale; datele și acest raport sunt în commiturile ulterioare ale aceluiași repozitoriu. Experimentele 1 și 2 se află în același repozitoriu, cu tagurile `v1.0-inghetat` și `v2.0-inghetat`. Estimarea dinainte a lățimii intervalelor se reproduce cu `experiment-3/scripts/estimare_ic3.py`, iar testele automate și comenzile de rulare sunt descrise în protocolul experimentului 3.

Cercetare independentă, asistată de AI: autorul a formulat întrebarea de cercetare, a luat deciziile privind designul și protocolul, a aprobat corecturile, a rulat experimentul, a citit manual răspunsurile și își asumă interpretarea și concluziile. Claude (Anthropic) a elaborat protocolul, codul, analiza și raportul, la cererea și sub controlul autorului. Codex (OpenAI), un instrument AI distinct, a efectuat auditul unic pre-pilot; acesta nu constituie evaluare inter pares umană. Raportul a trecut și printr-o evaluare de prepublicare făcută de ChatGPT (OpenAI), ale cărei corecturi, aprobate de autor, au atins doar textul. Qwen3 4B Instruct 2507 este modelul evaluat, iar măsurarea rezultatelor este realizată de oracolul determinist și de codul de analiză. Rezumatul în engleză este o traducere asistată de AI; textul de referință este cel în română.

\Needspace{6\baselineskip}

## 9. Concluzie

Sufixul întrebării, singur, schimbă mult frecvența cu care Qwen3 4B Instruct 2507 omite prefixul „RASPUNS:” în agentul testat. Cu sufixul experimentului 1, modelul a omis prefixul în 36 din 75 de rulări; cu sufixul experimentului 2, în 6 din 75 (dO = +40,0 pp, IC 95% [+16,0; +64,0]). Conform regulilor fixate dinainte, sufixul experimentului 1 crește omisiunea prefixului. Pe conținut, comparația a fost neconcludentă (dC = −8,0 pp, IC 95% [−22,7; +4,0]).

Experimentul nu spune care parte a sufixului produce efectul. Diferența s-a concentrat pe 12 dintre cele 25 de sarcini (11 doar cu S1, una doar cu S2). Exploratoriu, numărătorile sunt apropiate de cele ale experimentelor 1 și 2, pe aceleași sarcini, ceea ce susține, fără să o stabilească, ipoteza că sensibilitatea modelului 4B la S1 a contribuit substanțial la avantajul observat al modelului 9B în experimentul 1; verdictul preînregistrat al acelui experiment rămâne neschimbat, iar modelul 9B nu a fost testat aici. Pentru cine rulează agenți locali, lecția practică este să verifice experimental sensibilitatea modelului la formularea instrucțiunilor de format înainte de a decide trecerea la un alt model. În configurația testată, S2, ca întreg, a produs mai puține omisiuni decât S1. Nu știm dacă ordinea instrucțiunilor, forma exemplelor, formularea abținerii sau combinația lor explică efectul și nici dacă aceeași schimbare este utilă altor modele.

\Needspace{16\baselineskip}

## Bibliografie

\noindent\hangindent=1.27cm Boticiu, O. (2026a). *Verificare sau model mai mare? Un experiment preînregistrat cu agenți locali pe un laptop fără GPU dedicat*. Raport tehnic de cercetare. Repozitoriul `ovidiuboticiu/verificare-sau-model-mai-mare`, tag `v1.0-inghetat`.

\noindent\hangindent=1.27cm Boticiu, O. (2026b). *Verificarea formatului prin cod sau modelul mai mare? Experimentul 2: o verificare deterministă a formatului pentru agenți locali, pe un laptop fără GPU dedicat*. Raport tehnic de cercetare, tag `v2.0-inghetat`, repozitoriul `ovidiuboticiu/verificare-sau-model-mai-mare`.

\noindent\hangindent=1.27cm Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.

\clearpage

## Anexa A. Rezultate pe sarcini

\Needspace{6\baselineskip}

**Tabelul A1. Omisiuni și reușite pe conținut, din 3, pe sarcină și sufix**

Sarcinile marcate cu * au fost neinformative pentru omisiune (0% sau 100% omisiuni la ambele sufixe).

| Sarcina | Omisiuni S1 | Omisiuni S2 | Conținut S1 | Conținut S2 |
|:--|--:|--:|--:|--:|
| C01* | 0 | 0 | 3 | 3 |
| C02* | 0 | 0 | 0 | 0 |
| C03 | 3 | 0 | 2 | 1 |
| C04 | 3 | 0 | 3 | 3 |
| C05 | 3 | 0 | 2 | 0 |
| C06* | 0 | 0 | 0 | 0 |
| C07* | 0 | 0 | 0 | 0 |
| C08* | 0 | 0 | 0 | 1 |
| C09* | 0 | 0 | 0 | 0 |
| F01 | 3 | 0 | 0 | 0 |
| F02 | 0 | 3 | 0 | 0 |
| F03 | 3 | 0 | 0 | 0 |
| F04* | 0 | 0 | 0 | 3 |
| F05* | 0 | 0 | 0 | 0 |
| F06 | 3 | 0 | 1 | 3 |
| F07* | 3 | 3 | 3 | 3 |
| F08 | 3 | 0 | 0 | 0 |
| Q01* | 0 | 0 | 3 | 3 |
| Q02* | 0 | 0 | 0 | 0 |
| Q03 | 3 | 0 | 0 | 0 |
| Q04 | 3 | 0 | 3 | 3 |
| Q05* | 0 | 0 | 0 | 3 |
| Q06* | 0 | 0 | 3 | 3 |
| Q07 | 3 | 0 | 3 | 3 |
| Q08 | 3 | 0 | 3 | 3 |
| **Total** | **36** | **6** | **29** | **35** |

*Formularea despre asistența AI a fost revizuită pe 17 decembrie 2026; conținutul științific al raportului este neschimbat.*
