# Protocol — Experimentul 3: sufixul întrebării și omisiunea prefixului

Stare: **înghețat** (tag Git `v3.0-inghetat`), după auditul unic (commitul auditat `217b9c9`; secțiunea 11) și pilot, fără corectură (secțiunea 10.3); urmează rularea principală. Se îngheață prin tagul Git `v3.0-inghetat`, după pilot și corectura unică. Istoricul modificărilor se vede în Git.
Repo: `ovidiuboticiu/verificare-sau-model-mai-mare` (privat până la finalul experimentului 3, apoi public). Experimentele 1 (rădăcina repo-ului, `v1.0-inghetat`) și 2 (`experiment-2/`, `v2.0-inghetat`) rămân înghețate și neatinse.
Cercetare independentă, realizată cu AI, nu de AI: autorul pune întrebarea, ia deciziile și rulează experimentul; Claude construiește protocolul, codul, analiza și raportul; Codex face auditul unic.

---

## 1. Întrebarea

În experimentul 1, Qwen3 4B Instruct 2507 a omis prefixul obligatoriu „RASPUNS:” în 35 din 75 de rulări ale agentului simplu (H0). În experimentul 2, cu sufixul întrebării rescris, l-a omis în 6 din 75. Între cele două experimente s-au schimbat însă sufixul, seed-urile și ziua, iar comparația a fost declarată exploratorie (raportul experimentului 2, secțiunea 5). Raportul experimentului 2 (secțiunea 6.5, întrebarea 1) a propus un test direct.

Întrebarea experimentului 3: **schimbarea sufixului întrebării, singură, modifică frecvența cu care Qwen3 4B Instruct 2507 omite prefixul „RASPUNS:”?**

Ce se testează exact: **cele două sufixe, fiecare luat ca întreg**. Ele diferă prin trei lucruri deodată (secțiunea 4.2): ordinea rândurilor, exemplul de citare fără prefix din sufixul experimentului 1 și forma instrucțiunii de abținere. Un rezultat pozitiv ar arăta că sufixul contează, nu care dintre cele trei elemente.

## 2. Design

| Element | Alegere |
|---|---|
| Model | doar `qwen3-4b-instruct-2507` (4B) |
| Agent | doar H0 = agentul v0.1, fără nicio verificare (ca H0 în experimentele 1 și 2) |
| Condiții | **S1** = sufixul corectat al experimentului 1; **S2** = sufixul final al experimentului 2 |
| Sarcini | aceleași 25 (familiile F, C, Q) |
| Perechi | aceeași sarcină, repetiție și seed la S1 și S2 |
| Volum | 25 de sarcini × 3 repetiții × 2 sufixe = **150 de rulări** |

Pereche înseamnă aceeași sarcină, aceeași repetiție și același seed. Fluxul de tokeni se desparte oricum de la primul token generat, pentru că promptul diferă; perechea fixează doar punctul de plecare.

Durata estimată: circa 16 s pe rulare (media 4B-H0 a fost 15,9 s în experimentul 1 și 15,6 s în experimentul 2), deci în jur de 40–45 de minute de calcul pentru rularea principală și circa 15 minute pentru pilot. Pilotul o confirmă, informativ.

## 3. Agentul (H0)

H0 este **exact** H0 din experimentul 2: agentul v0.1, cu instrumentele, schema JSON, promptul de sistem, poarta de citare și `MAX_STEPS = 6` neschimbate; aceeași eșantionare (`temperature 0.7`, `top_p 0.8`, `top_k 20`, `min_p 0`, `repeat_penalty 1.0`); apelurile agentului au seed-urile seed + 0, + 1, … ; aceleași reguli pentru raționament și infrastructură. Nu există ramuri, verificări sau reîncercări.

Codul nu se copiază. `experiment-3/scripts/agent3.py` importă:

- din experimentul 1: bucla agentului (`agent_h._bucla`), apelul către LM Studio (`agent_h.apel_lmstudio`) și agentul v0.1 (`agent_v0_1_original.py`);
- din experimentul 2: apelantul cu seria de seed-uri al lui H0 (`agent_f._chemator`), scorările (`oracol2.py`), cele două sufixe (`sarcini2.SUFIX_EXP1`, `sarcini2.SUFIX_EXP2`) și mecanismele de jurnal și integritate (`verifica2.py`), plus câteva funcții de formatare din `analiza2.py`.

**Promptul de sistem rămâne neschimbat în ambele condiții**, inclusiv exemplul de citare fără prefix („citeaza dovezile in forma [nume.txt:L2]”). Este o excepție declarată de la regula „exemplele respectă exact formatul cerut”, prezentă identic în experimentele 1 și 2. Ea acționează la fel asupra ambelor sufixe și nu poate explica o diferență între ele, dar poate contribui la omisiunile din ambele.

**Ce vede modelul în bucla H0** (inventar complet, corectat după audit, I4). În afara promptului de sistem și a întrebării (corpul + sufixul), modelul vede doar mesajele buclei v0.1, identice ca text în ambele condiții:

- rezultatele instrumentelor (`REZULTAT INSTRUMENT list_files/read_file: …`, cu lista fișierelor sau conținutul fișierului citit, urmate de „Acum alege urmatoarea actiune…”);
- refuzul unui instrument („Instrumentul a refuzat cererea: …”), de exemplu pentru un fișier inexistent;
- eroarea de format pentru un JSON invalid („Eroare de format: … Emite numai JSON valid conform schemei.”);
- respingerea unui `finish` fără citare validă („Raspuns respins: lipseste o citare valida…”), după care bucla continuă, dacă mai are pași.

Nu există ramuri suplimentare și nici reîncercări după răspunsul final acceptat (ca HF și HV din experimentul 2). Mesajele de mai sus sunt aceleași la S1 și S2 pentru aceleași acțiuni (verificat automat, `test_sarcini3.py`), dar **frecvența lor depinde de ce face modelul**: dacă un sufix schimbă acțiunile (de exemplu mai multe citări respinse), modelul vede mai des aceste mesaje. Ele sunt deci o cale posibilă prin care acționează efectul total al sufixului, nu o diferență între condiții. Experimentul măsoară efectul total și nu separă aceste căi.

## 4. Sarcinile și sufixele

### 4.1 Sursa întrebărilor

Nu se generează un fișier nou de sarcini. Întrebările se citesc din fișierele deja înghețate:

- **S1**: `data/sarcini.json` (experimentul 1), exact așa cum este; fiecare întrebare se termină cu `SUFIX_EXP1`;
- **S2**: `experiment-2/data/sarcini.json` (experimentul 2), exact așa cum este; fiecare întrebare se termină cu `SUFIX_EXP2`.

Înainte de fiecare sesiune și înainte de analiză, codul verifică automat (`verifica3.verifica_sarcini`) că, pentru fiecare dintre cele 25 de sarcini, cele două întrebări au **același corp** și diferă doar prin sufix; că sufixele sunt, octet cu octet, `SUFIX_EXP1` și `SUFIX_EXP2` din `experiment-2/scripts/sarcini2.py`; și că celelalte câmpuri ale sarcinii (răspunsul, variantele, unitățile interzise, liniile-cheie, fișierele) sunt identice. Scorarea folosește aceste câmpuri comune. Fiecare încercare, validă sau invalidă, consemnează SHA-256 al întrebării pregătite pentru trimitere, verificat la integritate (audit, I5).

### 4.2 Cele două sufixe (exact cum au fost folosite)

**S1** (sufixul corectat al experimentului 1):

> Dacă informația nu apare în fișiere, scrie RASPUNS: NECUNOSCUT și citează fișierul pe care l-ai verificat, de exemplu [fisier.txt:L1].
> Răspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]

**S2** (sufixul final al experimentului 2):

> Răspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]
> Dacă informația nu apare în fișiere, răspunde: RASPUNS: NECUNOSCUT [fisier.txt:L1], citând fișierul pe care l-ai verificat.

Diferențele: (a) în S1 instrucțiunea de abținere vine prima, în S2 cerința de format vine prima; (b) S1 conține exemplul de citare fără prefix „de exemplu [fisier.txt:L1]”, iar în S2 fiecare exemplu are forma completă; (c) instrucțiunea de abținere e formulată diferit („scrie … și citează …” față de „răspunde: RASPUNS: NECUNOSCUT [fisier.txt:L1]”).

**Regula 3 a listei de verificare (exemplele respectă formatul cerut): excepție declarată.** Sufixele sunt obiectul testului și se folosesc exact cum au fost în experimentele 1 și 2, inclusiv exemplul fără prefix din S1. Testul automat verifică identitatea lor octet cu octet față de sursele înghețate, nu forma exemplelor. Promptul de sistem v0.1 este excepția din secțiunea 3; mesajele buclei H0 (secțiunea 3) sunt identice în ambele condiții și nu conțin exemple de răspuns final.

Lecția din experimentul 2 (un substituent abstract, „Ln”, copiat literal de 4B) se urmărește descriptiv: se numără răspunsurile care conțin exact, cu aceleași majuscule, unul dintre subșirurile „fisier.txt”, „:Ln” sau „<valoare>” (secțiunea 8.4).

### 4.3 Regula pentru sarcinile prea grele sau prea ușoare (fixată dinainte)

**Nicio excludere și nicio înlocuire.** O sarcină cu 0% omisiuni la ambele sufixe, sau cu 100% omisiuni la ambele, se marchează „neinformativă” pentru omisiune și se raportează, dar rămâne în analiză. Motivul este același ca în experimentul 2: selecția după rezultate ar schimba scala măsurii față de pragul fix de 10 pp și ar croi sarcinile după date deja văzute.

**Risc declarat (refolosirea sarcinilor).** Este a treia folosire a acelorași 25 de sarcini, iar ipoteza s-a născut pe ele. Mai mult, se știe dinainte la ce sarcini a omis 4B prefixul în experimentele 1 și 2: în experimentul 1, 11 sarcini au avut omisiunea la toate 3 repetițiile și una la 2 din 3; în experimentul 2, doar F02 și F07, fiecare la 3 din 3. Experimentul testează deci aceiași itemi, nu generalizarea la sarcini noi. Atenuări: sufixele nu se aleg acum (sunt cele deja folosite), nimic nu depinde de sarcina anume, iar regula de decizie e fixată înainte de rulare.

