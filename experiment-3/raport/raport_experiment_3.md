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

**Design.** One model (4B), one agent (the plain agent of Experiments 1 and 2, without any verification), the same 25 synthetic Romanian tasks, and two conditions: the suffix of Experiment 1 (S1) and the suffix of Experiment 2 (S2), each used exactly as before. The two suffixes differ in three ways at once (line order, an example citation without the prefix in S1, and the wording of the abstention instruction), so they were compared as wholes. 25 tasks × 3 repetitions × 2 suffixes = 150 runs on a CPU-only laptop, with the same seed for S1 and S2 at each task and repetition, and both suffixes interleaved in the same blocks. The primary measure was prefix omission; content-only success was a preregistered secondary measure. Decision rules were symmetric (10-point threshold, task-level bootstrap). The protocol was audited once, piloted, and frozen by a Git tag and SHA-256 hashes, without a post-pilot correction.

**Results.** All 150 runs were valid. The 4B model omitted the prefix in 36 of 75 runs with S1 and in 6 of 75 with S2: dO = +40.0 percentage points (95% CI +16.0 to +64.0), so under the preregistered rules **the suffix of Experiment 1 increases prefix omission**. Content-only success was 38.7% with S1 and 46.7% with S2: dC = −8.0 points (95% CI −22.7 to +4.0), inconclusive. Omission was strongly task-specific: with S1, 12 tasks omitted the prefix in all three repetitions and the other 13 never did.

**Conclusion.** For this model and these tasks, the question suffix alone has a large effect on whether the required prefix appears. The design cannot say which of the three differences between the suffixes is responsible. In an exploratory comparison, the omission counts reproduce those of Experiments 1 and 2 almost exactly, on the same tasks, which supports the earlier hypothesis that the “larger model wins” verdict of Experiment 1 was driven largely by the suffix; that inference about Experiment 1 remains exploratory, because Experiment 3 tested the 4B model only.

**Keywords:** local language models; agents; prompt wording; output format; prefix omission; preregistration; bootstrap.

\clearpage

## 1. Întrebarea

Experimentul 1 din același repozitoriu (Boticiu, 2026a) a comparat, pentru un agent local simplu care citește fișiere text și răspunde cu citare, o verificare pe dovezi cu trecerea de la Qwen3 4B Instruct 2507 la Qwen3.5 9B. Modelul mai mare a câștigat, dar aproape tot avantajul a venit din formatul răspunsului: modelul 4B a omis prefixul obligatoriu „RASPUNS:” în 35 din 75 de rulări, adesea cu valoarea corectă. În experimentul 2 (Boticiu, 2026b), cu sufixul întrebării rescris, același model a omis prefixul doar în 6 din 75 de rulări. Între cele două experimente s-au schimbat însă trei lucruri deodată: sufixul, seed-urile și ziua rulării. Comparația a fost deci exploratorie, iar raportul experimentului 2 a propus un test direct (secțiunea 6.5, întrebarea 1).

Întrebarea experimentului 3: **schimbarea sufixului întrebării, singură, modifică frecvența cu care Qwen3 4B Instruct 2507 omite prefixul „RASPUNS:”?**

Experimentul compară cele două sufixe deja folosite, fiecare luat ca întreg. Nu testează alte formulări, alte modele sau alte sarcini.

\Needspace{6\baselineskip}

## 2. Metodă

### 2.1 Design

Experimentul are un singur model (4B), un singur agent (H0, agentul simplu din experimentele 1 și 2, fără nicio verificare) și două condiții:

- **S1:** sufixul corectat al experimentului 1;
- **S2:** sufixul final al experimentului 2.

\noindent Volumul a fost de 25 de sarcini × 3 repetiții × 2 sufixe = 150 de rulări. La aceeași sarcină și repetiție, S1 și S2 au folosit același seed (comparație pereche), iar seed-urile au fost diferite de toate cele din experimentele 1 și 2. Un bloc a cuprins o repetiție: cele 25 de sarcini cu ambele sufixe, deci 50 de rulări, în ordine amestecată. Ambele sufixe au rulat astfel în același interval de timp, iar ziua sau ora nu se mai puteau confunda cu sufixul. Seed-ul comun fixează doar punctul de plecare: cum promptul diferă, generările se despart de la primul token.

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

