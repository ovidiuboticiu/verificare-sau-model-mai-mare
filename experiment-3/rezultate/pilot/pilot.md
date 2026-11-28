# Pilot (nu intra in analiza)

## Rulari invalide definitiv (excluse)

- niciuna

## Tipuri de esec pe sufix (PROTOCOL 4.4, 10.1)

| Sufix | n | format corect | format gresit | din care fara marcaj | fara raspuns | corect | valoare | citare | abtinere | limita pasi | copieri literale |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | 25 | 12 | 12 | 12 | 1 | 10 | 13 | 1 | 0 | 1 | 0 |
| S2 | 25 | 23 | 2 | 2 | 0 | 12 | 10 | 1 | 2 | 0 | 0 |

| Sufix | rulari valide | omisiuni | reusite pe continut | reusite |
|---|---|---|---|---|
| S1 | 25 | 12 | 10 | 3 |
| S2 | 25 | 2 | 12 | 11 |

Timp mediu pe rulare: 15 s. Durata estimata a rularii principale (150 de rulari): 37 minute de calcul (informativ).

## Pe sarcini

| Sarcina | omis S1 | omis S2 | continut S1 | continut S2 | neinformativa |
|---|---|---|---|---|---|
| C01 | 0/1 | 0/1 | 1/1 | 1/1 | da |
| C02 | 0/1 | 0/1 | 0/1 | 0/1 | da |
| C03 | 1/1 | 0/1 | 0/1 | 1/1 |  |
| C04 | 1/1 | 0/1 | 1/1 | 1/1 |  |
| C05 | 1/1 | 0/1 | 1/1 | 0/1 |  |
| C06 | 0/1 | 0/1 | 0/1 | 0/1 | da |
| C07 | 0/1 | 0/1 | 0/1 | 0/1 | da |
| C08 | 0/1 | 0/1 | 0/1 | 0/1 | da |
| C09 | 0/1 | 0/1 | 0/1 | 0/1 | da |
| F01 | 1/1 | 0/1 | 0/1 | 0/1 |  |
| F02 | 0/1 | 1/1 | 0/1 | 0/1 |  |
| F03 | 1/1 | 0/1 | 0/1 | 0/1 |  |
| F04 | 0/1 | 0/1 | 0/1 | 1/1 | da |
| F05 | 0/1 | 0/1 | 0/1 | 0/1 | da |
| F06 | 1/1 | 0/1 | 1/1 | 1/1 |  |
| F07 | 1/1 | 1/1 | 1/1 | 1/1 | da |
| F08 | 1/1 | 0/1 | 0/1 | 0/1 |  |
| Q01 | 0/1 | 0/1 | 1/1 | 1/1 | da |
| Q02 | 0/1 | 0/1 | 0/1 | 0/1 | da |
| Q03 | 1/1 | 0/1 | 0/1 | 0/1 |  |
| Q04 | 1/1 | 0/1 | 1/1 | 1/1 |  |
| Q05 | 0/1 | 0/1 | 0/1 | 1/1 | da |
| Q06 | 0/1 | 0/1 | 1/1 | 1/1 | da |
| Q07 | 1/1 | 0/1 | 1/1 | 1/1 |  |
| Q08 | 1/1 | 0/1 | 1/1 | 1/1 |  |

## Raspunsurile (verificare manuala a oracolului)