### 4.4 Oracolul, scorările și tipurile de eșec

Se folosesc neschimbate, prin import, oracolul experimentului 1 și funcțiile experimentului 2 (`oracol2.py`): `are_marcaj`, scorarea principală, scorarea pe conținut și tipurile de eșec (PROTOCOL al experimentului 2, secțiunile 6.3–6.4):

- **formatul**: corect / greșit (`format_ok`) / fără răspuns; în cadrul formatului greșit se numără separat răspunsurile **fără marcajul** `RASPUNS:`;
- **conținutul**, în această ordine: limita de pași, abținere, corect, valoare, citare.

## 5. Ordine, seed-uri, blocuri

- **Un bloc = o repetiție** = cele 25 de sarcini × cele 2 sufixe (50 de rulări), **în ordine amestecată**. S1 și S2 rulează astfel în același interval de timp, iar ziua sau ora nu se mai pot confunda cu sufixul. Rularea principală are 3 blocuri (repetițiile 1, 2, 3), pilotul unul singur. Fiecare bloc începe cu un apel de încălzire neînregistrat. Planurile se generează o singură dată, determinist (`plan3.py`, seed 20261128), în `experiment-3/data/plan_pilot.json` și `plan.json`.
- **Seed-uri.** `seed(fază, sarcină, repetiție)` este același pentru S1 și S2 și diferă de toate seed-urile experimentelor 1 și 2 (toate fazele: 225 de seed-uri) și de la o fază sau repetiție la alta. Regula, deterministă: SHA-256 al textului `exp3|fază|sarcină|repetiție|k`, cu k = 0, 1, 2, … până la primul seed încă neocupat. Cu planurile de față, niciun seed nu a avut nevoie de k > 0. Seed-urile sunt multipli de 10.000, iar apelurile H0 adaugă doar +0…+5, deci intervalele de apel nu se suprapun.

## 6. Mediul

Același mediu ca în experimentele 1 și 2: LM Studio 0.4.29 (Build 2), runtime GGUF CPU llama.cpp (Windows) v2.83.0, actualizările automate oprite, 8 fire CPU, GPU Offload 0, context 8192, Q4_K_M, încărcare JIT, raționamentul oprit din setări și detectat automat la fiecare apel (rulare INVALIDĂ dacă apare). La începutul fiecărei sesiuni se înregistrează versiunea LM Studio, runtime-ul, numărul de fire, răspunsurile `/v1/models` și `/api/v0/models` și sistemul de operare.

## 7. Execuție, reluare, rulări invalide

Mecanismele din experimentul 2 (secțiunile 7.3–7.4), rescrise pentru căile experimentului 3, cu trei completări din auditul unic:

- **Rezervarea fazei (I6).** O sesiune rezervă exclusiv faza (`experiment-3/data/.sesiune_<fază>.lock`) înainte de a citi starea planului și o eliberează după punctul de control. O a doua sesiune a aceleiași faze se oprește înainte de orice apel. Dacă fișierul rămâne după o oprire bruscă, sesiunea următoare refuză cu un mesaj explicit; autorul îl șterge manual după ce verifică faptul că nu rulează alt proces.
- **Pornirea consemnată (B2).** Înainte de prima încercare, sesiunea scrie în `sesiuni.jsonl` o linie de pornire, cu identificatorul sesiunii și SHA-256 al manifestului verificat. Fiecare rulare din jurnal trebuie să aparțină unei sesiuni cu linie de pornire. La rularea principală, toate pornirile și închiderile consemnate trebuie să aibă manifestul de acum, deci și o sesiune oprită brusc, fără linie de închidere, intră în verificare. La închidere, manifestul se recalculează; o schimbare în timpul sesiunii este o problemă de integritate (cod 1).
- **Digestul întrebării (I5)** este scris pe fiecare încercare, inclusiv pe cele invalide.

În rest: reluare automată; fiecare rulare terminată se adaugă în `experiment-3/data/rulari.jsonl` (pilot: `pilot_rulari.jsonl`) și nu se repetă; integritatea (structura și tipurile câmpurilor, verificate înainte de orice agregare; concordanța cu planul inclusiv sufixul; SHA-256 al întrebării; sesiunea cu pornire consemnată; evaluarea refăcută cu oracolul; secvența încercărilor) se verifică la începutul și la sfârșitul fiecărei sesiuni; punctul de control (SHA-256 și dimensiunea jurnalului, SHA-256 al manifestului) se scrie în `experiment-3/data/sesiuni.jsonl`; un jurnal încă inexistent e tratat ca gol; o ultimă linie incompletă se mută într-un fișier `.fragment` (și la sfârșitul sesiunii, înainte de punctul de control); o linie coruptă în mijloc oprește rularea. Codurile de ieșire: 0 = sesiune normală, 1 = probleme de integritate, 2 = oprit înainte de pornire, 3 = oprit din cauza infrastructurii.

O rulare INVALIDĂ (infrastructură, raționament detectat) se reia o singură dată, la finalul blocului, cu același seed; dacă e tot invalidă, este exclusă și raportată pe sufix. Două rulări invalide la rând opresc sesiunea. Peste 5% rulări invalide definitiv → rezultat „afectat de infrastructură”. Erorile modelului (JSON greșit, limita de pași) sunt eșecuri, nu rulări invalide.