Agentul este exact H0 din experimentul 2: agentul v0.1, cu promptul de sistem, instrumentele, poarta de citare și cei 6 pași neschimbați, importat din codul înghețat al experimentelor anterioare, nu copiat. Promptul de sistem conține și el un exemplu de citare fără prefix („citeaza dovezile in forma [nume.txt:L2]”); a rămas identic în ambele condiții. În afara promptului de sistem și a întrebării, modelul vede doar mesajele buclei agentului (rezultatele instrumentelor, refuzurile, respingerea unei citări invalide), identice ca text în ambele condiții. Frecvența lor depinde însă de ce face modelul, deci ele pot fi o cale prin care acționează efectul sufixului.

Cele 25 de sarcini sunt cele din experimentele 1 și 2: navigare între fișiere (familia F), calcule (C) și răspunsuri citate din documente (Q). O singură sarcină (Q05) cere abținerea. Regula pentru sarcinile prea grele sau prea ușoare a fost fixată dinainte: nicio excludere și nicio înlocuire. Scorarea folosește oracolul experimentului 1 și funcțiile experimentului 2, neschimbate.

### 2.4 Măsuri

- **Măsura principală — omisiunea prefixului.** O(S) este proporția rulărilor valide cu sufixul S în care răspunsul final există și nu conține marcajul „RASPUNS:” (căutat oriunde în răspuns, cu sau fără diacritice, cu litere mari sau mici). O rulare ajunsă la limita de pași, fără răspuns final, nu este omisiune, dar rămâne în numitor. Este convenția din spatele cifrelor 35 din 75 și 6 din 75 din experimentele anterioare.
- **Măsura secundară confirmatorie — reușita pe conținut.** pc(S) este proporția răspunsurilor corecte cu oracolul care ignoră prefixul.
- **Descriptive, fără verdict:** reușita principală, omisiunea doar între rulările cu răspuns, perechile S1/S2, tipurile de eșec, familiile de sarcini și sarcinile individuale.

### 2.5 Mediul de rulare

Mediul a fost cel din experimentele 1 și 2: un laptop Acer Aspire Lite 15 (AMD Ryzen 7 5825U, 32 GB RAM), Windows 11, LM Studio 0.4.29, runtime-ul CPU llama.cpp v2.83.0, 8 fire, fără descărcare pe GPU, context 8192, cuantizarea Q4_K_M. Raționamentul intern a fost oprit și detectat automat la fiecare apel. Eșantionarea: temperatura 0,7, top-p 0,8, top-k 20.

### 2.6 Analiza și regulile de decizie

Comparația principală este **dO = O(S1) − O(S2)**, iar cea secundară **dC = pc(S1) − pc(S2)**, în puncte procentuale. Intervalele de încredere de 95% provin dintr-un bootstrap pe sarcini (10.000 de iterații, intervale percentilice), în care fiecare sarcină reeșantionată intră cu ambele sufixe și toate repetițiile (Efron și Tibshirani, 1993). Pragul de relevanță practică este de 10 puncte procentuale. Regula este simetrică și se aplică în această ordine: IC complet în (−10; +10) înseamnă „practic fără efect”; altfel, limita inferioară peste 0 înseamnă că sufixul experimentului 1 crește măsura; altfel, limita superioară sub 0 înseamnă că o scade; altfel, rezultatul este neconcludent.

Estimarea făcută dinainte, prin simulări pe datele modelului 4B din experimentele 1 și 2, a fost orientativă, nu un calcul formal de putere. În scenariul în care efectul este cel dintre experimente (cu ratele pe sarcină atenuate, deci un efect median de +29 pp), verdictul „crește” a apărut în 280 din 300 de seturi simulate. Fără efect, verdictul cel mai frecvent a fost „neconcludent”, iar accesibilitatea verdictului „practic fără efect” depindea de cât de concordante sunt perechile S1/S2, necunoscut dinainte. „Neconcludent” a fost acceptat dinainte ca rezultat publicabil.

\Needspace{6\baselineskip}

## 3. Desfășurare și integritate

