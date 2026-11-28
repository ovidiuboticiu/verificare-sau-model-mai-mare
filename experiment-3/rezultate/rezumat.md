# Rezultate — experimentul 3

| Sufix | n | omisiuni | O (%) | reusite pe continut | pc (%) | reusite | p (%) |
|---|---|---|---|---|---|---|---|
| S1 | 75 | 36 | 48.0 | 29 | 38.7 | 9 | 12.0 |
| S2 | 75 | 6 | 8.0 | 35 | 46.7 | 32 | 42.7 |

## Masura principala

dO = O(S1) - O(S2) = 40.0 pp, IC95 [16.0, 64.0]
Verdict: **sufixul experimentului 1 creste omisiunea prefixului**
_Regula, in ordine: (1) practic fara efect, (2) limita inferioara > 0, (3) limita superioara < 0, (4) altfel neconcludent. IC observat [+16.0, +64.0] -> 'sufixul experimentului 1 creste omisiunea prefixului'. 'practic fara efect: sufixul nu schimba relevant omisiunea prefixului' ar fi cerut IC complet in (-10, +10), adica limita inferioara > -10 si limita superioara < +10; 'sufixul experimentului 1 scade omisiunea prefixului' ar fi cerut limita superioara < 0 si, pentru ca echivalenta are prioritate, limita inferioara <= -10; 'neconcludent' ar fi cerut un IC care contine 0 si iese din (-10, +10)._

## Masura secundara confirmatorie

dC = pc(S1) - pc(S2) = -8.0 pp, IC95 [-22.7, 4.0]
Verdict: **neconcludent**
_Regula, in ordine: (1) practic fara efect, (2) limita inferioara > 0, (3) limita superioara < 0, (4) altfel neconcludent. IC observat [-22.7, +4.0] -> 'neconcludent'. 'practic fara efect asupra reusitei pe continut' ar fi cerut IC complet in (-10, +10), adica limita inferioara > -10 si limita superioara < +10; 'sufixul experimentului 1 creste reusita pe continut' ar fi cerut limita inferioara > 0 si, pentru ca echivalenta are prioritate, limita superioara >= +10; 'sufixul experimentului 1 scade reusita pe continut' ar fi cerut limita superioara < 0 si, pentru ca echivalenta are prioritate, limita inferioara <= -10._

## Descriptive (fara verdict)

- dP = -30.7, IC95 [-48.0, -13.3]
- dO_cu_raspuns = 43.4, IC95 [21.8, 65.6]
- O_S1 = 48.0, IC95 [28.0, 68.0]
- O_S2 = 8.0, IC95 [0.0, 20.0]
- pc_S1 = 38.7, IC95 [21.3, 57.3]
- pc_S2 = 46.7, IC95 [28.0, 65.3]
- p_S1 = 12.0, IC95 [0.0, 24.0]
- p_S2 = 42.7, IC95 [24.0, 61.3]
- omisiunea intre rularile cu raspuns, S1: 36/70 = 51.4%
- omisiunea intre rularile cu raspuns, S2: 6/75 = 8.0%

Perechi (sarcina, repetitie) cu ambele rulari valide: 75; omisiune la ambele 3, doar la S1 33, doar la S2 3, la niciunul 36.

Tipuri de esec (format / continut):

| Sufix | n | format corect | format gresit | din care fara marcaj | fara raspuns | corect | valoare | citare | abtinere | limita pasi | copieri literale |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | 75 | 34 | 36 | 36 | 5 | 29 | 36 | 5 | 0 | 5 | 0 |
| S2 | 75 | 69 | 6 | 6 | 0 | 35 | 29 | 3 | 8 | 0 | 0 |

Sarcini neinformative pentru omisiune (raman in analiza): C01, C02, C06, C07, C08, C09, F04, F05, F07, Q01, Q02, Q05, Q06
Sarcini cu un sufix fara nicio observatie valida (raman in bootstrap): niciuna

Rulari excluse (invalide de doua ori) pe sufix: S1: 0 din 75, S2: 0 din 75

## Pe sarcini

| Sarcina | omis S1 | omis S2 | continut S1 | continut S2 | neinformativa |
|---|---|---|---|---|---|
| C01 | 0/3 | 0/3 | 3/3 | 3/3 | da |
| C02 | 0/3 | 0/3 | 0/3 | 0/3 | da |
| C03 | 3/3 | 0/3 | 2/3 | 1/3 |  |
| C04 | 3/3 | 0/3 | 3/3 | 3/3 |  |
| C05 | 3/3 | 0/3 | 2/3 | 0/3 |  |
| C06 | 0/3 | 0/3 | 0/3 | 0/3 | da |
| C07 | 0/3 | 0/3 | 0/3 | 0/3 | da |
| C08 | 0/3 | 0/3 | 0/3 | 1/3 | da |
| C09 | 0/3 | 0/3 | 0/3 | 0/3 | da |
| F01 | 3/3 | 0/3 | 0/3 | 0/3 |  |
| F02 | 0/3 | 3/3 | 0/3 | 0/3 |  |
| F03 | 3/3 | 0/3 | 0/3 | 0/3 |  |
| F04 | 0/3 | 0/3 | 0/3 | 3/3 | da |
| F05 | 0/3 | 0/3 | 0/3 | 0/3 | da |
| F06 | 3/3 | 0/3 | 1/3 | 3/3 |  |
| F07 | 3/3 | 3/3 | 3/3 | 3/3 | da |
| F08 | 3/3 | 0/3 | 0/3 | 0/3 |  |
| Q01 | 0/3 | 0/3 | 3/3 | 3/3 | da |
| Q02 | 0/3 | 0/3 | 0/3 | 0/3 | da |
| Q03 | 3/3 | 0/3 | 0/3 | 0/3 |  |
| Q04 | 3/3 | 0/3 | 3/3 | 3/3 |  |
| Q05 | 0/3 | 0/3 | 0/3 | 3/3 | da |
| Q06 | 0/3 | 0/3 | 3/3 | 3/3 | da |
| Q07 | 3/3 | 0/3 | 3/3 | 3/3 |  |
| Q08 | 3/3 | 0/3 | 3/3 | 3/3 |  |