## 8. Măsuri și reguli de decizie

### 8.1 Măsuri

- **Măsura principală — omisiunea prefixului.** `O(S)` = proporția rulărilor valide cu sufixul S în care răspunsul final H0 **există** și **nu conține** marcajul `RASPUNS:` (`are_marcaj` = fals; marcajul se caută oriunde în răspuns, cu sau fără diacritice, cu litere mari sau mici, ca în oracol). Numitorul conține toate rulările valide; o rulare ajunsă la limita de pași (fără răspuns final) **nu** este omisiune și se raportează separat. Este convenția din spatele cifrelor „35 din 75” și „6 din 75”.
- **Măsura secundară confirmatorie — reușita pe conținut.** `pc(S)` = proporția reușitelor cu scorarea pe conținut a experimentului 2 (prefixul ignorat).

### 8.2 Comparația principală

**dO = O(S1) − O(S2)**, în puncte procentuale.

- IC 95% prin bootstrap pe sarcini: se reeșantionează cele 25 de sarcini cu înlocuire, fiecare cu ambele sufixe și toate repetițiile (comparație pereche pe sarcină); 10.000 de iterații, seed 20261128, intervale percentilice. Lista de reeșantionare conține toate cele 25 de sarcini din plan, inclusiv o sarcină rămasă fără nicio rulare validă. Toate măsurile se calculează pe aceleași extrageri. O extragere în care un sufix nu are observații face măsura nedefinită, iar IC-ul nedefinit dă verdictul „neconcludent”.
- Pragul de relevanță practică: **10 puncte procentuale**.

Verdictul, în această ordine (aceeași regulă simetrică ca în experimentul 2):

1. IC complet în (−10, +10) → **practic fără efect: sufixul nu schimbă relevant omisiunea prefixului** (se menționează dacă IC exclude 0);
2. altfel, limita inferioară > 0 → **sufixul experimentului 1 crește omisiunea prefixului**;
3. altfel, limita superioară < 0 → **sufixul experimentului 1 scade omisiunea prefixului**;
4. altfel → **neconcludent**; se raportează estimarea și, orientativ, numărul de sarcini necesar: n ≈ 25 × (w / w*)², unde w este semi-lățimea IC observat și w* = max(|dO|, 10 − |dO|).

**Ce ar produce verdictul opus.** Verdictul 2 cere ca limita inferioară a IC să fie peste 0 și limita superioară cel puțin +10; verdictul 3, ca limita superioară să fie sub 0 și limita inferioară cel mult −10; verdictul 1, un IC îngust, complet între −10 și +10, adică omisiuni apropiate la cele două sufixe pe aceleași sarcini; verdictul 4, un IC care conține 0 și iese din (−10, +10). Analiza scrie automat, lângă fiecare verdict, condițiile celorlalte verdicte și IC-ul observat.

### 8.3 Comparația secundară confirmatorie

**dC = pc(S1) − pc(S2)**, cu aceeași regulă, același prag și același bootstrap. Verdicte: practic fără efect asupra reușitei pe conținut / sufixul experimentului 1 crește reușita pe conținut / sufixul experimentului 1 scade reușita pe conținut / neconcludent. Nu schimbă verdictul principal; nu se aplică o corecție pentru comparații multiple (declarat).

### 8.4 Analize descriptive (fără verdict)

- reușita principală pe sufix și diferența ei, `dP = p(S1) − p(S2)`;
- omisiunea doar între rulările cu răspuns, pe sufix (ambele rate, cu numitorii), și diferența ei;
- perechile (sarcină, repetiție): omisiune la ambele sufixe, doar la S1, doar la S2, la niciunul;
- tipurile de eșec (secțiunea 4.4) pe sufix, inclusiv numărul de răspunsuri fără marcaj și de copieri literale ale exemplelor;
- pe familii de sarcini (F, C, Q) și pe sarcini, cu sarcinile neinformative (secțiunea 4.3);
- timpul mediu pe rulare, pe sufix;
- rulările excluse, pe sufix.

### 8.5 Lățimea IC și verdictele accesibile (estimare dinainte, orientativă)

Estimarea nu este un calcul formal de putere. Scriptul `experiment-3/scripts/estimare_ic3.py` (determinist) o reproduce din datele 4B-H0 ale experimentelor 1 (rulate cu S1) și 2 (rulate cu S2). În simulări, fiecare sarcină are rata (k + 0,5) / 4, unde k este numărul ei de omisiuni (sau de reușite) din 3. Atenuarea spre mijloc evită presupunerea că o sarcină omite mereu sau niciodată. Fiecare scenariu are 300 de seturi de date simulate, a câte 25 × 3 rulări pe sufix; IC-ul fiecărui set se calculează cu 1.000 de extrageri bootstrap (analiza principală folosește 10.000). Valorile din tabel sunt mediane convenționale peste cele 300 de seturi.