Protocolul și codul au trecut printr-un singur audit extern (Codex), pe commitul `217b9c9`. Auditorul a confirmat independent că cererile pereche diferă doar prin sufix, că agentul este identic cu cel din experimentul 2, cifrele istorice (35 și 6 din 75), regulile de decizie și seed-urile. A găsit 3 probleme blocante, 6 importante și 7 minore, toate de proces, nu de contrast experimental: de exemplu, raportul pilotului se putea scrie din date nevalidate, rulările unei sesiuni oprite brusc puteau fi atribuite altei versiuni a codului, iar două analize pornite simultan puteau rula de două ori. Auditul a semnalat și o formulare greșită în protocol: lista textelor văzute de model omitea mesajele buclei agentului. Toate cele 16 constatări au fost corectate înainte de pilot, fiecare cu un test automat; niciuna nu a atins un text văzut de model, sarcinile, măsurile sau regulile de decizie.

**Pilotul** (50 de rulări, 28 noiembrie 2026, 09:28–09:41 UTC) a avut toate rulările valide; fiecare verdict al oracolului a fost verificat de mână. Nu s-a găsit niciun defect de cod, de oracol sau de infrastructură, iar autorul a decis să nu folosească corectura unică permisă. Corectura nu ar fi putut atinge oricum sufixele sau promptul de sistem, pentru că acestea sunt obiectul testului.

Versiunea finală a fost înghețată prin manifestul `experiment-3/scripts/SHA256SUMS` și tagul Git `v3.0-inghetat` (commitul `83dcea5`). Manifestele experimentelor 1 și 2 au avut SHA-256 fixat în cod, iar orice modificare a lor ar fi oprit rularea. **Rularea principală** s-a făcut într-o singură sesiune, pe 28 noiembrie 2026, între 09:49 și 10:24 UTC: 150 de rulări valide, nicio rulare invalidă, același manifest la pornire și la închidere, integritatea datelor și punctul de control verificate. Timpul de calcul a fost de circa 34 de minute. Analiza a fost rulată o singură dată, iar un recalcul independent al măsurilor și al intervalelor a dat aceleași valori. Toate cele 150 de răspunsuri au fost apoi citite manual, cu perechile S1/S2 alăturate; nu a fost găsită nicio eroare a oracolului.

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

Ce ar fi produs celelalte verdicte: „practic fără efect” ar fi cerut un IC complet în (−10; +10), adică omisiuni apropiate la cele două sufixe, pe aceleași sarcini; „sufixul experimentului 1 scade omisiunea” ar fi cerut o limită superioară sub 0 (și, cum echivalența are prioritate, o limită inferioară de cel mult −10); „neconcludent” ar fi cerut un IC care conține 0. Limita inferioară a ieșit la +16,0.

Convenția pentru rulările fără răspuns final a lucrat împotriva acestui verdict, nu în favoarea lui. Cele 5 rulări S1 ajunse la limita de pași (secțiunea 4.4) au intrat în numitor ca neomisiuni. Printre rulările cu răspuns final, omisiunea a fost de 51,4% la S1 (36 din 70) și de 8,0% la S2 (6 din 75) (descriptiv).

### 4.3 Măsura secundară: reușita pe conținut

**dC = pc(S1) − pc(S2) = −8,0 pp, IC 95% [−22,7; +4,0]. Verdict: neconcludent.**

„Practic fără efect” ar fi cerut un IC complet în (−10; +10); „sufixul experimentului 1 scade reușita pe conținut” ar fi cerut o limită superioară sub 0 (și o limită inferioară de cel mult −10). Estimarea este negativă, dar datele sunt compatibile atât cu un efect mic în oricare direcție, cât și cu o scădere practic importantă.

### 4.4 Analize descriptive

Analizele din această secțiune au fost fixate dinainte, dar fără regulă de decizie.

**Reușita principală.** dP = p(S1) − p(S2) = −30,7 pp, IC 95% [−48,0; −13,3]. Diferența vine aproape în întregime din format: cu S1, multe răspunsuri cu valoarea corectă nu aveau prefixul și au fost eșecuri în scorarea principală.

**Perechile.** Din cele 75 de perechi (sarcină, repetiție), omisiunea a apărut doar la S1 în 33, doar la S2 în 3, la ambele în 3 și la niciunul în 36.

