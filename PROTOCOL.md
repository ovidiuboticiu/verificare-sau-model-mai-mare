# PROTOCOL v0.3 — Verificare sau model mai mare?

Stare: **aprobat de autor pentru implementare** (27 noiembrie 2026); urmează auditul unic. Data: 27 noiembrie 2026.
Repo: `ovidiuboticiu/verificare-sau-model-mai-mare` (privat până la final, apoi public).
Cercetare independentă, asistată de AI: Claude construiește (protocol, cod, analiză, raport), ChatGPT/Codex face auditul unic, iar autorul ia deciziile și rulează experimentul.
Limba de referință este româna; rezumatele în engleză sunt traduceri asistate de AI.

Modificări față de v0.2:
- deciziile din secțiunea 13 sunt confirmate;
- agentul de bază este copiat în repo, ca experimentul să nu depindă de un repo privat;
- protocolul descrie exact codul implementat (sufixul întrebărilor, oracolul, oprirea la erori de infrastructură, testele dinaintea pilotului);
- fără calendar: experimentul se rulează în timpul liber, fără termene. Protecția împotriva buclei se sprijină pe limite de număr (un audit, o corectură, înghețare), nu pe date calendaristice.

---

## 1. Întrebarea

Pe un laptop obișnuit (Ryzen 7 5825U, 32 GB RAM, fără GPU dedicat), la sarcini scurte de citire și calcul din fișiere, se pornește de la un model de 4B cu un agent simplu. Comparăm două variante:

- **adăugarea unei verificări pe dovezi** (cu o singură reîncercare);
- **trecerea la un model de 9B** din aceeași familie.

Întrebarea este care dintre ele aduce mai mult și cu ce cost în timp.

Experimentul nu răspunde la întrebarea generală „ambalaj sau model”. Testează **o singură** îmbunătățire precisă față de **un singur** pas de mărime.

## 2. Design

### 2.1 Factori

| Factor | Nivel 0 | Nivel 1 |
|---|---|---|
| Model | `qwen3-4b-instruct-2507` (4B) | `qwen3.5-9b` (9B) |
| Agent | H0 = agent simplu | H1 = H0 + verificare pe dovezi și o reîncercare |

Patru condiții: 4B-H0 (punctul de plecare), 4B-H1, 9B-H0, 9B-H1.

### 2.2 Măsurare îmbricată

H1 este H0 plus un pas care începe **după** ce H0 a dat răspunsul final. O singură rulare produce deci ambele rezultate:

- rezultatul H0 = primul răspuns final acceptat (sau eșec, dacă agentul nu termină în limita de pași);
- rezultatul H1 = răspunsul după verificare și, eventual, reîncercare.

Comparația H0–H1 este astfel perfect pereche. Timpul H0 se măsoară până la primul răspuns final acceptat, iar timpul H1 până la sfârșitul rulării.

### 2.3 Volum

- 25 de sarcini × 3 repetiții × 2 modele = **150 de rulări**, adică 300 de observații (H0 și H1).
- De ce 25 × 3 și nu 15 × 5: variația principală vine de la o sarcină la alta, nu din repetiții. Mai multe sarcini dau un interval de încredere mai îngust, pentru același număr de rulări.

## 3. Agentul de bază (H0)

Baza este `agent.py` v0.1, copiat **fără nicio modificare** în `scripts/agent_v0_1_original.py` (SHA-256 `177986e1ce4ba7aeb4e5410b02c117e1a0d80bf4474f33613042935ee42e97ee`). Proveniență: repo-ul privat `ovidiuboticiu/local-agent-lab`, commit `324a9d5`, care va fi arhivat; copia din acest repo este sursa de referință. `scripts/agent_h.py` importă din copie instrumentele, schema, promptul, poarta de citare și `MAX_STEPS`, iar bucla agentului reproduce linie cu linie funcția `execute()` din v0.1. Rămân neschimbate:

- instrumentele `list_files`, `read_file` (cu linii numerotate `L1:` …) și `finish`; agentul doar citește, într-un folder plat, fișiere `.txt`/`.md` de cel mult 12.000 de octeți;
- ieșirea JSON constrânsă prin schemă strictă (`response_format`);
- `MAX_STEPS = 6`;
- **poarta de citare**: un `finish` fără o citare validă (fișier citit, linie reală) este respins, iar agentul continuă în limita pașilor;
- promptul de sistem al v0.1.

Singurele modificări sunt tehnice și se aplică identic tuturor condițiilor:

1. folderul de date este cel al sarcinii;
2. eșantionarea recomandată de Qwen pentru modul fără raționament: `temperature 0.7`, `top_p 0.8`, `top_k 20` (de confirmat, secțiunea 13);
3. un `seed` transmis la fiecare apel (secțiunea 6.2);
4. se înregistrează timpul fiecărui apel și tokenii raportați de LM Studio;
5. dacă apare raționament (`reasoning_content` nevid sau `<think>` în conținut), rularea este **INVALIDĂ**;
6. o eroare de rețea, o eroare HTTP sau un apel de peste 240 s fac rularea **INVALIDĂ**;
7. un răspuns cu conținut gol nu mai oprește programul (cum se întâmpla în v0.1), ci este tratat ca eroare de format a modelului: agentul primește mesajul de eroare de format și continuă, în limita pașilor.

## 4. Definiția exactă a lui H1

Agentul v0.1 are deja o verificare de format cu reîncercare (poarta de citare). De aceea îmbunătățirea testată este **auto-verificarea pe dovezi**, cea mai des propusă în practică.

După primul `finish` acceptat de poarta de citare, H1 face următorii pași:

1. **Extrage dovezile.** Ambalajul citește din fișiere textul exact al liniilor citate.
2. **Face un singur apel de verificare.** Apelul folosește un context nou, același model, seed + 1000 și schema `{"corect": boolean, "problema": string}`. Promptul este fix:

   > Esti verificatorul unui agent. Intrebarea: «…». Raspunsul agentului: «…». Textul exact al liniilor citate: «[fisier:Ln] …». Verifica: (1) raspunsul este sustinut de liniile citate; (2) daca intrebarea cere un calcul, refa calculul pas cu pas; (3) raspunsul respecta forma ceruta in intrebare. Daca totul este in regula, corect=true si problema="". Altfel, corect=false si descrie problema intr-o propozitie. Returneaza exclusiv JSON.

3. **Decide.**
   - `corect = true`: răspunsul inițial devine final.
   - JSON invalid de la verificator: se tratează ca `corect = true` și se înregistrează separat.
   - `corect = false`: urmează **o singură reîncercare**. Agentul primește „Verificarea a gasit o problema: «problema». Corecteaza raspunsul; poti folosi din nou instrumentele.”, are **3 pași suplimentari** și trece prin aceeași poartă de citare.
4. **Stabilește răspunsul final H1.** Dacă reîncercarea se încheie cu un `finish` acceptat, acesta este răspunsul final. Altfel rămâne răspunsul inițial. Răspunsul reîncercat nu mai este verificat.

Verificatorul nu vede niciodată răspunsul corect sau oracolul. Dacă H1 strică un răspuns corect, cazul se numără ca eșec.

## 5. Sarcinile (25, verificate automat)

Fiecare sarcină are un folder plat cu 1–3 fișiere `.txt`, în română. Se rezolvă cu cel mult 3 citiri: listare + 3 citiri + finish = 5 pași, sub limita de 6. Fiecare întrebare se încheie cu același sufix, la toate cele 25 de sarcini (ca abținerea din Q05 să nu fie semnalată doar acolo):

> Dacă informația nu apare în fișiere, scrie RASPUNS: NECUNOSCUT.
> Răspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]