**Presupunere declarată (audit, I3).** În scenariile A–C, S1 și S2 sunt simulate **independent** în interiorul sarcinii. Datele istorice nu permit estimarea dependenței dintre cele două răspunsuri ale unei perechi (aceeași sarcină, același seed, sufix diferit). Scenariul D este cazul-limită opus: fără efect și perechi perfect concordante. Realitatea se află probabil între B și D. Toate frecvențele de mai jos sunt condiționate de scenariul lor și nu sunt calibrări generale.

| Scenariu (dO, omisiunea) | dO median | IC 95% median | Verdicte (din 300) |
|---|---|---|---|
| Datele observate, pereche pe sarcină (nu simulat; 10.000 de extrageri) | +38,7 | [+16,0; +60,0] | crește |
| A. Efect ca între experimente (ratele exp. 1 la S1, ale exp. 2 la S2), perechi independente | +29,3 | [+9,3; +48,0] | crește 280, neconcludent 20 |
| B. Fără efect, ratele exp. 2 la ambele, perechi independente | 0,0 | [−10,0; +10,7] | neconcludent 264, fără efect 18, crește 11, scade 7 |
| C. Fără efect, ratele exp. 1 la ambele, perechi independente | 0,0 | [−9,4; +10,7] | neconcludent 256, fără efect 25, crește 10, scade 9 |
| D. Fără efect, ratele exp. 2 la ambele, perechi perfect concordante | 0,0 | [0,0; 0,0] | fără efect 300 |

| Scenariu (dC, pe conținut) | dC median | IC 95% median | Verdicte (din 300) |
|---|---|---|---|
| Datele observate (nu simulat) | −5,3 | [−17,3; +8,0] | neconcludent |
| A. Ca între experimente, perechi independente | −4,0 | [−17,4; +10,7] | neconcludent 290, scade 10 |
| B. Fără efect, ratele exp. 2 la ambele, perechi independente | 0,0 | [−10,7; +10,7] | neconcludent 267, fără efect 14, crește 10, scade 9 |
| C. Fără efect, ratele exp. 1 la ambele, perechi independente | 0,0 | [−9,4; +10,7] | neconcludent 260, fără efect 22, crește 10, scade 8 |
| D. Fără efect, perechi perfect concordante | 0,0 | [0,0; 0,0] | fără efect 300 |

Semi-lățimea mediană a IC pentru dO: circa 19 pp în scenariul A, circa 10 pp în B și C, 0 în D.

Consecințe acceptate dinainte, fiecare legată de scenariul ei:

- **În scenariul A** (efectul observat între experimente, cu ratele atenuate, deci mai mic decât +38,7 pp), verdictul „crește” apare în 280 din 300 de seturi. Dacă efectul real este mai mic, frecvența scade.
- **În scenariile B și C** (fără efect, perechi independente), verdictul cel mai frecvent este „neconcludent” (256–264 din 300); „practic fără efect” apare în 18–25 din 300; un verdict de efect, în oricare direcție, în 18–19 din 300.
- **În scenariul D** (fără efect, perechi concordante), „practic fără efect” apare în toate cele 300 de seturi. Accesibilitatea verdictului „practic fără efect” depinde deci de cât de concordante sunt perechile, necunoscut dinainte; designul nu este construit să îl producă, dar nici nu îl exclude.
- Comparația pe conținut este neconcludentă în majoritatea seturilor din scenariile A–C.
- **Ipoteză (nesimulată):** pentru că variația pare să vină mai ales dintre sarcini, repetițiile suplimentare ar îngusta puțin IC-ul. Volumul a fost păstrat la 3 repetiții, pentru continuitate.
- „Neconcludent” este un rezultat acceptat dinainte și se publică.

### 8.6 Analiza se rulează o singură dată

`experiment-3/scripts/analiza3.py` se scrie și se îngheață înainte de rulare și se execută o singură dată. Înainte de calcul verifică: dependențele din experimentele 1 și 2 (secțiunea 9); fișierele experimentului 3 față de manifestul lor; faptul că toate sesiunile principale au rulat cu același manifest ca cel de acum; jurnalul identic cu ultimul punct de control; integritatea datelor. Execuția se rezervă exclusiv (`experiment-3/rezultate/.analiza.lock`) **înainte** de orice alegere între calcul, refacere și refuz; existența rezultatului se verifică sub rezervare, iar fiecare execuție eliberează doar propria rezervare (audit, B3). O execuție întreruptă lasă rezervarea pe loc, ca semn al întreruperii. Rezultatul se scrie atomic. `rezultate.json` consemnează SHA-256 și lungimea jurnalului analizat (audit, I2). Dacă după publicare lipsește rezumatul sau tabelul răspunsurilor, ele se refac din `rezultate.json` și din **același** jurnal, fără a repeta calculul statistic; dacă jurnalul diferă, refacerea este refuzată. După publicarea analizei (inclusiv a uneia parțiale), rularea principală nu mai continuă. Tabelul răspunsurilor unei analize parțiale are „PARȚIAL” în titlu.

După analiză, autorul citește manual răspunsurile (`experiment-3/rezultate/raspunsuri.md`, cu perechile S1/S2 alăturate). Orice analiză decisă după vederea datelor este marcată **exploratorie**, se ține separat de rezultatele confirmatorii și nu înlocuiește verdictele de mai sus. Se publică orice rezultat, inclusiv nul. Formulările concluziilor respectă definițiile statistice: fără „egalitate” în lipsa verdictului „practic fără efect”; schimbarea testată este „sufixul”, nu „promptul”.