**Omisiunea ține de sarcină.** Cu S1, 12 sarcini au omis prefixul în toate cele 3 repetiții (C03, C04, C05, F01, F03, F06, F07, F08, Q03, Q04, Q07, Q08), iar celelalte 13 niciodată. Cu S2, doar două sarcini au omis prefixul, tot de fiecare dată: F02 și F07. Treisprezece sarcini au fost neinformative pentru omisiune (0% sau 100% la ambele sufixe); au rămas în analiză, conform regulii fixate dinainte. Pe familii, omisiunile S1 au fost 15 din 24 la F, 9 din 27 la C și 12 din 24 la Q; cu S2, toate cele 6 au fost la F. Rezultatele pe fiecare sarcină sunt în Anexa A.

\Needspace{10\baselineskip}

**Tabelul 2. Tipurile de rezultat ale răspunsurilor finale (din 75)**

| Sufix | Format greșit | din care fără prefix | Corect pe conținut | Valoare greșită | Citare greșită | Abținere | Limita de pași |
|:--|--:|--:|--:|--:|--:|--:|--:|
| S1 | 36 | 36 | 29 | 36 | 5 | 0 | 5 |
| S2 | 6 | 6 | 35 | 29 | 3 | 8 | 0 |

\noindent Formatul greșit a însemnat, în toate cazurile, lipsa marcajului „RASPUNS:”. Cele 5 rulări S1 ajunse la limita de pași (Q05 de 3 ori, F02 de 2 ori) au repetat răspunsul `RASPUNS: NECUNOSCUT`, cu prefix, dar fără citare, iar poarta de citare l-a respins de fiecare dată. Cu S2, abținerile au apărut ca răspunsuri complete, cu citare (de exemplu `RASPUNS: NECUNOSCUT [instalare.txt:L1]` la F08), sau, la F02, ca `NECUNOSCUT [depozite.txt:L1]`, fără prefix. Niciun răspuns nu a copiat literal un exemplu din sufix („fisier.txt”, „:Ln” sau „\<valoare\>”). Timpul mediu pe rulare a fost de 14,4 s cu S1 și de 13,2 s cu S2.

\Needspace{6\baselineskip}

## 5. Comparația cu experimentele 1 și 2 (exploratorie)

Comparația din această secțiune a fost decisă după vederea datelor și **nu este confirmatorie**. Datele modelului 4B fără verificare (H0) din experimentele 1 și 2 provin din rulări cu alte seed-uri, în alte zile.

\Needspace{10\baselineskip}

**Tabelul 3. Modelul 4B fără verificare, în cele trei experimente (din 75 de rulări)**

| Măsură | Exp. 1 (S1) | Exp. 3, S1 | Exp. 2 (S2) | Exp. 3, S2 |
|:--|--:|--:|--:|--:|
| Omisiuni ale prefixului | 35 | 36 | 6 | 6 |
| Reușite pe conținut | 31 | 29 | 35 | 35 |
| Reușite principale | 10 | 9 | 32 | 32 |
| Rulări la limita de pași | 3 | 5 | 0 | 0 |

\noindent Cifrele experimentului 3 reproduc aproape exact pe cele ale experimentelor anterioare, la fiecare sufix. Și sarcinile coincid: cele 12 sarcini cu omisiune la S1 sunt exact cele 12 sarcini cu omisiune la 4B din experimentul 1, iar F02 și F07 sunt exact sarcinile cu omisiune din experimentul 2. Rulările ajunse la limita de pași au fost și în experimentul 1 la Q05. Aceasta susține ipoteza formulată după experimentul 2: diferența de omisiune dintre cele două experimente a venit din sufix, nu din seed-uri sau din ziua rulării.

Pentru experimentul 1, consecința plauzibilă este că verdictul „modelul mai mare câștigă” a venit în mare parte din interacțiunea dintre sufix și modelul 4B: modelul 9B a omis prefixul doar de 2 ori din 75 cu același sufix, iar în experimentul 2, cu sufixul nou, cele două modele au avut rate de reușită observate apropiate. Inferența rămâne exploratorie: experimentul 3 nu a rulat modelul 9B, deci nu a testat cum reacționează acesta la cele două sufixe.

\Needspace{6\baselineskip}

## 6. Discuție

### 6.1 Ce arată experimentul