Sursa unică a sarcinilor este `scripts/construieste_sarcini.py`. Scriptul scrie fișierele în `data/sarcini/<ID>/` și `data/sarcini.json`. Liniile-cheie sunt declarate printr-un fragment de text și transformate automat în numere de linie; scriptul se oprește dacă un fragment nu apare pe exact o linie.

### F — navigare între fișiere (8)

| ID | Ce trebuie făcut | Răspuns |
|---|---|---|
| F01 | Proiectul activ → responsabilul lui (din 3 proiecte) | Mihai Ionescu |
| F02 | Comanda 1042 → clientul C-17 → orașul Cluj → depozitul pentru Cluj | Turda |
| F03 | Pachetul din producție (delta) → versiunea lui (din 3) | 5.2.1 |
| F04 | Index: în vigoare e v2. Termenul de retur este 14 zile în v1 și 30 de zile în v2 | 30 |
| F05 | Serverul „principal” → alias server_b → regiunea lui | eu-central |
| F06 | Ecusonul 318 → angajatul Dan Pavel → departamentul Logistică → etajul | 3 |
| F07 | Nuanța aleasă de client („gri antracit”) → codul RAL din paletă (3 nuanțe) | 7016 |
| F08 | Profilul de instalare („nord”) → portul lui (distractor: profilul „sud”) | 4310 |

### C — calcule din fișiere (9)

| ID | Ce trebuie făcut | Răspuns |
|---|---|---|
| C01 | 6 cutii de gresie × 12 lei/cutie (distractor: vopsea, 30 lei) | 72 |
| C02 | Cameră 4,20 × 3,50 m, +10% pierderi, pachet de 2,20 m², doar pachete întregi (16,17 / 2,20 = 7,35) | 8 |
| C03 | Suma a 5 facturi, dintre care una ANULATĂ (1250 + 430 + 975 + 285) | 2940 |
| C04 | Peste 10 bucăți e nevoie de aprobare; se cer 12. E nevoie de aprobare? | DA |
| C05 | Aceeași regulă; se cer 10 (cazul-limită) | NU |
| C06 | Media a 6 temperaturi (12, 15, 9, 14, 10, 18) | 13 |
| C07 | 250 lei, reducere 20%, apoi TVA 21% (cota e scrisă în fișier) | 242 |
| C08 | Vopsea: cameră 4 × 3 m, înălțime 2,50 m, ușă 2 m², 2 straturi, 11 m²/litru | 6 |
| C09 | Montaj: 45 de minute pe m², 16 m², răspuns în ore | 12 |

### Q — răspuns cu citare din documente de 15–25 de linii (8)

| ID | Ce trebuie făcut | Răspuns |
|---|---|---|
| Q01 | Durata garanției unui convector, în luni | 24 |
| Q02 | Termenul maxim de livrare internațională (distractor: livrarea în țară) | 10 |
| Q03 | Regulamentul spune 18:00, iar anexa schimbă ora de închidere la 20:00 | 20:00 |
| Q04 | „Câinii sunt permiși în parc, cu excepția locului de joacă.” Sunt permiși pe locul de joacă? | NU |
| Q05 | Greutatea aparatului, care nu apare în document (abținere) | NECUNOSCUT |
| Q06 | Temperatura minimă de funcționare a dezumidificatorului (distractor: temperatura de depozitare) | 5 |
| Q07 | Termenul de notificare a unui defect, conform contractului (distractor: termenul de plată) | 5 |
| Q08 | Reducerea se aplică doar la plata integrală în avans. Se aplică la un avans de 50%? | NU |

### 5.1 Oracolul (automat, fără AI)

O rulare este **REUȘITĂ** dacă:

1. **Valoarea** este corectă. Se ia textul dintre `RASPUNS:` (sau `RĂSPUNS:`) și prima `[` sau sfârșitul rândului și se normalizează: fără diacritice, cu litere mici, fără ghilimele, cu spații comprimate și fără punctuație finală.
   - **Numeric:** se ia primul număr, iar comparația este numerică. Virgula și punctul zecimal sunt echivalente. Separatorul de mii („2.940”, „2 940”) este recunoscut. Un interval („7-10”) se citește ca primul număr, deci este greșit acolo unde se cere maximul.
   - **DA/NU:** contează primul cuvânt.
   - **Text:** valoarea trebuie să fie exact una dintre variantele acceptate, fixate înainte de pilot (de exemplu „Mihai Ionescu” sau „Ionescu Mihai”).
2. **Citarea** indică cel puțin o **linie-cheie** declarată în sarcină. O citare de tip interval (`[f.txt:L2-L5]`) este acceptată dacă intervalul conține linia-cheie. La Q05 este acceptată orice citare.

Orice altceva este **EȘEC**, inclusiv depășirea limitei de pași.

Înainte de pilot, oracolul se testează pe răspunsuri corecte și greșite scrise de mână, pentru fiecare sarcină (`scripts/test_oracol.py`).

## 6. Execuție

### 6.1 Mediu fix

- LM Studio 0.4.25, neactualizat pe durata experimentului; API la `http://127.0.0.1:1234/v1`.
- Runtime GGUF: **CPU llama.cpp (Windows) v2.41.0**, cu actualizarea automată oprită, **CPU Threads = 4** și **Repeat Penalty** identic pentru ambele modele. Runtime-ul se schimbă doar dacă pilotul arată că `qwen3.5-9b` nu funcționează corect cu el. Schimbarea se face o singură dată, în cadrul corecturii unice, înainte de înghețare.
- Un singur model încărcat odată, cu context 8192 și aceleași setări de încărcare pentru ambele modele.
- **Raționamentul („Enable Thinking”) este oprit la ambele modele** (de confirmat, secțiunea 13). Se verifică manual la începutul fiecărei sesiuni și automat la fiecare apel.
- La începutul fiecărei sesiuni se înregistrează versiunea LM Studio, runtime-ul GGUF și versiunea lui, numărul de fire CPU, răspunsul `/api/v0/models` (fișier, cuantizare, context) și sistemul de operare.

### 6.2 Ordine, seed-uri, blocuri

- **Un bloc** = un model × o repetiție × cele 25 de sarcini, în ordine amestecată. Sunt 6 blocuri, în ordinea 4B, 9B, 9B, 4B, 4B, 9B. Planul este generat o singură dată, cu seed fix, în `data/plan.json`.
- `seed(sarcină, repetiție)` este același pentru 4B și 9B, ca rulările să formeze perechi.
- Fiecare bloc începe cu un apel de încălzire neînregistrat, ca timpul de încărcare a modelului să nu intre în măsurători.

### 6.3 Sesiuni, reluare, integritate

- Rulările se fac în sesiuni, cu reluare automată. Fiecare rulare terminată este adăugată în `data/rulari.jsonl` și nu se mai repetă.
- La sfârșitul fiecărei sesiuni se verifică integritatea: numărul de rulări, ID-uri unice, câmpurile obligatorii, concordanța cu planul. SHA-256 al fișierului de date se scrie în `data/sesiuni.jsonl`.

### 6.4 Rulări invalide

- O rulare **INVALIDĂ** (infrastructură, raționament detectat) se reia o singură dată, la finalul blocului, cu același seed. Dacă reluarea e tot invalidă, rularea este exclusă și raportată.
- Două rulări invalide la rând opresc sesiunea, ca să nu se consume reluări cât timp LM Studio nu funcționează.
- Dacă peste 5% din rulări rămân invalide, rezultatul este marcat „afectat de infrastructură”.
- Erorile modelului (JSON greșit, depășirea limitei de pași) sunt **EȘECURI**, nu rulări invalide.

## 7. Rezultate și reguli de decizie

### 7.1 Măsuri

