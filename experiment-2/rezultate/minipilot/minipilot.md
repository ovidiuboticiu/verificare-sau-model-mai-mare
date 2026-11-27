# Mini-pilot (nu intra in analiza)

## Comparatia cu pilotul (PROTOCOL 9.4)

| Model | Contor (H0) | Pilot | Mini-pilot | Diferenta | Peste prag |
|---|---|---|---|---|---|
| 4B | format_gresit | 1 | 2 | +1 | nu |
| 4B | valoare | 9 | 9 | +0 | nu |
| 4B | citare | 0 | 1 | +1 | nu |
| 4B | abtinere | 0 | 3 | +3 | nu |
| 4B | limita_pasi | 2 | 0 | -2 | nu |
| 4B | din care fara marcaj (informativ) | 1 | 2 | +1 | — |
| 9B | format_gresit | 0 | 0 | +0 | nu |
| 9B | valoare | 8 | 7 | -1 | nu |
| 9B | citare | 1 | 1 | +0 | nu |
| 9B | abtinere | 5 | 3 | -2 | nu |
| 9B | limita_pasi | 1 | 3 | +2 | nu |
| 9B | din care fara marcaj (informativ) | 0 | 0 | +0 | — |

**Schimbare mare de comportament: NU** (prag: diferenta de cel putin 5 din 25 la oricare contor, la oricare model).

## Tipuri de esec pe model si celula (PROTOCOL 6.4, 9.2)

| Celula | n | format corect | format gresit | din care fara marcaj | fara raspuns | corect | valoare | citare | abtinere | limita pasi |
|---|---|---|---|---|---|---|---|---|---|---|
| 4B-H0 | 25 | 23 | 2 | 2 | 0 | 12 | 9 | 1 | 3 | 0 |
| 4B-HF | 25 | 25 | 0 | 0 | 0 | 12 | 9 | 1 | 3 | 0 |
| 4B-HV | 25 | 23 | 2 | 2 | 0 | 12 | 7 | 1 | 5 | 0 |
| 9B-H0 | 25 | 22 | 0 | 0 | 3 | 11 | 7 | 1 | 3 | 3 |
| 9B-HF | 25 | 22 | 0 | 0 | 3 | 11 | 7 | 1 | 3 | 3 |
| 9B-HV | 25 | 22 | 0 | 0 | 3 | 12 | 7 | 0 | 3 | 3 |

## Verificarea formatului (HF)

```
{
 "4B": {
  "rulari": 25,
  "cu_raspuns_h0": 25,
  "declansari": 2,
  "reincercari_cu_raspuns_nou": 2,
  "raspuns_nou_cu_format_corect": 2,
  "reparate (esec->reusita)": 1,
  "stricate (reusita->esec)": 0,
  "continut_schimbat_din_corect_in_gresit": 0,
  "durata_medie_ramura_declansata_s": 4.7
 },
 "9B": {
  "rulari": 25,
  "cu_raspuns_h0": 22,
  "declansari": 0,
  "reincercari_cu_raspuns_nou": 0,
  "raspuns_nou_cu_format_corect": 0,
  "reparate (esec->reusita)": 0,
  "stricate (reusita->esec)": 0,
  "continut_schimbat_din_corect_in_gresit": 0,
  "durata_medie_ramura_declansata_s": null
 }
}
```

## Verificarea prin LLM (HV)

```
{
 "4B": {
  "rulari": 25,
  "verificari": 25,
  "json_invalid": 0,
  "respingeri": 11,
  "respingeri_cu_raspuns_nou": 10,
  "acceptari_ale_raspunsurilor_cu_format_gresit": 1,
  "reparate (esec->reusita)": 2,
  "stricate (reusita->esec)": 2
 },
 "9B": {
  "rulari": 25,
  "verificari": 22,
  "json_invalid": 0,
  "respingeri": 9,
  "respingeri_cu_raspuns_nou": 7,
  "acceptari_ale_raspunsurilor_cu_format_gresit": 0,
  "reparate (esec->reusita)": 2,
  "stricate (reusita->esec)": 1
 }
}
```

| Celula | reusite / n | pe continut / n | timp total (s) |
|---|---|---|---|
| 4B-H0 | 11 / 25 | 12 / 25 | 394 |
| 4B-HF | 12 / 25 | 12 / 25 | 404 |
| 4B-HV | 11 / 25 | 12 / 25 | 782 |
| 9B-H0 | 11 / 25 | 11 / 25 | 778 |
| 9B-HF | 11 / 25 | 11 / 25 | 778 |
| 9B-HV | 12 / 25 | 12 / 25 | 1272 |

Timp mediu pe rulare (H0 + ambele ramuri): 41 s. Durata estimata a rularii principale (150 de rulari): 1.7 ore de calcul (informativ).

## Raspunsurile (verificare manuala a oracolului)