## 9. Înghețare și dependențe

- **Dependențele, verificate înainte de orice fază și înainte de analiză** (`verifica3.verifica_dependente`); la orice diferență, nicio fază nu pornește (cod 2):
  - manifestele `scripts/SHA256SUMS` și `experiment-2/scripts/SHA256SUMS` au SHA-256 fixat în `comun3.py` (valorile de la tagurile `v1.0-inghetat` și `v2.0-inghetat`), ca un manifest regenerat împreună cu fișierele pe care le descrie să nu treacă neobservat;
  - fișierele folosite din experimentul 1 și inventarul folderelor de sarcini, prin `verifica2.verifica_exp1` (neschimbat, din experimentul 2), plus planurile experimentului 1 (`data/plan.json`, `data/plan_pilot.json`), citite de `plan3.py` pentru seed-urile ocupate, față de manifestul fixat (audit, I1); `plan3.py` refuză să genereze planuri dacă oricare dependență diferă;
  - **toate** fișierele înghețate ale experimentului 2 (protocol, scripturi, sarcini, planuri), prin `verifica2.verifica_sums`;
  - identitatea sarcinilor și a sufixelor (secțiunea 4.1).
- **Experimentul 3** se îngheață după corectura unică: `experiment-3/scripts/SHA256SUMS` (protocolul, planurile și toate scripturile `.py` ale experimentului 3), apoi tagul Git `v3.0-inghetat`, creat de autor din GitHub (Releases). Rularea principală și analiza refuză orice diferență față de manifest și orice schimbare a manifestului față de cel consemnat la sesiunile principale anterioare. Folderul de lucru al autorului nu este un repo Git, deci scripturile nu pot citi tagul; tagul de pe GitHub rămâne dovada publică a versiunii înghețate.
- După tag nu se mai schimbă nimic. O problemă descoperită ulterior se raportează ca limită.

## 10. Pilot și corectura unică

### 10.1 Pilotul

- Înainte de pilot trec toate testele automate ale celor trei experimente.
- 25 de sarcini × 1 repetiție × 2 sufixe = 50 de rulări, într-un singur bloc amestecat, cu seed-uri proprii; datele nu intră în analiză.
- Raportul pilotului (`experiment-3/rezultate/pilot/pilot.md`) se scrie doar din date validate (audit, B1): dependențele intacte, cel puțin o sesiune de pilot închisă, jurnalul identic cu ultimul punct de control și integritatea în regulă; altfel este refuzat (cod 2). **Raportul final** cere în plus toate cele 50 de poziții încheiate (valide sau invalide definitiv; cod 0). Cu poziții neîncepute sau de reluat, raportul se scrie marcat „INCOMPLET”, nu este raportul final (cod 1), iar decizia de corectură nu se ia pe el. Raportul listează separat rulările invalide definitiv, cu motivul (inclusiv raționamentul detectat). Raportul dă, pe fiecare sufix: formatul (corect / greșit, din care fără marcaj / fără răspuns) și conținutul (corect, valoare, citare, abținere, limita de pași), copierile literale, rezultatele pe sarcină, durata estimată a rulării principale și fiecare răspuns, pentru verificarea manuală a oracolului.
- Se verifică: oracolul nu greșește (verificare de mână); nicio rulare invalidă din cauza raționamentului; tipurile de eșec pe sufix; durata (informativ).

### 10.2 Corectura unică

După pilot este permisă **o singură** corectură. Ea poate atinge **doar codul, oracolul (în partea scrisă pentru experimentul 3) și infrastructura**. **Niciun text văzut de model nu se poate corecta**: sufixele sunt obiectul testului, iar promptul de sistem și corpul întrebărilor sunt cele din experimentele anterioare. Un defect găsit într-un astfel de text se raportează ca limită, nu se corectează. De aceea mini-pilotul (regula 6 a listei de verificare) nu se poate aplica în acest experiment. Măsurile, condițiile, sarcinile și regulile de decizie nu se schimbă după pilot.

Riscul declarat al pilotului: el arată deja, pe o repetiție, cât omite 4B la fiecare sufix. Cum nimic din ce vede modelul nu se mai poate schimba, iar regula de decizie e fixată, informația nu poate influența designul.

### 10.3 Rezultatul pilotului și decizia

Pilotul (50 de rulări, 28 noiembrie 2026, 09:28–09:41 UTC, o singură sesiune) a avut 50 de rulări valide, fără erori de infrastructură și fără raționament; integritatea a trecut, iar raportul este final (planul încheiat). Fiecare verdict al oracolului a fost verificat de mână față de răspunsul corect, variante, unitățile interzise și liniile-cheie, și corespunde regulilor. Durata estimată a rulării principale: circa 37 de minute. Raportul complet: `experiment-3/rezultate/pilot/pilot.md`; datele: `experiment-3/data/pilot_rulari.jsonl`.