Pentru modelul Qwen3 4B Instruct 2507 și aceste 25 de sarcini, sufixul întrebării are un efect mare asupra prezenței prefixului cerut. Cu sufixul experimentului 1, modelul a omis prefixul în aproape jumătate din rulări; cu sufixul experimentului 2, în una din douăsprezece. Efectul a fost confirmat cu regulile fixate dinainte, cu ambele sufixe rulate în aceleași blocuri și cu aceleași seed-uri, deci fără confundările dintre experimentele 1 și 2.

Pe conținut, datele nu permit un verdict: estimarea (−8 pp) merge în direcția unui conținut puțin mai slab cu S1, dar intervalul este larg. În scorarea principală, care cere și prefixul, diferența este mare (−31 pp, descriptiv), aproape în întregime din format.

Efectul este concentrat pe anumite sarcini, nu răspândit uniform: aceleași 12 sarcini au omis prefixul de fiecare dată cu S1, iar celelalte niciodată. Experimentul nu explică de ce tocmai acestea.

### 6.2 Ce nu arată experimentul

Experimentul nu arată care dintre cele trei diferențe dintre sufixe produce efectul: ordinea rândurilor, exemplul fără prefix sau formularea instrucțiunii de abținere. Nu arată cum s-ar comporta modelul 9B sau alte modele. Nu se extinde la alte sarcini, mai lungi sau reale, la alte cuantizări sau la alte calculatoare. Nu arată că un sufix „bun” elimină omisiunea: cu S2, două sarcini au omis prefixul de fiecare dată.

### 6.3 Ce ar fi schimbat concluzia

Verdictul „practic fără efect” ar fi cerut omisiuni apropiate la cele două sufixe, pe aceleași sarcini; ar fi însemnat că diferența dintre experimentele 1 și 2 a venit din altceva decât sufix. Verdictul opus, „scade”, ar fi cerut ca S1 să producă mai puține omisiuni decât S2. Un rezultat neconcludent ar fi apărut dacă efectul ar fi fost mic sau răspândit pe puține sarcini. Datele au mers clar în direcția „crește”: limita inferioară a IC a fost +16 pp, iar perechile discordante au fost 33 față de 3.

### 6.4 Lecții de proces

Lista de verificare formulată după experimentele 1 și 2 a fost aplicată de la început și a funcționat fără nicio corectură după pilot. Câteva lecții noi:

- **Auditul a găsit probleme de proces reale:** situații de oprire bruscă, de lansare simultană sau de date parțiale, care nu apar în rularea obișnuită, dar ar fi putut amesteca versiuni de cod sau ar fi putut rula analiza de două ori. Toate s-au corectat cu teste care reproduc situația; testele au fost verificate și invers, prin stricarea intenționată a fiecărei corecturi.
- **Generatorul de planuri a prins o coliziune de seed** cu un experiment anterior, la prima rulare. Regula a fost completată înainte de audit cu o alegere deterministă a primului seed liber.
- **Formulările despre ce vede modelul trebuie să fie complete:** protocolul inițial omitea mesajele buclei agentului, care sunt aceleași ca text în ambele condiții, dar apar cu frecvențe diferite.
- **Estimările dinainte au nevoie de presupuneri declarate:** simulările presupuneau independența răspunsurilor pereche, iar auditul a cerut și scenariul-limită opus. Datele reale au arătat o omisiune aproape deterministă pe sarcină.

### 6.5 Întrebări deschise și direcții de cercetare

Niciuna dintre întrebările de mai jos nu a fost testată aici.

1. **Care element al sufixului contează?** Un design factorial mic (ordinea rândurilor × exemplul fără prefix), pe același model și pe aceleași sarcini, ar putea separa cele două elemente principale.
2. **De ce tocmai aceste sarcini?** Omisiunea a apărut de fiecare dată la 12 sarcini și niciodată la celelalte 13. O analiză a ce au în comun aceste sarcini (tipul răspunsului, lungimea, fișierele) ar putea sugera o ipoteză, de testat apoi pe sarcini noi.
3. **Modelul 9B reacționează la fel?** În experimentul 1, cu S1, modelul 9B a omis prefixul doar de 2 ori din 75. Același design, cu ambele modele, ar arăta dacă sensibilitatea la sufix ține de mărimea sau de generația modelului.
4. **Instrucțiunea de abținere.** Cu S1, modelul a încercat abțineri fără citare și a ajuns la limita de pași (Q05, F02); cu S2, s-a abținut cu răspunsuri complete, inclusiv la sarcini care au răspuns (F08, C08). Formularea instrucțiunii de abținere pare să schimbe și ce face modelul când nu găsește informația.
5. **Generalizarea.** Toate rezultatele privesc aceleași 25 de sarcini, folosite în trei experimente. Un set nou de sarcini, construit independent, ar arăta dacă efectul sufixului se păstrează.