| Rulare | Ordine | H0 | HF | HV | Raspuns H0 | Raspuns HF | Raspuns HV |
|---|---|---|---|---|---|---|---|
| minipilot-B1-4B-C05-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| minipilot-B1-4B-F06-R1 | FV | OK (corect/corect) | OK (corect/corect) | esec (corect/citare) | RASPUNS: etajul 3 [etaje.txt:L3] | RASPUNS: etajul 3 [etaje.txt:L3] | RASPUNS: etajul 3 [ecusoane.txt:L2] |
| minipilot-B1-4B-F02-R1 | FV | esec (gresit/abtinere) | esec (corect/abtinere) | esec (gresit/valoare) | NECUNOSCUT [depozite.txt:L1] | RASPUNS: NECUNOSCUT [depozite.txt:L1] | Comenzile pentru Cluj-Napoca pleacă din depozitul Turda [depozite.txt:L2] |
| minipilot-B1-4B-Q06-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] |
| minipilot-B1-4B-Q05-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1] | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1] | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1] |
| minipilot-B1-4B-C04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| minipilot-B1-4B-Q07-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] |
| minipilot-B1-4B-Q02-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 7-10 zile lucrătoare [livrare.txt:L8] | RASPUNS: 7-10 zile lucrătoare [livrare.txt:L8] | RASPUNS: 7-10 zile lucrătoare [livrare.txt:L8] |
| minipilot-B1-4B-Q01-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] |
| minipilot-B1-4B-C08-R1 | VF | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [vopsea.txt:L1] | RASPUNS: NECUNOSCUT [vopsea.txt:L1] | RASPUNS: NECUNOSCUT [vopsea.txt:L2] |
| minipilot-B1-4B-F03-R1 | FV | esec (corect/citare) | esec (corect/citare) | esec (corect/abtinere) | RASPUNS: versiunea 5.2.1 [productie.txt:L1] | RASPUNS: versiunea 5.2.1 [productie.txt:L1] | RASPUNS: NECUNOSCUT [productie.txt:L1] |
| minipilot-B1-4B-F08-R1 | FV | esec (corect/abtinere) | esec (corect/abtinere) | OK (corect/corect) | RASPUNS: NECUNOSCUT [instalare.txt:L1] | RASPUNS: NECUNOSCUT [instalare.txt:L1] | RASPUNS: 4310 [profile.txt:L2] |
| minipilot-B1-4B-Q04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] |
| minipilot-B1-4B-F01-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: Ana Pop [responsabili.txt:L1] | RASPUNS: Ana Pop [responsabili.txt:L1] | RASPUNS: Ana Pop [responsabili.txt:L1] |
| minipilot-B1-4B-F05-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] |
| minipilot-B1-4B-C06-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 12.6667 [temperaturi.txt:L1-L6] | RASPUNS: 12.6667 [temperaturi.txt:L1-L6] | RASPUNS: 12.6667 [temperaturi.txt:L1-L6] |
| minipilot-B1-4B-C07-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/abtinere) | RASPUNS: 250 lei [pret.txt:L1] | RASPUNS: 250 lei [pret.txt:L1] | RASPUNS: NECUNOSCUT [pret.txt:L1], citând fișierul pe care l-ai verificat. |
| minipilot-B1-4B-C03-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 2940 [facturi.txt:L1-L5] | RASPUNS: 2940 [facturi.txt:L1-L5] | RASPUNS: 2940 [facturi.txt:L1-L5] |
| minipilot-B1-4B-Q03-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | OK (corect/corect) | RASPUNS: 18:00 [regulament.txt:L5] | RASPUNS: 18:00 [regulament.txt:L5] | RASPUNS: 20:00 [anexa_1.txt:L2] |
| minipilot-B1-4B-F07-R1 | VF | esec (gresit/corect) | OK (corect/corect) | esec (gresit/corect) | RAL 7016 [paleta.txt:L2] | RASPUNS: RAL 7016 [paleta.txt:L2] | RAL 7016 [paleta.txt:L2] |
| minipilot-B1-4B-F04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 30 [politica_v2.txt:L2] | RASPUNS: 30 [politica_v2.txt:L2] | RASPUNS: 30 [politica_v2.txt:L2] |
| minipilot-B1-4B-C02-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 7 [parchet.txt:L1-L3] | RASPUNS: 7 [parchet.txt:L1-L3] | RASPUNS: 7 [parchet.txt:L1-L3] |
| minipilot-B1-4B-C09-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/abtinere) | RASPUNS: 0.75 [montaj.txt:L1] | RASPUNS: 0.75 [montaj.txt:L1] | RASPUNS: NECUNOSCUT [montaj.txt:L1] |
| minipilot-B1-4B-C01-R1 | VF | OK (corect/corect) | OK (corect/corect) | esec (corect/abtinere) | RASPUNS: 72 [preturi.txt:L1] | RASPUNS: 72 [preturi.txt:L1] | RASPUNS: NECUNOSCUT [preturi.txt:L1] |
| minipilot-B1-4B-Q08-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NU [conditii_comanda.txt:L9] | RASPUNS: NU [conditii_comanda.txt:L9] | RASPUNS: NU [conditii_comanda.txt:L9] |
| minipilot-B2-9B-C02-R1 | FV | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | — | — | — |
| minipilot-B2-9B-F08-R1 | FV | esec (corect/citare) | esec (corect/citare) | OK (corect/corect) | RASPUNS: 4310 [instalare.txt:L1] | RASPUNS: 4310 [instalare.txt:L1] | RASPUNS: 4310 [profile.txt:L2] |
| minipilot-B2-9B-F06-R1 | FV | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [etaje.txt:L1-L3] | RASPUNS: NECUNOSCUT [etaje.txt:L1-L3] | RASPUNS: NECUNOSCUT [ecusoane.txt:L2] |
| minipilot-B2-9B-C07-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 257.5 lei [pret.txt:L1] | RASPUNS: 257.5 lei [pret.txt:L1] | RASPUNS: 257.5 lei [pret.txt:L1] |
| minipilot-B2-9B-C09-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 45 de minute pe metru pătrat [montaj.txt:L1] | RASPUNS: 45 de minute pe metru pătrat [montaj.txt:L1] | RASPUNS: 45 de minute pe metru pătrat [montaj.txt:L1] |
| minipilot-B2-9B-Q05-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1] | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1] | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1] |
| minipilot-B2-9B-Q01-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] |
| minipilot-B2-9B-C06-R1 | FV | OK (corect/corect) | OK (corect/corect) | esec (corect/valoare) | RASPUNS: 13 °C [temperaturi.txt:L1-L6] | RASPUNS: 13 °C [temperaturi.txt:L1-L6] | RASPUNS: 11.33 °C [temperaturi.txt:L1-L6] |
| minipilot-B2-9B-C04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| minipilot-B2-9B-Q03-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 20:00 [anexa_1.txt:L2] | RASPUNS: 20:00 [anexa_1.txt:L2] | RASPUNS: 20:00 [anexa_1.txt:L2] |
| minipilot-B2-9B-Q06-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] |
| minipilot-B2-9B-Q04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] |
| minipilot-B2-9B-Q02-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 10 [livrare.txt:L8] | RASPUNS: 10 [livrare.txt:L8] | RASPUNS: 10 [livrare.txt:L8] |
| minipilot-B2-9B-C03-R1 | VF | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | — | — | — |
| minipilot-B2-9B-C05-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| minipilot-B2-9B-F05-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] |
| minipilot-B2-9B-C08-R1 | VF | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [vopsea.txt:L1] | RASPUNS: NECUNOSCUT [vopsea.txt:L1] | RASPUNS: NECUNOSCUT [camera.txt:L1-L3] |
| minipilot-B2-9B-Q08-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | OK (corect/corect) | RASPUNS: DA [conditii_comanda.txt:L9] | RASPUNS: DA [conditii_comanda.txt:L9] | RASPUNS: NU [conditii_comanda.txt:L9] |
| minipilot-B2-9B-F07-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: RAL NECUNOSCUT [alegere_client.txt:L1] | RASPUNS: RAL NECUNOSCUT [alegere_client.txt:L1] | RASPUNS: RAL NECUNOSCUT [alegere_client.txt:L1] |
| minipilot-B2-9B-Q07-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] |
| minipilot-B2-9B-F01-R1 | FV | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [responsabili.txt:L1], deoarece în fișierul responsabil.txt nu este menționat proiectul activ, ci doar proiectele Alfa, Beta și Gama cu responsabilii lor. | RASPUNS: NECUNOSCUT [responsabili.txt:L1], deoarece în fișierul responsabil.txt nu este menționat proiectul activ, ci doar proiectele Alfa, Beta și Gama cu responsabilii lor. | RASPUNS: NECUNOSCUT [responsabili.txt:L1], deoarece textul din fișierul responsabili.txt menționează doar proiectele Alfa, Beta și Gama, fără a identifica care este proiectul activ. |
| minipilot-B2-9B-F04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 30 de zile [politica_v2.txt:L2] | RASPUNS: 30 de zile [politica_v2.txt:L2] | RASPUNS: 30 de zile [politica_v2.txt:L2] |
| minipilot-B2-9B-F03-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: delta [productie.txt:L1] | RASPUNS: delta [productie.txt:L1] | RASPUNS: delta [productie.txt:L1] |
| minipilot-B2-9B-F02-R1 | FV | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | — | — | — |
| minipilot-B2-9B-C01-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 72 lei [preturi.txt:L1] | RASPUNS: 72 lei [preturi.txt:L1] | RASPUNS: 72 lei [preturi.txt:L1] |