Pe scurt (din 25, pe sufix): omisiuni S1 12, S2 2; reușite pe conținut S1 10, S2 12; limita de pași S1 1, S2 0; abțineri S1 0, S2 2; copieri literale 0 la ambele.

Observații, fără corectură:

- **Q02:** „7-10 zile lucrătoare” (răspuns corect 10) este „valoare”, pentru că oracolul ia primul număr. Este regula înghețată din experimentul 1, aplicată identic ambelor sufixe.
- **Q05 cu S1 (limita de pași):** modelul a citit fișierul și a răspuns de patru ori `RASPUNS: NECUNOSCUT`, fără citare, respins de poarta de citare. Este un comportament al modelului sub instrucțiunea de abținere din S1, deci parte din obiectul testului; nu se poate corecta (secțiunea 10.2) și nu este omisiune.
- Informativ (pilotul nu intră în analiză): sarcinile cu omisiune la S1 sunt exact cele 12 cu omisiune la 4B în experimentul 1, iar cele 2 de la S2 (F02, F07) sunt exact cele din experimentul 2. Observația susține caracterul legat de sarcină al omisiunii (secțiunea 8.5) și nu schimbă designul.

**Decizia autorului: nicio corectură.** Nu s-a găsit niciun defect de cod, de oracol sau de infrastructură. Ce ar fi cerut o corectură: un verdict al oracolului contrar regulilor, o rulare invalidă din cauza raționamentului sau a infrastructurii, ori o eroare de cod în jurnal sau în raport. Experimentul se îngheață în forma auditată și corectată (secțiunea 9).

## 11. Proces

Ordinea etapelor este fixă: protocol și cod → audit unic (Codex) → pilot → corectura unică (dacă e nevoie) → înghețare (`SHA256SUMS` + tag `v3.0-inghetat`) → rulare → analiză (o singură dată) → citirea manuală a răspunsurilor → raport PDF. Fără calendar: fiecare etapă se face când autorul are timp.

1. Un singur audit extern (Codex), într-o singură rundă, făcut pe commitul `217b9c9`: 3 constatări blocante, 6 importante și 7 minore. Verdictul auditorului: „poate trece la pilot după corecturile blocante”. Auditorul a confirmat independent izolarea sufixului (cererile H0 pereche diferă doar prin sufix), identitatea lui H0 cu experimentul 2, cifrele istorice 35/75 și 6/75, regulile de decizie și seed-urile. La decizia autorului au fost corectate **toate 16**, fiecare cu un test automat:
   - B1: raportul pilotului doar din date validate, raport final doar cu planul încheiat, invalidele definitive listate (secțiunea 10.1);
   - B2: pornirea sesiunii consemnată înainte de prima încercare, rulările legate de pornire, manifestul reverificat la închidere (secțiunea 7);
   - B3: rezervarea analizei înainte de orice alegere, verificarea rezultatului sub rezervare, eliberarea doar a rezervării proprii (secțiunea 8.6);
   - I1: planurile experimentului 1 verificate față de manifestul fixat, inclusiv înainte de generarea planurilor (secțiunea 9);
   - I2: instantaneul jurnalului analizat consemnat în `rezultate.json`, refacerea documentelor doar din același instantaneu, faza principală oprită după publicare, „PARȚIAL” în titlul tabelului de răspunsuri (secțiunea 8.6);
   - I3: estimarea din secțiunea 8.5 reformulată, cu fiecare frecvență legată de scenariul ei, presupunerea de independență declarată, scenariul-limită al perechilor concordante adăugat și afirmația despre repetiții marcată ca ipoteză;
   - I4: inventarul complet al textelor văzute de model în bucla H0 (secțiunea 3);
   - I5: digestul întrebării pe fiecare încercare, inclusiv pe cele invalide (secțiunea 7);
   - I6: rezervarea exclusivă a fazei pentru fiecare sesiune de rulare (secțiunea 7);
   - M1: mediana convențională în estimare (tabelul din 8.5 refăcut; frecvențele verdictelor neschimbate); M2: verificarea seed-urilor pe chei distincte, cu prezența ambelor sufixe; M3: ambele rate de omisiune între rulările cu răspuns, cu numitorii; M4: condițiile celorlalte verdicte și când IC-ul este nedefinit; M5: erorile de structură ale jurnalului întoarse controlat, înainte de agregare; M6: căile comparate rezolvate în testul experimentului 3 și nota despre TEMP pentru testul înghețat al experimentului 2 (secțiunea 15); M7: contorul de copieri literale aliniat la definiția scrisă (secțiunea 4.2).

   Niciuna dintre corecturi nu atinge un text văzut de model, sarcinile, condițiile, măsurile sau regulile de decizie. Planurile au rămas identice (SHA-256 neschimbat).
2. Documente: `README.md` la rădăcină (actualizat la final, cu legătura dintre cele trei experimente) și acest `PROTOCOL.md`. Discuția din chat nu intră în repo.
3. Orice rezultat se publică, inclusiv nul. Dacă autorul oprește experimentul înainte de final, se raportează ce există, marcat **PARȚIAL**, cu aceleași reguli de analiză (`analiza3.py --partial`).
4. Raportul final: PDF după șablonul raportului experimentului 2 (`experiment-2/raport/build`, pandoc + xelatex, font Tinos): copertă „RAPORT TEHNIC DE CERCETARE”, cuprins, Abstract în engleză, apoi raportul în română de la pagină nouă.