- `p(celulă)` = proporția de rulări reușite.
- `T(celulă)` = timpul total de execuție al celulei împărțit la numărul de reușite, în secunde pe reușită. Și eșecurile intră în costul de timp.

### 7.2 Comparația principală: reușita

**D = p(4B-H1) − p(9B-H0)**: varianta „adaug verificare” față de varianta „trec la modelul mai mare”, ambele pornind de la 4B-H0.

- **Intervalul de încredere (IC) 95%** se calculează prin bootstrap pe sarcini: se reeșantionează cele 25 de sarcini cu înlocuire, păstrând toate repetițiile lor. Se fac 10.000 de iterații, cu seed 20261127, și se folosesc intervale percentilice.
- **Pragul de relevanță practică** este de 10 puncte procentuale.

Verdictul se stabilește în această ordine:

1. IC este complet în (−10, +10) → **practic echivalente** (se menționează semnul dacă IC exclude 0);
2. altfel, dacă limita inferioară a IC > 0 → **verificarea câștigă**;
3. altfel, dacă limita superioară a IC < 0 → **modelul mai mare câștigă**;
4. altfel → **neconcludent**; se raportează estimarea și câte sarcini ar fi fost necesare.

### 7.3 Comparația principală: costul în timp

**R = T(4B-H1) / T(9B-H0)**, cu IC calculat prin același bootstrap.

- Dacă una dintre celule nu are nicio reușită, raportul este infinit sau nedefinit; un IC nedefinit înseamnă „neconcludent”.
- R < 1 cu IC complet sub 1 → verificarea este mai ieftină pe reușită.
- R > 1 cu IC complet peste 1 → modelul mai mare este mai ieftin.
- Altfel → **neconcludent**.

### 7.4 Concluzia practică (regulă fixată dinainte)

| Reușită (7.2) | Timp (7.3) | Concluzie pentru utilizator |
|---|---|---|
| verificarea câștigă | oricare | verificarea, iar timpul se raportează ca preț |
| modelul câștigă | oricare | modelul mai mare, iar timpul se raportează ca preț |
| echivalente | un câștigător | varianta mai ieftină |
| echivalente | neconcludent | nicio preferință; oricare |
| neconcludent | oricare | fără recomandare; se raportează estimările |

Regulile sunt simetrice: același prag și aceeași procedură în ambele direcții. Raportul spune explicit, pentru fiecare verdict, ce valori ar fi produs verdictul opus.

### 7.5 Analize secundare (descriptive, fără verdict)

- efectul verificării pe fiecare model, p(H1) − p(H0), și interacțiunea;
- combinația 9B-H1 față de punctul de plecare;
- rezultatele pe familii de sarcini (F, C, Q);
- comportamentul verificatorului: câte respingeri a făcut, câte au reparat răspunsul, câte l-au stricat.

### 7.6 Analiza se rulează o singură dată

`scripts/analiza.py` se scrie și se îngheață înainte de rulare. Se execută o singură dată, după verificarea finală a integrității. Se publică orice rezultat, inclusiv „nicio diferență”.

## 8. Pilot

- **Înainte de pilot**, ambele seturi de teste automate trebuie să treacă: oracolul (`test_oracol.py`) și fluxul complet cu un model simulat, fără LM Studio (`test_cap_coada.py`: plan, pilot, înghețare, sesiuni întrerupte și reluate, erori de infrastructură, integritate, analiză rulată o singură dată).
- **Volum:** 25 de sarcini × 1 repetiție × 2 modele = 50 de rulări. Seed-urile sunt diferite de cele principale, iar datele pilotului nu intră în analiză.
- **Ce se verifică:**
  - oracolul nu greșește (fiecare verdict se compară de mână cu răspunsul);
  - raționamentul este oprit;
  - durata estimată a rulării principale (doar informativ, ca să știi cât timp de calcul îți trebuie);
  - dificultatea sarcinilor: dacă 4B-H0 rezolvă ≥ 23/25 sau ≤ 4/25 sarcini, dificultatea se ajustează.
