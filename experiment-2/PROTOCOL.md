# Protocol — Experimentul 2: verificarea formatului prin cod

Stare: **înghețat** (tag Git `v2.0-inghetat`), după pilot, corectura unică și mini-pilot (secțiunea 9.5); urmează rularea principală. Auditul unic Codex a fost făcut pe commitul `bc7ba45` (secțiunea 11). Se îngheață prin tagul Git `v2.0-inghetat`, după pilot și corectura unică. Istoricul modificărilor se vede în Git.
Repo: `ovidiuboticiu/verificare-sau-model-mai-mare` (privat până la finalul ambelor experimente, apoi public). Experimentul 1 rămâne la rădăcina repo-ului, înghețat (`v1.0-inghetat`) și neatins.
Cercetare independentă, realizată cu AI, nu de AI: autorul pune întrebarea, ia deciziile și rulează experimentul; Claude construiește protocolul, codul, analiza și raportul; Codex face auditul unic.

---

## 1. Întrebarea

În experimentul 1, avantajul modelului de 9B față de cel de 4B a venit aproape în întregime din formatul răspunsului: 4B omitea des prefixul obligatoriu „RASPUNS:”, adesea cu valoarea corectă. Verificarea prin LLM (același model, un apel, o reîncercare) a adus câte o singură reușită la fiecare model.

Întrebarea experimentului 2: **o verificare deterministă a formatului, făcută prin cod, fără niciun apel suplimentar la model, închide diferența dintre 4B și 9B?** Și cum se compară cu verificarea prin LLM și cu modelul mai mare?

Experimentul testează **o singură** verificare de format, precis definită (secțiunea 4), pe aceleași 25 de sarcini, cu aceleași modele și același mediu ca experimentul 1.

## 2. Design

### 2.1 Condiții

| Factor | Niveluri |
|---|---|
| Model | `qwen3-4b-instruct-2507` (4B), `qwen3.5-9b` (9B) |
| Agent | H0 = agentul v0.1 (ca în experimentul 1); HF = H0 + verificarea formatului prin cod și o reîncercare; HV = H0 + verificarea prin LLM din experimentul 1 și o reîncercare |

Șase celule: 4B-H0, 4B-HF, 4B-HV, 9B-H0, 9B-HF, 9B-HV.

### 2.2 Măsurare ramificată

HF și HV încep amândouă **după** ce H0 a dat primul răspuns final acceptat. O singură rulare produce deci toate trei rezultatele:

- rezultatul H0 = primul răspuns final acceptat de poarta de citare (sau eșec, la limita de pași);
- din starea de la sfârșitul lui H0 (conversația și lista fișierelor citite) pornesc **două ramuri independente**, F și V, fiecare cu propria copie a stării; ce se întâmplă într-o ramură nu se vede în cealaltă;
- rezultatul HF = răspunsul de la sfârșitul ramurii F; rezultatul HV = răspunsul de la sfârșitul ramurii V.

Comparațiile H0–HF, H0–HV și HF–HV sunt astfel perfect pereche, în aceeași rulare. Ramurile rulează una după alta. Ordinea lor (F apoi V, sau V apoi F) este fixată în plan și alternează, ca un eventual avantaj de cache al serverului pentru a doua ramură să se împartă egal.

Timpi: timpul H0 se măsoară până la primul răspuns final acceptat. Timpul HF = timpul H0 + durata ramurii F; timpul HV = timpul H0 + durata ramurii V. Dacă H0 nu are răspuns, ramurile nu pornesc și HF = HV = H0.

### 2.3 Volum

- 25 de sarcini × 3 repetiții × 2 modele = **150 de rulări**, adică 450 de observații (H0, HF, HV).
- Durata estimată: aproximativ 2 ore de calcul (rularea principală a experimentului 1 a durat 1 h 37 min; ramura F e scurtă și se declanșează doar la formatul greșit). Pilotul o confirmă, informativ.
- Estimarea intervalelor de încredere și a verdictelor accesibile la acest volum este în secțiunea 8.7.

## 3. Agentul de bază (H0)

H0 este **exact** agentul H0 din experimentul 1 (PROTOCOL.md al experimentului 1, secțiunea 3): agentul v0.1, cu instrumentele, schema JSON, promptul de sistem, poarta de citare și `MAX_STEPS = 6` neschimbate, aceeași eșantionare (`temperature 0.7`, `top_p 0.8`, `top_k 20`, `min_p 0`, `repeat_penalty 1.0`), aceleași reguli pentru raționament și infrastructură.

Codul nu se copiază: `experiment-2/scripts/agent_f.py` **importă** din fișierele înghețate ale experimentului 1 (`scripts/agent_v0_1_original.py` și `scripts/agent_h.py`) bucla agentului (`_bucla`), apelul către LM Studio (`apel_lmstudio`), promptul și schema verificatorului, mesajul de reîncercare și extragerea liniilor citate. Înainte de fiecare sesiune, SHA-256 al acestor fișiere se compară cu `scripts/SHA256SUMS` al experimentului 1; la orice diferență, rularea nu pornește.

Diferențe față de experimentul 1, aplicate identic tuturor condițiilor:

1. **sufixul întrebării** este cel nou (secțiunea 6.2);
2. **seed-urile** apelurilor (secțiunea 7.2): seed-uri noi pe rulare; în ramuri, deplasări fixe (F: seed + 2000 + i; V: verificatorul seed + 1000, ca în experimentul 1, iar reîncercarea seed + 3000 + i). În experimentul 1, apelurile reîncercării continuau numărătoarea agentului; aici fiecare ramură are propria serie, ca ramurile să nu depindă una de alta.

Rămâne neschimbat și un detaliu cunoscut: promptul de sistem v0.1 conține un exemplu de citare fără prefix („citeaza dovezile in forma [nume.txt:L2]”). Este o excepție de la regula „exemplele din prompt respectă exact formatul cerut”, păstrată ca să nu schimbăm agentul de bază; a fost prezentă identic și în experimentul 1 (secțiunea 13).

## 4. Definiția exactă a lui HF (verificarea formatului prin cod)

După primul `finish` acceptat de poarta de citare, ramura F face următorii pași:

1. **Verifică formatul, prin cod.** Funcția `format_ok(raspuns)` (în `oracol2.py`) întoarce „corect” dacă și numai dacă:
   - răspunsul conține marcajul `RASPUNS:` (sau `RĂSPUNS:`; litere mari sau mici, ca în oracolul experimentului 1);
   - textul de după marcaj, până la prima „[” sau la sfârșitul rândului, nu este gol după normalizare (aceeași extragere ca oracolul);
   - răspunsul conține cel puțin o citare de forma `[fisier.txt:Ln]` sau `[fisier.txt:Ln-Lm]` (extensia poate fi `.txt` sau `.md`, ca în oracolul experimentului 1).

   Este exact condiția de format pe care o folosește oracolul (secțiunea 6.3): verificarea testează forma pe care o cere scorarea, nici mai mult, nici mai puțin. Nu folosește răspunsul corect, liniile-cheie sau alt model.
2. **Decide.**
   - Formatul este corect: răspunsul H0 devine final; ramura F nu face niciun apel și durează 0 s.
   - Formatul este greșit: urmează **o singură reîncercare**. Agentul primește mesajul fix
     > Raspuns respins de verificarea de format. Raspunsul final trebuie sa aiba exact forma: RASPUNS: <valoare> [fisier.txt:Ln]. Trimite din nou raspunsul final in aceasta forma.

     are **3 pași suplimentari** (ca reîncercarea din HV) și trece prin aceeași poartă de citare.
3. **Stabilește răspunsul final HF.** Dacă reîncercarea se încheie cu un `finish` acceptat, acesta este răspunsul final, fără o nouă verificare. Altfel rămâne răspunsul H0.

Dacă HF strică un răspuns corect pe conținut (de exemplu schimbă valoarea la reîncercare), cazul se numără ca eșec și se raportează separat.

## 5. Definiția exactă a lui HV (verificarea prin LLM)

HV este **identic** cu H1 din experimentul 1 (PROTOCOL.md al experimentului 1, secțiunea 4): același prompt de verificator, același model, context nou, seed + 1000, schema `{"corect": boolean, "problema": string}`, JSON invalid tratat ca `corect = true`, o singură reîncercare cu același mesaj și 3 pași, răspunsul reîncercat nu mai este verificat. Singura diferență este seria de seed-uri a reîncercării (secțiunea 3, punctul 2).

HV este păstrat intenționat cu slăbiciunile observate în experimentul 1 (verificatorul vede doar liniile citate, nu fișierele întregi; răspunsul reîncercat nu este reverificat), pentru continuitate între experimente. HV reprezintă deci „verificarea prin LLM din experimentul 1”, nu cea mai bună verificare prin LLM posibilă.

## 6. Sarcinile și oracolul

### 6.1 Sarcinile: aceleași 25

Se refolosesc cele 25 de sarcini ale experimentului 1 (familiile F, C, Q; descrierea în PROTOCOL.md al experimentului 1, secțiunea 5). Fișierele sarcinilor nu se copiază: agentul le citește din `data/sarcini/<ID>/` (experimentul 1), iar SHA-256 al fiecăruia se verifică înainte de fiecare sesiune față de `scripts/SHA256SUMS` al experimentului 1.

`experiment-2/scripts/sarcini2.py` generează `experiment-2/data/sarcini.json` din `data/sarcini.json` al experimentului 1. Singura schimbare este sufixul: scriptul verifică faptul că fiecare întrebare se termină exact cu sufixul vechi și îl înlocuiește cu cel nou; răspunsurile, variantele, unitățile interzise și liniile-cheie rămân identice.

**Regula pentru sarcinile prea grele sau prea ușoare (fixată dinainte): nicio excludere și nicio înlocuire.** O sarcină cu 0% sau cu 100% reușite în toate cele 6 celule ale rulării principale se marchează „neinformativă” și se raportează, dar rămâne în analiză. Motive:

- scoaterea sarcinilor fără nicio reușită nu schimbă semnul lui D, dar îl scalează (împreună cu IC) în puncte procentuale față de un prag fix de 10 pp; verdictul ar depinde astfel de selecție. Pe datele experimentului 1, fără cele 7 sarcini nerezolvate, semi-lățimea estimată a IC crește de la circa 19 la circa 27 pp;
- înlocuirea lor pe baza rezultatelor experimentului 1 ar însemna croirea sarcinilor după date deja văzute.

Pilotul nu modifică sarcinile; dificultatea observată în pilot se raportează doar informativ.

**Risc declarat (refolosirea sarcinilor).** Ipoteza HF s-a născut din datele experimentului 1, pe aceleași sarcini. Experimentul 2 testează deci aceiași itemi, nu generalizarea la sarcini noi. Atenuări: HF verifică doar forma, este generic și nu depinde de vreo sarcină; sufixul nou este ales după o regulă de formă (secțiunea 6.2), nu după rezultate.

### 6.2 Sufixul

Fiecare întrebare se încheie cu același sufix, la toate cele 25 de sarcini:

> Răspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]
> Dacă informația nu apare în fișiere, răspunde: RASPUNS: NECUNOSCUT [fisier.txt:L1], citând fișierul pe care l-ai verificat.