\Needspace{6\baselineskip}

## 7. Limite

- Se compară sufixele ca întreg; designul nu separă cele trei diferențe dintre ele.
- Un singur model (Qwen3 4B Instruct 2507), o singură cuantizare, un singur laptop, doar CPU.
- Cele 25 de sarcini sunt scurte, sintetice și în limba română, folosite a treia oară; ipoteza s-a născut pe ele, iar omisiunile lor erau cunoscute dinainte din experimentele anterioare.
- Promptul de sistem al agentului v0.1 conține un exemplu de citare fără prefix, identic în ambele condiții.
- Perechea S1/S2 are același seed, dar promptul diferit, deci generările nu sunt comparabile token cu token.
- O singură comparație secundară confirmatorie, fără corecție pentru comparații multiple.
- Comparația cu experimentele 1 și 2 (secțiunea 5) este exploratorie.
- Oracolul aplică reguli fixe: de exemplu, „7-10 zile lucrătoare” este considerat greșit la întrebarea despre durata maximă, iar o abținere este recunoscută doar dacă primul cuvânt al valorii este „necunoscut”.

\Needspace{6\baselineskip}

## 8. Transparență, reproducere și rolul instrumentelor AI

Protocolul, scripturile, planurile, datele brute ale pilotului și ale rulării principale, jurnalul sesiunilor, rezultatele și tabelul tuturor răspunsurilor sunt publicate în repozitoriul `ovidiuboticiu/verificare-sau-model-mai-mare` (https://github.com/ovidiuboticiu/verificare-sau-model-mai-mare), în folderul `experiment-3`; versiunea înghețată are tagul `v3.0-inghetat`. Experimentele 1 și 2 se află în același repozitoriu, cu tagurile `v1.0-inghetat` și `v2.0-inghetat`. Estimarea dinainte a lățimii intervalelor se reproduce cu `experiment-3/scripts/estimare_ic3.py`, iar testele automate și comenzile de rulare sunt descrise în protocolul experimentului 3.

Cercetarea a fost realizată cu AI, nu de AI. Întrebarea de cercetare, deciziile asupra designului și a protocolului, aprobarea corecturilor, rularea experimentului, citirea manuală a răspunsurilor și interpretarea rezultatelor aparțin autorului. Claude (Anthropic) a asistat la redactarea protocolului, a codului, a analizei și a acestui raport, la cererea și sub controlul autorului. Codex (OpenAI) a efectuat auditul pre-execuție. Modelul testat este un instrument de măsurare, nu un autor. Rezumatul în engleză este o traducere asistată de AI; textul de referință este cel în română.

\Needspace{6\baselineskip}

## 9. Concluzie

Sufixul întrebării, singur, schimbă mult frecvența cu care Qwen3 4B Instruct 2507 omite prefixul „RASPUNS:”. Cu sufixul experimentului 1, modelul a omis prefixul în 36 din 75 de rulări; cu sufixul experimentului 2, în 6 din 75 (dO = +40,0 pp, IC 95% [+16,0; +64,0]). Conform regulilor fixate dinainte, sufixul experimentului 1 crește omisiunea prefixului. Pe conținut, comparația a fost neconcludentă (dC = −8,0 pp, IC 95% [−22,7; +4,0]).

Experimentul nu spune care parte a sufixului produce efectul, iar efectul s-a concentrat pe 12 dintre cele 25 de sarcini. Exploratoriu, rezultatele reproduc aproape exact cifrele experimentelor 1 și 2, pe aceleași sarcini, ceea ce face plauzibil că avantajul aparent al modelului mai mare în experimentul 1 a venit în mare parte din formularea sufixului; pentru modelul 9B, ipoteza nu a fost testată. Pentru cine rulează agenți locali, lecția practică este concretă: înainte de a schimba modelul, merită verificat dacă instrucțiunile de format sunt formulate clar, cu cerința de format prima și cu fiecare exemplu exact în forma cerută.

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