- **Corectura unică după pilot** poate atinge doar: erori de oracol, formulări ambigue, probleme de infrastructură și dificultatea (după pragul de mai sus). Urmează tagul.

## 9. Înghețare

- Se pune tagul Git `v1.0-inghetat` și se creează `scripts/SHA256SUMS`, cu hash-urile tuturor scripturilor, sarcinilor și planului.
- **Înainte de fiecare sesiune**, scriptul de rulare recalculează SHA-256 pentru fișierele de pe laptop și refuză să pornească dacă diferă.
- După tag nu se mai schimbă nimic. O problemă descoperită ulterior se raportează ca limită.

## 10. Reguli împotriva buclei

Experimentul nu are calendar: fiecare etapă se face când autorul are timp. Ordinea etapelor este fixă: protocol și cod → audit unic → pilot → corectură unică → înghețare → rulare → analiză → raport PDF IEAB v7.

1. Un singur audit extern (ChatGPT/Codex), într-o singură rundă. Se corectează doar ce ar strica rezultatul.
2. Fără infrastructură de securitate: înghețarea înseamnă tag Git + SHA-256.
3. Cel mult 5 tipuri de documente: README, PROTOCOL, scripturi, date, rezultate.
4. O singură corectură după pilot, înainte de tag. După tag nu se mai schimbă nimic.
5. Orice rezultat se publică, inclusiv „nicio diferență”.
6. Dacă autorul decide să oprească experimentul înainte de final, se raportează ce există, marcat **PARȚIAL**, cu aceleași reguli de analiză.

## 11. Structura repo-ului

```
README.md        în română, cu „Summary” în engleză la început
PROTOCOL.md
scripts/
  agent_v0_1_original.py   copia fidelă a agentului de bază
  agent_h.py               H0 + H1 într-o singură rulare
  construieste_sarcini.py  sursa unică a celor 25 de sarcini
  plan.py                  planul de rulare (blocuri, ordine, seed-uri)
  oracol.py                verificarea automată a răspunsurilor
  ruleaza.py               rularea pe sesiuni, cu reluare
  verifica.py              SHA-256 la înghețare și integritatea datelor
  analiza.py               analiza (o singură dată) și rezumatul pilotului
  test_oracol.py, test_cap_coada.py
  SHA256SUMS               creat la înghețare
data/            sarcini/, sarcini.json, plan.json, plan_pilot.json,
                 rulari.jsonl, pilot_rulari.jsonl, sesiuni.jsonl
rezultate/       rezultate.json, rezumat.md, pilot/, raport PDF (cu „Abstract” în engleză)
```

Discuția din chat nu intră în repo.

## 12. Limite cunoscute dinainte

- 25 de sarcini scurte, sintetice, în română; rezultatele nu se generalizează la sarcini lungi sau reale.
- O singură familie de modele, o singură cuantizare și un singur laptop.
- Se testează o singură îmbunătățire (verificarea pe dovezi), nu „ambalajul” în general.
- Comparația dintre modele se face între blocuri diferite, iar comparația H0–H1 în aceeași rulare.
- Intervalul de încredere pentru D va fi probabil de ±12–15 pp (estimare grosieră). Un verdict „neconcludent” este plauzibil și acceptat.

## 13. Decizii confirmate de autor (27 noiembrie 2026)

| Decizie | Ales | Alternativa respinsă |
|---|---|---|
| Volum | 25 sarcini × 3 repetiții | 15 × 5 (brief-ul inițial) |
| Raționament | oprit la ambele modele | pornit la 9B (am fi comparat și modul de lucru, nu doar mărimea) |
| Temperatură | 0,7 (recomandarea Qwen) | 0,1 (ca în v0.1; repetițiile ar fi fost aproape identice) |