Acesta este textul după corectura unică de după pilot (secțiunea 9.5): în exemplul de abținere, `[fisier.txt:Ln]` a devenit `[fisier.txt:L1]`.

De ce un sufix nou:

- sufixul din pilotul experimentului 1 cerea „RASPUNS: NECUNOSCUT” fără citare și intra în conflict cu poarta de citare (răspunsurile de abținere ajungeau la limita de pași);
- sufixul corectat al experimentului 1 conținea un exemplu de citare fără prefix („de exemplu [fisier.txt:L1]”) și este suspectat că a crescut omisiunea prefixului la 4B (2/25 în pilot, 35/75 în rularea principală).

În sufixul nou, **fiecare exemplu are forma completă cerută**, iar cerința de format vine prima. Un test automat (`test_sarcini2.py`) verifică faptul că exemplele din sufix și din mesajul HF, cu substituenții completați, trec de `format_ok`.

Consecință declarată dinainte: cu un sufix curat, 4B poate omite prefixul rar. Atunci HF are puțin de reparat, iar rezultatul devine „diferența de format dispare când promptul e curat”. Și acesta este un răspuns valid la întrebare, care se raportează ca atare.

### 6.3 Oracolul și cele două scorări

Oracolul experimentului 1 (`scripts/oracol.py`, înghețat) se folosește **neschimbat**, prin import. `experiment-2/scripts/oracol2.py` adaugă doar funcții construite peste el:

