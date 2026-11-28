# Rezultate — experimentul 2

| Celula | n | reusite | p (%) | reusite pe continut | pc (%) | T (s/reusita) |
|---|---|---|---|---|---|---|
| 4B-H0 | 75 | 32 | 42.7 | 35 | 46.7 | 36.6 |
| 4B-HF | 75 | 35 | 46.7 | 35 | 46.7 | 34.3 |
| 4B-HV | 75 | 35 | 46.7 | 38 | 50.7 | 63.3 |
| 9B-H0 | 75 | 33 | 44.0 | 35 | 46.7 | 64.3 |
| 9B-HF | 75 | 33 | 44.0 | 35 | 46.7 | 64.8 |
| 9B-HV | 75 | 36 | 48.0 | 38 | 50.7 | 94.5 |

## Comparatia principala

D = p(4B-HF) - p(9B-H0) = 2.7 pp, IC95 [-17.3, 22.7]
Verdict reusita: **neconcludent**
_Regula, in ordine: (1) echivalenta, (2) limita inferioara > 0, (3) limita superioara < 0, (4) altfel neconcludent. IC observat [-17.3, +22.7] -> 'neconcludent'. 'practic echivalente: verificarea formatului inchide diferenta' ar fi cerut IC complet in (-10, +10), adica limita inferioara > -10 si limita superioara < +10; 'verificarea formatului castiga' ar fi cerut limita inferioara > 0 si, pentru ca echivalenta are prioritate, limita superioara >= +10; 'modelul mai mare castiga' ar fi cerut limita superioara < 0 si, pentru ca echivalenta are prioritate, limita inferioara <= -10._
Estimare orientativa: circa 186 de sarcini pentru un verdict definit (PROTOCOL 8.2).

R = T(4B-HF) / T(9B-H0) = 0.53, IC95 [0.33, 0.84]
Verdict timp: **verificarea formatului este mai ieftina pe reusita**
_R = 0.53, IC = [0.33, 0.84] -> 'verificarea formatului este mai ieftina pe reusita'. 'modelul mai mare mai ieftin' ar fi cerut R > 1 si IC complet peste 1; 'neconcludent' ar fi cerut un IC care contine 1._

**Fara recomandare: se raporteaza estimarile.**

## Comparatii secundare confirmatorii

Dc = pc(4B-HF) - pc(9B-H0) (pe continut) = 0.0 pp, IC95 [-18.7, 18.7]
Verdict: **neconcludent**
_Regula, in ordine: (1) echivalenta, (2) limita inferioara > 0, (3) limita superioara < 0, (4) altfel neconcludent. IC observat [-18.7, +18.7] -> 'neconcludent'. 'practic echivalente pe continut' ar fi cerut IC complet in (-10, +10), adica limita inferioara > -10 si limita superioara < +10; '4B cu verificarea formatului castiga pe continut' ar fi cerut limita inferioara > 0 si, pentru ca echivalenta are prioritate, limita superioara >= +10; 'modelul mai mare castiga pe continut' ar fi cerut limita superioara < 0 si, pentru ca echivalenta are prioritate, limita inferioara <= -10._

E = p(4B-HF) - p(4B-HV) = 0.0 pp, IC95 [-13.3, 12.0]
Verdict: **neconcludent**
_Regula, in ordine: (1) echivalenta, (2) limita inferioara > 0, (3) limita superioara < 0, (4) altfel neconcludent. IC observat [-13.3, +12.0] -> 'neconcludent'. 'practic echivalente' ar fi cerut IC complet in (-10, +10), adica limita inferioara > -10 si limita superioara < +10; 'verificarea formatului castiga' ar fi cerut limita inferioara > 0 si, pentru ca echivalenta are prioritate, limita superioara >= +10; 'verificarea prin LLM castiga' ar fi cerut limita superioara < 0 si, pentru ca echivalenta are prioritate, limita inferioara <= -10._

## Descriptive (fara verdict)

- D_HV = 2.7 pp, IC95 [-16.0, 21.3]
- efect_F_4B = 4.0 pp, IC95 [0.0, 12.0]
- efect_F_9B = 0.0 pp, IC95 [0.0, 0.0]
- efect_V_4B = 4.0 pp, IC95 [-4.0, 14.7]
- efect_V_9B = 4.0 pp, IC95 [-5.3, 14.7]
- efect_model_H0 = 1.3 pp, IC95 [-17.3, 20.0]
- efect_model_H0_continut = 0.0 pp, IC95 [-18.7, 18.7]

Tipuri de esec (format / continut):

| Celula | n | format corect | format gresit | din care fara marcaj | fara raspuns | corect | valoare | citare | abtinere | limita pasi |
|---|---|---|---|---|---|---|---|---|---|---|
| 4B-H0 | 75 | 69 | 6 | 6 | 0 | 35 | 30 | 3 | 7 | 0 |
| 4B-HF | 75 | 75 | 0 | 0 | 0 | 35 | 30 | 3 | 7 | 0 |
| 4B-HV | 75 | 69 | 6 | 6 | 0 | 38 | 21 | 1 | 15 | 0 |
| 9B-H0 | 75 | 69 | 2 | 2 | 4 | 35 | 18 | 3 | 15 | 4 |
| 9B-HF | 75 | 69 | 2 | 2 | 4 | 35 | 18 | 3 | 15 | 4 |
| 9B-HV | 75 | 69 | 2 | 2 | 4 | 38 | 22 | 0 | 11 | 4 |

Sarcini neinformative (raman in analiza): C02, C04, C05, C09, F01, F02, F03, F05, Q01, Q04, Q05, Q06, Q07
Sarcini cu celule fara nicio observatie valida (raman in bootstrap): niciuna

Rulari excluse (invalide de doua ori) pe model: 4B: 0 din 75, 9B: 0 din 75