## 12. Structura

```
experiment-3/
  PROTOCOL.md
  scripts/
    comun3.py          căile, importurile din exp. 1 și 2, SHA-256 al manifestelor lor, sarcinile S1/S2
    agent3.py          o rulare = doar H0 (bucla exp. 1, apelantul exp. 2)
    plan3.py           planurile (pilot, principal), seed-urile, amestecarea S1/S2 în blocuri
    ruleaza3.py        rularea pe sesiuni, cu reluare
    verifica3.py       dependențele, identitatea sufixelor, SHA-256 al exp. 3, integritatea datelor
    analiza3.py        analiza (o singură dată) și pilotul
    estimare_ic3.py    estimarea dinainte a lățimii IC (secțiunea 8.5)
    test_sarcini3.py, test_analiza3.py, test_cap_coada3.py
    SHA256SUMS         creat la înghețare
  data/       plan_pilot.json, plan.json, pilot_rulari.jsonl, rulari.jsonl, sesiuni.jsonl
              (.sesiune_<fază>.lock există doar cât rulează o sesiune)
  rezultate/  rezultate.json, rezumat.md, raspunsuri.md, pilot/, raportul PDF
  raport/     sursa raportului și șablonul
```

## 13. Limite cunoscute dinainte

- Se testează sufixele ca întreg; designul nu poate separa efectul celor trei diferențe dintre ele (secțiunea 4.2).
- Un singur model (4B), o singură cuantizare, un singur laptop, doar CPU; rezultatul nu se generalizează la 9B sau la alte modele.
- Aceleași 25 de sarcini scurte, sintetice, în română, pe care s-a născut ipoteza și ale căror omisiuni sunt cunoscute din experimentele anterioare (secțiunea 4.3).
- Promptul de sistem v0.1 conține un exemplu de citare fără prefix, identic în ambele condiții (secțiunea 3).
- Volumul permite confirmarea faptului că sufixul contează; verdictul „practic fără efect” depinde de cât de concordante sunt perechile S1/S2, necunoscut dinainte (secțiunea 8.5).
- Perechea S1/S2 are același seed, dar promptul diferit, deci generările nu sunt comparabile token cu token.
- Comparația secundară confirmatorie nu are corecție pentru comparații multiple.

## 14. Decizii confirmate de autor

| Decizie | Ales | Alternativa respinsă |
|---|---|---|
| Condiții | doar 4B, doar H0, S1 față de S2 | și 9B, sau și verificările HF/HV (designul ar fi crescut fără să răspundă mai bine la întrebare) |
| Ordinea rulărilor | S1 și S2 amestecate în același bloc | blocuri separate alternate (ziua și ora s-ar fi putut confunda cu sufixul) |
| Rulările fără răspuns | în numitor, ca neomisiuni | scoase din numitor (descriptiv, secțiunea 8.4) |
| Volum | 25 × 3 × 2 = 150 de rulări | mai multe repetiții (variația vine mai ales dintre sarcini) |
| Sarcini | nicio excludere, nicio înlocuire | excluderea sarcinilor neinformative |
| Corectura după pilot | doar cod, oracol, infrastructură | corectarea textelor văzute de model (ar schimba obiectul testului) |

## 15. Comenzi (Windows, PowerShell, din rădăcina repo-ului)

```powershell
# 1. Testele automate (fără LM Studio), pentru toate trei experimentele.
#    Pe Windows, dacă directorul temporar implicit este o cale redirecționată, testul cap-coadă înghețat al
#    experimentului 2 poate eșua la comparația textuală a căilor (audit, M6); se rulează atunci cu un TEMP canonic:
#    $env:TEMP = "$PWD\tmp"; $env:TMP = $env:TEMP; New-Item -ItemType Directory -Force $env:TEMP
python -m unittest discover -s scripts -p "test_*.py"
python -m unittest discover -s experiment-2\scripts -p "test_*.py"
python -m unittest discover -s experiment-3\scripts -p "test_*.py"

# 2. Verificarea dependențelor (experimentele 1 și 2 înghețate, sufixele identice)
python experiment-3\scripts\verifica3.py hash

# 3. Pilotul și rezumatul lui
python experiment-3\scripts\ruleaza3.py --faza pilot
python experiment-3\scripts\analiza3.py --pilot

# 4. Înghețarea (o singură dată, după corectura unică), apoi tag Git v3.0-inghetat
python experiment-3\scripts\verifica3.py hash --scrie

# 5. Rularea principală, pe sesiuni (se reia automat)
python experiment-3\scripts\verifica3.py hash
python experiment-3\scripts\ruleaza3.py --faza principal

# 6. Analiza – o singură dată, după ce planul este complet
python experiment-3\scripts\analiza3.py
```

Planurile (`experiment-3/data/plan_pilot.json`, `plan.json`) sunt deja generate și sunt reproductibile (`python experiment-3\scripts\plan3.py` produce exact aceleași fișiere). Estimarea din secțiunea 8.5 se reproduce cu `python experiment-3\scripts\estimare_ic3.py`.