- **`format_ok(raspuns)`** — condiția de format din secțiunea 4.
- **Reușita principală** = oracolul experimentului 1: valoarea corectă **și** citarea unei linii-cheie, cu valoarea extrasă după marcajul `RASPUNS:`; fără marcaj, valoarea lipsește și răspunsul este eșec.
- **Reușita pe conținut** = același oracol, cu prefixul ignorat: dacă răspunsul nu conține marcajul, se evaluează ca și cum ar începe cu `RASPUNS: ` (valoarea devine textul până la prima „[” sau la sfârșitul primului rând). Toate celelalte reguli rămân identice. Este regula analizei de sensibilitate a experimentului 1, acum înregistrată dinainte, cu o precizare: prefixul se consideră prezent dacă marcajul apare oriunde în răspuns (ca în oracol), nu doar la început.

Prin construcție, reușita principală = `format_ok` și reușita pe conținut. Testele verifică această identitate pe toate răspunsurile experimentului 1.

### 6.4 Tipurile de eșec (pentru pilot și pentru analiza descriptivă)

Fiecare răspuns final primește două etichete independente:

- **formatul**: corect / greșit (`format_ok`), sau „fără răspuns”; separat se numără, în cadrul formatului greșit, răspunsurile **fără marcajul** `RASPUNS:` (omisiunea prefixului din experimentul 1);
- **conținutul**, în această ordine:
  1. *limita de pași* — nu există răspuns final acceptat;
  2. *abținere* — primul cuvânt al valorii (scorare pe conținut, normalizată) este exact „necunoscut”, la o sarcină care are răspuns (orice sarcină în afară de Q05); „NECUNOSCUTĂ” sau alte forme sunt *valoare*;
  3. *corect* — reușită pe conținut;
  4. *valoare* — valoarea este greșită;
  5. *citare* — valoarea e corectă, dar nicio citare nu indică o linie-cheie.

## 7. Execuție

### 7.1 Mediu fix

Același mediu ca în experimentul 1 (PROTOCOL.md al experimentului 1, secțiunea 6.1): LM Studio 0.4.29 (Build 2), runtime GGUF CPU llama.cpp (Windows) v2.83.0, actualizările automate oprite, 8 fire CPU, GPU Offload 0, context 8192, ambele modele Q4_K_M, încărcare JIT, un singur model în memorie odată, raționamentul oprit din setări și detectat automat la fiecare apel (rulare INVALIDĂ dacă apare). La începutul fiecărei sesiuni se înregistrează versiunea LM Studio, runtime-ul și versiunea lui, numărul de fire, răspunsurile `/v1/models` și `/api/v0/models` și sistemul de operare.

### 7.2 Ordine, seed-uri, blocuri

- **Un bloc** = un model × o repetiție × cele 25 de sarcini, în ordine amestecată. Rularea principală are 6 blocuri, în ordinea 4B, 9B, 9B, 4B, 4B, 9B (ca în experimentul 1). Planurile (pilot, mini-pilot, principal) se generează o singură dată, cu seed fix, în `experiment-2/data/`.
- `seed(fază, sarcină, repetiție)` este același pentru 4B și 9B, ca rulările să formeze perechi, și diferă de toate seed-urile experimentului 1 și de la o fază la alta (verificat automat).
- **Ordinea ramurilor** (F→V sau V→F) se fixează în plan pentru fiecare rulare, amestecat, cu 12 sau 13 rulări de fiecare fel în fiecare bloc; aceeași sarcină și repetiție are aceeași ordine la ambele modele.
- Fiecare bloc începe cu un apel de încălzire neînregistrat.

### 7.3 Sesiuni, reluare, integritate

Mecanismele din experimentul 1 (secțiunea 6.3), rescrise pentru căile experimentului 2, cu trei precizări din audit: un jurnal încă inexistent este tratat ca jurnal gol (o sesiune oprită înainte de prima rulare consemnează 0 octeți); o ultimă linie incompletă se recuperează și **la sfârșitul** sesiunii, înainte de scrierea punctului de control; fiecare sesiune consemnează și SHA-256 al manifestului `experiment-2/scripts/SHA256SUMS`. Codurile de ieșire ale scriptului de rulare: 0 = sesiune normală, 1 = probleme de integritate, 2 = oprit înainte de pornire, 3 = oprit din cauza infrastructurii. În rest: reluare automată; fiecare rulare terminată se adaugă în `experiment-2/data/rulari.jsonl` și nu se repetă; integritatea (câmpuri, concordanța cu planul inclusiv ordinea ramurilor, evaluările refăcute cu oracolul pentru H0, HF și HV, secvența încercărilor) se verifică la începutul și la sfârșitul fiecărei sesiuni; punctul de control (SHA-256 și dimensiunea fișierului de date) se scrie în `experiment-2/data/sesiuni.jsonl`; o ultimă linie incompletă se mută într-un fișier `.fragment`, iar o linie coruptă în mijloc oprește rularea.

### 7.4 Rulări invalide

Ca în experimentul 1 (secțiunea 6.4): o rulare INVALIDĂ (infrastructură, raționament detectat) se reia o singură dată, la finalul blocului, cu același seed; dacă e tot invalidă, este exclusă și raportată pe model. Două rulări invalide la rând opresc sesiunea. Peste 5% rulări invalide → rezultat „afectat de infrastructură”. Erorile modelului (JSON greșit, limita de pași) sunt eșecuri, nu rulări invalide. O eroare de infrastructură în oricare ramură invalidează rularea întreagă (limită declarată, secțiunea 13).

## 8. Rezultate și reguli de decizie

### 8.1 Măsuri

- `p(celulă)` = proporția de reușite (scorarea principală); `pc(celulă)` = proporția de reușite pe conținut.
- `T(celulă)` = timpul total al celulei împărțit la numărul de reușite principale, în secunde pe reușită (eșecurile intră în cost).

### 8.2 Comparația principală: reușita

**D = p(4B-HF) − p(9B-H0)**: „adaug verificarea formatului prin cod” față de „trec la modelul mai mare”, ambele pornind de la 4B-H0.

- IC 95% prin bootstrap pe sarcini (se reeșantionează cele 25 de sarcini cu înlocuire, cu toate repetițiile lor), 10.000 de iterații, seed 20261127, intervale percentilice. Lista de reeșantionare conține **toate cele 25 de sarcini din plan**, inclusiv o sarcină care ar rămâne fără nicio rulare validă (cu zero observații); raportul distinge lipsa observațiilor de 0% reușite. Toate măsurile din secțiunile 8.2–8.5 se calculează pe **aceleași** extrageri.
- Pragul de relevanță practică: **10 puncte procentuale**.

Verdictul, în această ordine:

1. IC complet în (−10, +10) → **practic echivalente: verificarea formatului închide diferența** (se menționează semnul dacă IC exclude 0);
2. altfel, limita inferioară > 0 → **verificarea formatului câștigă**;
3. altfel, limita superioară < 0 → **modelul mai mare câștigă** (diferența nu se închide);
4. altfel → **neconcludent**; se raportează estimarea și, orientativ, numărul de sarcini necesar: n ≈ 25 × (w / w*)², unde w este semi-lățimea IC observat și w* = max(|D|, 10 − |D|).

O extragere bootstrap în care D este nedefinit (celulă fără observații) face IC nedefinit și verdictul neconcludent.

### 8.3 Comparația principală: costul în timp

**R = T(4B-HF) / T(9B-H0)**, cu IC din același bootstrap și aceleași convenții ca în experimentul 1 (secțiunea 7.3): finit/infinit = 0, infinit/finit = infinit, infinit/infinit și celula neobservată = nedefinit; o singură extragere nedefinită face IC nedefinit.

- R < 1 și IC complet sub 1 → verificarea formatului e mai ieftină pe reușită;
- R > 1 și IC complet peste 1 → modelul mai mare e mai ieftin;
- altfel → neconcludent.

### 8.4 Concluzia practică (regulă fixată dinainte)

| Reușită (8.2) | Timp (8.3) | Concluzie |
|---|---|---|
| verificarea formatului câștigă | oricare | verificarea formatului; timpul se raportează ca preț |
| modelul mai mare câștigă | oricare | modelul mai mare; timpul se raportează ca preț |
| practic echivalente | un câștigător | varianta mai ieftină |
| practic echivalente | neconcludent | nicio preferință; oricare |
| neconcludent | oricare | fără recomandare; se raportează estimările |

### 8.5 Comparații secundare confirmatorii

Înregistrate dinainte, cu aceeași regulă de decizie și același prag de 10 pp. Nu schimbă verdictul principal și nu se aplică o corecție pentru comparații multiple (declarat); fiecare se interpretează separat.

- **Dc = pc(4B-HF) − pc(9B-H0)** — D pe scorarea de conținut. Răspunde la întrebarea „diferența dintre modele e de conținut sau de format?”. Verdicte: practic echivalente / 4B-HF câștigă pe conținut / modelul mai mare câștigă pe conținut / neconcludent.
- **E = p(4B-HF) − p(4B-HV)** — verificarea formatului prin cod față de verificarea prin LLM, la 4B, pereche în aceeași rulare. Verdicte: practic echivalente / verificarea formatului câștigă / verificarea prin LLM câștigă / neconcludent.

### 8.6 Analize descriptive (fără verdict)

- toate cele 6 celule, pe ambele scorări, și pe familii de sarcini (F, C, Q);
- efectul fiecărei verificări pe fiecare model (HF − H0, HV − H0) și efectul modelului (9B-H0 − 4B-H0);
- D_HV = p(4B-HV) − p(9B-H0), comparația principală a experimentului 1, refăcută cu sufixul nou;
- verificarea formatului: câte declanșări, câte reîncercări cu răspuns nou acceptat, câte răspunsuri a reparat și câte a stricat, pe model;
- verificatorul LLM: aceleași statistici ca în experimentul 1;
- tipurile de eșec (secțiunea 6.4) pe celule, inclusiv numărul de răspunsuri fără marcaj; omisiunea prefixului în H0, pe model;
- sarcinile neinformative (secțiunea 6.1) și rezultatele pe sarcină.

### 8.7 Lățimea IC și verdictele accesibile (estimare dinainte)

Estimare din datele experimentului 1, prin bootstrap pe sarcini (orientativă):

| Scenariu | D estimat | IC 95% estimat (25 sarcini) | Verdict probabil |
|---|---|---|---|
| HF nu ajută (4B ca în experimentul 1) | −20 | [−36; −5] | modelul mai mare câștigă |
| HF repară tot formatul | +7 | [−13; +25] | neconcludent |
| Dc (doar conținut) | +4 | [−15; +23] | neconcludent |
| E, dacă HF repară tot formatul | +27 | [+11; +44] | verificarea formatului câștigă |

Semi-lățimea IC pentru D este de circa 15–19 pp la 25 de sarcini (circa 11–14 pp la 50 de sarcini, 8–10 pp la 100).

Consecințe acceptate dinainte:

- **„Practic echivalente” (diferența se închide) nu este accesibil la acest volum**: ar cere o semi-lățime sub 10 − |D|, adică circa 90 de sarcini sau mai multe la D ≈ 0 și peste 1.000 la D ≈ +7.
- „Verificarea formatului câștigă” ar cere D peste circa +19 pp.
- Designul poate deci confirma că diferența **rămâne**, dar nu poate confirma că diferența **se închide**. Dacă HF repară formatul, rezultatul cel mai probabil este „neconcludent”, cu estimarea aproape de zero, completat de verdictele pentru Dc și E. E are putere bună în ambele direcții (comparație pereche în aceeași rulare).
- „Neconcludent” este un rezultat acceptat dinainte și se publică.

### 8.8 Analiza se rulează o singură dată

`experiment-2/scripts/analiza2.py` se scrie și se îngheață înainte de rulare și se execută o singură dată. Înainte de calcul verifică: fișierele folosite din experimentul 1 și inventarul sarcinilor; fișierele experimentului 2 față de manifestul lor; faptul că toate sesiunile principale au rulat cu același manifest ca cel de acum; jurnalul identic cu ultimul punct de control; integritatea datelor. Execuția se rezervă exclusiv înainte de bootstrap (fișierul `experiment-2/rezultate/.analiza.lock`), astfel încât un al doilea proces nu poate porni analiza. Rezultatul se scrie atomic; dacă după publicarea lui `rezultate.json` lipsește rezumatul sau tabelul răspunsurilor, ele se refac din `rezultate.json` și din jurnalul validat, fără a repeta calculul statistic. Calificarea „afectat de infrastructură” apare în rezumat lângă concluzia practică.

După analiză, autorul citește manual răspunsurile (`experiment-2/rezultate/raspunsuri.md`, generat de analiză). Orice analiză decisă după vederea datelor este marcată **exploratorie**, se ține separat de rezultatele confirmatorii și nu înlocuiește verdictele de mai sus. Se publică orice rezultat, inclusiv nul.

## 9. Pilot, corectură, mini-pilot

### 9.1 Înainte de pilot

Trec toate testele automate (`experiment-2/scripts/test_*.py`): oracolul și scorările, sufixul și exemplele, regulile de decizie, fluxul complet cu un model simulat (plan, pilot, mini-pilot, înghețare, sesiuni întrerupte și reluate, erori de infrastructură, integritate, analiza o singură dată). Testele experimentului 1 trebuie să treacă în continuare.

### 9.2 Pilotul

- 25 de sarcini × 1 repetiție × 2 modele = 50 de rulări, cu seed-uri proprii; datele nu intră în analiză.
- Raportul pilotului (`experiment-2/rezultate/pilot/pilot.md`) dă, pentru fiecare model și fiecare celulă (H0, HF, HV): formatul (corect / greșit / fără răspuns) și conținutul (corect, valoare, citare, abținere, limita de pași); plus declanșările lui HF și ale verificatorului, reparate și stricate, durata estimată a rulării principale și fiecare răspuns, pentru verificarea manuală a oracolului.
- Se verifică: oracolul nu greșește (verificare de mână); nicio rulare invalidă din cauza raționamentului; tipurile de eșec pe model; durata (informativ).

### 9.3 Corectura unică

După pilot este permisă **o singură** corectură. Ea poate atinge doar: erori de oracol sau de cod, probleme de infrastructură și formulări ambigue sau defecte ale textelor văzute de model (sufixul, mesajul HF). Sarcinile, condițiile, măsurile și regulile de decizie nu se schimbă.

### 9.4 Mini-pilotul (doar dacă corectura atinge un text văzut de model)

Text văzut de model = promptul de sistem, întrebarea cu sufixul, mesajul HF, promptul verificatorului și mesajul de reîncercare.

- 25 de sarcini × 1 repetiție × 2 modele = 50 de rulări, cu seed-uri proprii, aceleași reguli; datele nu intră în analiză.
- **Pragul de „schimbare mare”, fixat dinainte:** la oricare model, în H0, numărul de răspunsuri cu formatul greșit sau numărul oricărui tip de eșec pe conținut (valoare, citare, abținere, limita de pași) diferă de pilot cu **cel puțin 5 din 25**. Calculul este automat (`analiza2.py --minipilot`). Acest prag ar fi semnalat cazul din experimentul 1 (omisiunea prefixului la 4B: 2/25 în pilot față de aproximativ 12/25 pe repetiție după corectură).
- Comparația se face doar dacă ambele faze au sesiunile închise, datele integre și câte o rulare validă pentru fiecare dintre cele 25 de sarcini, la fiecare model. Altfel pragul este declarat **neevaluabil** (contoarele se afișează doar informativ), nu „nicio schimbare”.
- Numărul răspunsurilor fără marcaj se afișează informativ; el este deja inclus în „format greșit” și nu adaugă un prag nou.
- Dacă pragul este atins, autorul alege între a reveni la textul pilotat și a îngheța textul corectat, cu limita declarată. **Nu există a doua corectură.**

### 9.5 Rezultatul pilotului și corectura unică

Pilotul (50 de rulări, 27 noiembrie 2026, 19:27–20:01 UTC, sufixul cu `[fisier.txt:Ln]` în ambele exemple; `experiment-2/data/sarcini.json` cu SHA-256 `70e864f2…16ca`) a avut 50 de rulări valide, fără erori de infrastructură și fără raționament. Fiecare verdict al oracolului a fost verificat de mână și corespunde regulilor. Durata estimată a rulării principale: circa 1,7 ore. Raportul complet: `experiment-2/rezultate/pilot/pilot.md`; datele: `experiment-2/data/pilot_rulari.jsonl`.

Pe scurt (H0, din 25): 4B 13 reușite, 9B 10; 4B a omis marcajul „RASPUNS:” într-un singur răspuns (HF l-a reparat); 9B s-a abținut („NECUNOSCUT”) la 5 sarcini care au răspuns; limita de pași: 2 rulări la 4B, 1 la 9B.

**Defectul găsit.** Toate copierile literale ale substituentului au fost la 4B, în răspunsuri de abținere: `RASPUNS: NECUNOSCUT [fisa_tehnica.txt:Ln]` (Q05), `NECUNOSCUT [depozite.txt:Ln]` (F02), plus reîncercarea HV de la C02; 9 încercări în total, toate respinse de poarta de citare („Ln” nu este un număr de linie). Cele două rulări 4B ajunse la limita de pași se explică integral prin acest defect, iar sarcina de abținere Q05 devenea practic imposibilă pentru 4B. În răspunsurile cu valoare, niciun model nu a copiat „Ln”. În experimentul 1, unde exemplul de abținere avea linia concretă `[fisier.txt:L1]`, din 66 de răspunsuri finale „NECUNOSCUT” niciunul nu a copiat literal exemplul. A treia rulare la limita de pași (9B, C01) a avut o citare combinată invalidă (`[cos.txt:L1-L2, preturi.txt:L1]`), o greșeală a modelului, nu a textului; nu s-a corectat.

**Corectura unică (aprobată de autor):** în rândul de abținere al sufixului, `[fisier.txt:Ln]` → `[fisier.txt:L1]`. Prima linie a sufixului și mesajul HF rămân neschimbate. Exemplul păstrează forma completă (regula „exemplele respectă exact formatul cerut” este verificată automat). Corectura atinge un text văzut de model, deci urmează mini-pilotul din secțiunea 9.4, cu pragul fixat dinainte; dacă pragul este atins, autorul alege între textul pilotat și textul corectat. Nu există a doua corectură.

**Mini-pilotul** (50 de rulări, 27 noiembrie 2026, 20:14–20:49 UTC, cu sufixul corectat): 50 de rulări valide, fără erori de infrastructură și fără raționament; verdictele oracolului au fost verificate de mână. Comparația cu pilotul a fost evaluabilă (ambele faze complete și integre) și **nu a atins pragul** de 5 din 25 la niciun contor (cea mai mare diferență: abținerile 4B, de la 0 la 3). Conform secțiunii 9.4, se îngheață textul corectat. Raportul: `experiment-2/rezultate/minipilot/minipilot.md`; datele: `experiment-2/data/minipilot_rulari.jsonl`.

- Defectul a dispărut: nicio copiere literală a exemplului (nici „Ln”, nici „fisier.txt”); limita de pași la 4B a scăzut de la 2 la 0, iar sarcina de abținere Q05 a fost rezolvată de ambele modele.
- Cele 3 rulări 9B ajunse la limita de pași au avut citări combinate invalide (`[camera.txt:L1-L2, parchet.txt:L1-L3]`, `[facturi.txt:L1-L3,L5]`, `[clienti.txt:L2; depozite.txt:L1]`), aceeași greșeală a modelului ca în pilot, nu un defect de text.
- Abținerile 4B au crescut de la 0 la 3 (sub prag). Nu se poate spune, cu o repetiție și seed-uri diferite, dacă exemplul concret „L1” a contribuit; se raportează ca observație și se urmărește în analiza descriptivă.

Observație fără corectură: cu sufixul nou, omisiunea marcajului la 4B a scăzut de la 35/75 (experimentul 1) la 1/23 în pilot; HF are deci puțin de reparat. Situația a fost anunțată dinainte (secțiunea 6.2) și nu justifică nicio schimbare.

## 10. Înghețare

- După corectura unică (și mini-pilot, dacă a fost cazul) se creează `experiment-2/scripts/SHA256SUMS`, cu hash-urile protocolului, scripturilor, sarcinilor și planurilor experimentului 2, și se pune tagul Git `v2.0-inghetat`.
- **Înainte de fiecare sesiune**, scriptul de rulare recalculează SHA-256:
  - pentru fișierele experimentului 1 pe care le folosește (agentul, `agent_h.py`, oracolul, sarcinile), față de `scripts/SHA256SUMS` al experimentului 1, plus **inventarul** folderelor de sarcini: niciun fișier în plus în `data/sarcini/`, iar lista de fișiere pe care o vede agentul în fiecare sarcină este exact cea înghețată. La orice diferență, refuză **orice** fază (pilot, mini-pilot, principal);
  - pentru fișierele experimentului 2, față de `experiment-2/scripts/SHA256SUMS`: la orice diferență, refuză rularea principală (pilotul și mini-pilotul rulează înainte de înghețare, cu avertisment). Rularea principală și analiza refuză și dacă manifestul s-a schimbat față de cel consemnat la sesiunile principale anterioare. Folderul de lucru al autorului nu este un repo Git, deci scripturile nu pot citi tagul; tagul `v2.0-inghetat` de pe GitHub rămâne dovada publică a versiunii înghețate.
- După tag nu se mai schimbă nimic. O problemă descoperită ulterior se raportează ca limită.

## 11. Proces

Ordinea etapelor este fixă: protocol și cod → audit unic → pilot → corectură unică (→ mini-pilot) → înghețare → rulare → analiză → citirea manuală a răspunsurilor → raport PDF. Fără calendar: fiecare etapă se face când autorul are timp.

1. Un singur audit extern (Codex), într-o singură rundă. Auditul a fost făcut pe commitul `bc7ba45`: 4 constatări blocante, 5 importante și 2 minore. La decizia autorului au fost corectate toate 11 (mini-pilotul neevaluabil la date incomplete; sarcinile din plan în bootstrap; inventarul fișierelor de sarcini; jurnalul gol, fragmentul recuperat înainte de punctul de control și codurile de ieșire; manifestul verificat la rulare și la analiză; rezervarea exclusivă a analizei și refacerea documentelor; contorul omisiunii marcajului și abținerea prin egalitate; textul „ce ar fi produs verdictul opus”, cu prioritatea echivalenței; calificarea de infrastructură în rezumat; timpul 0 al ramurii F fără reîncercare; citările `.md` în descriere). Singura ajustare față de propunerea auditorului: manifestul se verifică față de sesiunile consemnate, nu față de tagul Git (folderul de lucru nu este un repo Git). Niciuna dintre corecturi nu atinge un text văzut de model. Fiecare caz semnalat are un test automat.
2. Înghețarea înseamnă tag Git + SHA-256, fără altă infrastructură.
3. Documente: `README.md` la rădăcină (actualizat la final, cu legătura dintre cele două experimente) și câte un `PROTOCOL.md` pentru fiecare experiment. Discuția din chat nu intră în repo.
4. Orice rezultat se publică, inclusiv nul. Dacă autorul oprește experimentul înainte de final, se raportează ce există, marcat **PARȚIAL**, cu aceleași reguli de analiză.
5. Raportul final: PDF după șablonul raportului din repo-ul `test-sintaxa-prompt` (pandoc + xelatex, font Tinos): copertă „RAPORT TEHNIC DE CERCETARE”, cuprins, Abstract în engleză, apoi raportul în română de la pagină nouă.

## 12. Structura

Experimentul 1 rămâne la rădăcină, neschimbat (căile lui sunt înghețate și hash-uite). Experimentul 2 stă separat:

```
experiment-2/
  PROTOCOL.md
  scripts/
    comun2.py          căile și importul fișierelor înghețate ale experimentului 1
    sarcini2.py        experiment-2/data/sarcini.json = sarcinile exp. 1 + sufixul nou
    oracol2.py         format_ok, scorarea pe conținut, tipurile de eșec (peste oracolul exp. 1)
    agent_f.py         o rulare = H0 + ramura F + ramura V
    plan2.py           planurile (pilot, mini-pilot, principal), seed-uri, ordinea ramurilor
    ruleaza2.py        rularea pe sesiuni, cu reluare
    verifica2.py       SHA-256 (exp. 2 și fișierele folosite din exp. 1), integritatea datelor
    analiza2.py        analiza (o singură dată), pilotul, mini-pilotul
    test_oracol2.py, test_sarcini2.py, test_analiza2.py, test_cap_coada2.py
    SHA256SUMS         creat la înghețare
  data/       sarcini.json, plan_pilot.json, plan_minipilot.json, plan.json,
              pilot_rulari.jsonl, minipilot_rulari.jsonl, rulari.jsonl, sesiuni.jsonl
  rezultate/  rezultate.json, rezumat.md, raspunsuri.md, pilot/, minipilot/, raportul PDF
  raport/     sursa raportului și șablonul
```

Scripturile au nume cu sufixul „2” ca să nu se confunde, la import, cu cele ale experimentului 1.

## 13. Limite cunoscute dinainte

- Aceleași 25 de sarcini scurte, sintetice, în română, pe care s-a născut ipoteza (secțiunea 6.1); rezultatele nu se generalizează la sarcini noi, lungi sau reale.
- Două modele din generații Qwen diferite (Qwen3 și Qwen3.5), o singură cuantizare, un singur laptop, doar CPU; mărimea modelului nu poate fi separată de generație.
- Volumul permite confirmarea faptului că diferența rămâne, nu și a faptului că se închide (secțiunea 8.7).
- Promptul de sistem v0.1 conține un exemplu de citare fără prefix (secțiunea 3).
- HV păstrează slăbiciunile din experimentul 1 (secțiunea 5).
- Comparația dintre modele se face între blocuri diferite; comparațiile H0–HF–HV, în aceeași rulare.
- Ramurile rulează una după alta pe același server; ordinea alternată echilibrează, dar nu elimină, un eventual efect de cache asupra timpilor.
- O eroare de infrastructură apărută doar într-o ramură exclude rularea întreagă, deci și rezultatul H0; numărul rulărilor excluse se raportează pe model.
- Două comparații secundare confirmatorii, fără corecție pentru comparații multiple.

## 14. Decizii confirmate de autor

| Decizie | Ales | Alternativa respinsă |
|---|---|---|
| Condiții | H0, HF, HV, măsurate ramificat în aceeași rulare | doar H0 și HF (comparația cu verificarea prin LLM ar fi rămas doar față de experimentul 1, cu alt sufix) |
| Sufixul | nou, cu exemple în forma completă | cel din pilotul exp. 1 (conflict cu poarta de citare); cel corectat din exp. 1 (exemplu fără prefix) |
| Ce verifică HF | exact condiția de format a oracolului | forma întregului răspuns (ar respinge răspunsuri pe care oracolul le acceptă) |
| HV | identic cu H1 din experimentul 1 | o verificare prin LLM îmbunătățită (ar fi altă intervenție) |
| Volum | 25 sarcini × 3 repetiții, cu asimetria din 8.7 acceptată | mai multe sarcini (nu schimbă verdictele accesibile dacă HF repară formatul) |
| Sarcini | nicio excludere, nicio înlocuire | excluderea sau înlocuirea celor nerezolvate în exp. 1 |

## 15. Comenzi (Windows, PowerShell, din rădăcina repo-ului)

```powershell
# 1. Testele automate (fără LM Studio)
python -m unittest discover -s experiment-2\scripts -p "test_*.py"

# 2. Sarcinile cu sufixul nou și planurile (o singură dată; deterministe)
python experiment-2\scripts\sarcini2.py
python experiment-2\scripts\plan2.py

# 3. Pilotul și rezumatul lui
python experiment-2\scripts\ruleaza2.py --faza pilot
python experiment-2\scripts\analiza2.py --pilot

# 3b. Doar dacă corectura atinge un text văzut de model: mini-pilotul
python experiment-2\scripts\ruleaza2.py --faza minipilot
python experiment-2\scripts\analiza2.py --minipilot

# 4. Înghețarea (o singură dată), apoi tag Git v2.0-inghetat
python experiment-2\scripts\verifica2.py hash --scrie

# 5. Rularea principală, pe sesiuni (se reia automat)
python experiment-2\scripts\verifica2.py hash
python experiment-2\scripts\ruleaza2.py --faza principal

# 6. Analiza – o singură dată, după ce planul este complet
python experiment-2\scripts\analiza2.py
```