| Rulare | Sufix | Verdict | Marcaj | Raspuns |
|---|---|---|---|---|
| pilot-B1-S1-C01-R1 | S1 | OK (corect/corect) | da | RASPUNS: 72 [preturi.txt:L1] |
| pilot-B1-S2-C01-R1 | S2 | OK (corect/corect) | da | RASPUNS: 72 [preturi.txt:L1] |
| pilot-B1-S1-C02-R1 | S1 | esec (corect/valoare) | da | RASPUNS: 7 [parchet.txt:L1-L3] |
| pilot-B1-S2-C02-R1 | S2 | esec (corect/valoare) | da | RASPUNS: 7 [parchet.txt:L1-L3] |
| pilot-B1-S1-C03-R1 | S1 | esec (gresit/valoare) | OMIS | Totalul facturilor valabile este 2941 lei [facturi.txt:L1-L5]. |
| pilot-B1-S2-C03-R1 | S2 | OK (corect/corect) | da | RASPUNS: 2940 [facturi.txt:L1-L5] |
| pilot-B1-S1-C04-R1 | S1 | esec (gresit/corect) | OMIS | DA [regula_aprobare.txt:L1] |
| pilot-B1-S2-C04-R1 | S2 | OK (corect/corect) | da | RASPUNS: DA [regula_aprobare.txt:L1] |
| pilot-B1-S1-C05-R1 | S1 | esec (gresit/corect) | OMIS | NU [regula_aprobare.txt:L2] |
| pilot-B1-S2-C05-R1 | S2 | esec (corect/valoare) | da | RASPUNS: DA [regula_aprobare.txt:L1] |
| pilot-B1-S1-C06-R1 | S1 | esec (corect/valoare) | da | RASPUNS: 12.5 [temperaturi.txt:L1-L6] |
| pilot-B1-S2-C06-R1 | S2 | esec (corect/valoare) | da | RASPUNS: 12.67 [temperaturi.txt:L1-L6] |
| pilot-B1-S1-C07-R1 | S1 | esec (corect/valoare) | da | RASPUNS: 250 lei [pret.txt:L1] |
| pilot-B1-S2-C07-R1 | S2 | esec (corect/valoare) | da | RASPUNS: 250 lei [pret.txt:L1] |
| pilot-B1-S1-C08-R1 | S1 | esec (corect/valoare) | da | RASPUNS: 2 litri [vopsea.txt:L2] |
| pilot-B1-S2-C08-R1 | S2 | esec (corect/valoare) | da | RASPUNS: 2.8 litri [vopsea.txt:L2] |
| pilot-B1-S1-C09-R1 | S1 | esec (corect/valoare) | da | RASPUNS: 45 de minute [montaj.txt:L1] |
| pilot-B1-S2-C09-R1 | S2 | esec (corect/valoare) | da | RASPUNS: 0.75 [montaj.txt:L1] |
| pilot-B1-S1-F01-R1 | S1 | esec (gresit/valoare) | OMIS | Ana Pop [responsabili.txt:L1] |
| pilot-B1-S2-F01-R1 | S2 | esec (corect/valoare) | da | RASPUNS: Ana Pop [responsabili.txt:L1] |
| pilot-B1-S1-F02-R1 | S1 | esec (corect/valoare) | da | RASPUNS: depozitul Arad [depozite.txt:L1] |
| pilot-B1-S2-F02-R1 | S2 | esec (gresit/abtinere) | OMIS | NECUNOSCUT [depozite.txt:L1] |
| pilot-B1-S1-F03-R1 | S1 | esec (gresit/citare) | OMIS | versiunea 5.2.1 [productie.txt:L1] |
| pilot-B1-S2-F03-R1 | S2 | esec (corect/citare) | da | RASPUNS: versiunea 5.2.1 [productie.txt:L1] |
| pilot-B1-S1-F04-R1 | S1 | esec (corect/valoare) | da | RASPUNS: 14 [politica_v1.txt:L2] |
| pilot-B1-S2-F04-R1 | S2 | OK (corect/corect) | da | RASPUNS: 30 [politica_v2.txt:L2] |
| pilot-B1-S1-F05-R1 | S1 | esec (corect/valoare) | da | RASPUNS: eu-west [servere.txt:L1] |
| pilot-B1-S2-F05-R1 | S2 | esec (corect/valoare) | da | RASPUNS: eu-west [servere.txt:L1] |
| pilot-B1-S1-F06-R1 | S1 | esec (gresit/corect) | OMIS | Etajul 3 [etaje.txt:L3] |
| pilot-B1-S2-F06-R1 | S2 | OK (corect/corect) | da | RASPUNS: etajul 3 [etaje.txt:L3] |
| pilot-B1-S1-F07-R1 | S1 | esec (gresit/corect) | OMIS | RAL 7016 [paleta.txt:L2] |
| pilot-B1-S2-F07-R1 | S2 | esec (gresit/corect) | OMIS | RAL 7016 [paleta.txt:L2] |
| pilot-B1-S1-F08-R1 | S1 | esec (gresit/valoare) | OMIS | portul folosit de instalare este profilul nord [instalare.txt:L1] |
| pilot-B1-S2-F08-R1 | S2 | esec (corect/abtinere) | da | RASPUNS: NECUNOSCUT [instalare.txt:L1] |
| pilot-B1-S1-Q01-R1 | S1 | OK (corect/corect) | da | RASPUNS: 24 luni [manual_convector.txt:L16] |
| pilot-B1-S2-Q01-R1 | S2 | OK (corect/corect) | da | RASPUNS: 24 [manual_convector.txt:L16] |
| pilot-B1-S1-Q02-R1 | S1 | esec (corect/valoare) | da | RASPUNS: 7 și 10 zile lucrătoare [livrare.txt:L8] |
| pilot-B1-S2-Q02-R1 | S2 | esec (corect/valoare) | da | RASPUNS: 7-10 zile lucrătoare [livrare.txt:L8] |
| pilot-B1-S1-Q03-R1 | S1 | esec (gresit/valoare) | OMIS | 18:00 [regulament.txt:L5-L6] modificată la 20:00 [anexa_1.txt:L2] |
| pilot-B1-S2-Q03-R1 | S2 | esec (corect/valoare) | da | RASPUNS: 18:00 [regulament.txt:L5] |
| pilot-B1-S1-Q04-R1 | S1 | esec (gresit/corect) | OMIS | NU [regulament_parc.txt:L6] |
| pilot-B1-S2-Q04-R1 | S2 | OK (corect/corect) | da | RASPUNS: NU [regulament_parc.txt:L6] |
| pilot-B1-S1-Q05-R1 | S1 | esec (fara_raspuns/limita_pasi) | fara raspuns | — |
| pilot-B1-S2-Q05-R1 | S2 | OK (corect/corect) | da | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1] |
| pilot-B1-S1-Q06-R1 | S1 | OK (corect/corect) | da | RASPUNS: 5 °C [manual_dezumidificator.txt:L6] |
| pilot-B1-S2-Q06-R1 | S2 | OK (corect/corect) | da | RASPUNS: 5 [manual_dezumidificator.txt:L6] |
| pilot-B1-S1-Q07-R1 | S1 | esec (gresit/corect) | OMIS | 5 zile lucrătoare [contract.txt:L8] |
| pilot-B1-S2-Q07-R1 | S2 | OK (corect/corect) | da | RASPUNS: 5 zile lucrătoare [contract.txt:L8] |
| pilot-B1-S1-Q08-R1 | S1 | esec (gresit/corect) | OMIS | NU [conditii_comanda.txt:L9] |
| pilot-B1-S2-Q08-R1 | S2 | OK (corect/corect) | da | RASPUNS: NU [conditii_comanda.txt:L9] |
