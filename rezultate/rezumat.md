# Rezultate

| Celula | n | reusite | p (%) | T (s/reusita) |
|---|---|---|---|---|
| 4B-H0 | 75 | 10 | 13.3 | 119.4 |
| 4B-H1 | 75 | 11 | 14.7 | 186.7 |
| 9B-H0 | 75 | 26 | 34.7 | 78.5 |
| 9B-H1 | 75 | 27 | 36.0 | 138.2 |

D = p(4B-H1) - p(9B-H0) = -20.0 pp, IC95 [-36.0, -4.0]
Verdict reusita: **modelul mai mare castiga**
_Regula: 'verificarea castiga' cere limita inferioara > 0 (aici -36.0); 'modelul mai mare castiga' cere limita superioara < 0 (aici -4.0); 'practic echivalente' cere IC complet in (-10, +10) (aici [-36.0, -4.0])._

R = T(4B-H1) / T(9B-H0) = 2.38, IC95 [1.26, 9.59]
Verdict timp: **modelul mai mare este mai ieftin pe reusita**
_Regula: 'verificarea mai ieftina' cere R < 1 si IC complet sub 1; 'modelul mai ieftin' cere R > 1 si IC complet peste 1; aici R = 2.38, IC = [1.26, 9.59]._

**Recomandare: modelul mai mare (timpul se raporteaza ca pret).**

Rulari excluse (invalide de doua ori) pe model: 4B: 0 din 75, 9B: 0 din 75
