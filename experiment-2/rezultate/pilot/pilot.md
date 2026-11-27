# Pilot (nu intra in analiza)

## Tipuri de esec pe model si celula (PROTOCOL 6.4, 9.2)

| Celula | n | format corect | format gresit | din care fara marcaj | fara raspuns | corect | valoare | citare | abtinere | limita pasi |
|---|---|---|---|---|---|---|---|---|---|---|
| 4B-H0 | 25 | 22 | 1 | 1 | 2 | 14 | 9 | 0 | 0 | 2 |
| 4B-HF | 25 | 23 | 0 | 0 | 2 | 14 | 9 | 0 | 0 | 2 |
| 4B-HV | 25 | 22 | 1 | 1 | 2 | 15 | 7 | 0 | 1 | 2 |
| 9B-H0 | 25 | 24 | 0 | 0 | 1 | 10 | 8 | 1 | 5 | 1 |
| 9B-HF | 25 | 24 | 0 | 0 | 1 | 10 | 8 | 1 | 5 | 1 |
| 9B-HV | 25 | 24 | 0 | 0 | 1 | 11 | 8 | 1 | 4 | 1 |

## Verificarea formatului (HF)

```
{
 "4B": {
  "rulari": 25,
  "cu_raspuns_h0": 23,
  "declansari": 1,
  "reincercari_cu_raspuns_nou": 1,
  "raspuns_nou_cu_format_corect": 1,
  "reparate (esec->reusita)": 1,
  "stricate (reusita->esec)": 0,
  "continut_schimbat_din_corect_in_gresit": 0,
  "durata_medie_ramura_declansata_s": 4.7
 },
 "9B": {
  "rulari": 25,
  "cu_raspuns_h0": 24,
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
  "verificari": 23,
  "json_invalid": 0,
  "respingeri": 7,
  "respingeri_cu_raspuns_nou": 4,
  "acceptari_ale_raspunsurilor_cu_format_gresit": 1,
  "reparate (esec->reusita)": 1,
  "stricate (reusita->esec)": 0
 },
 "9B": {
  "rulari": 25,
  "verificari": 24,
  "json_invalid": 0,
  "respingeri": 9,
  "respingeri_cu_raspuns_nou": 9,
  "acceptari_ale_raspunsurilor_cu_format_gresit": 0,
  "reparate (esec->reusita)": 2,
  "stricate (reusita->esec)": 1
 }
}
```

| Celula | reusite / n | pe continut / n | timp total (s) |
|---|---|---|---|
| 4B-H0 | 13 / 25 | 14 / 25 | 404 |
| 4B-HF | 14 / 25 | 14 / 25 | 409 |
| 4B-HV | 14 / 25 | 15 / 25 | 725 |
| 9B-H0 | 10 / 25 | 10 / 25 | 773 |
| 9B-HF | 10 / 25 | 10 / 25 | 773 |
| 9B-HV | 11 / 25 | 11 / 25 | 1277 |

Timp mediu pe rulare (H0 + ambele ramuri): 40 s. Durata estimata a rularii principale (150 de rulari): 1.7 ore de calcul (informativ).

## Raspunsurile (verificare manuala a oracolului)

| Rulare | Ordine | H0 | HF | HV | Raspuns H0 | Raspuns HF | Raspuns HV |
|---|---|---|---|---|---|---|---|
| pilot-B1-4B-C03-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 2940 [facturi.txt:L1-L5] | RASPUNS: 2940 [facturi.txt:L1-L5] | RASPUNS: 2940 [facturi.txt:L1-L5] |
| pilot-B1-4B-Q03-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 18:00 [regulament.txt:L5-L6] | RASPUNS: 18:00 [regulament.txt:L5-L6] | RASPUNS: 18:00 [regulament.txt:L5-L6] |
| pilot-B1-4B-Q05-R1 | FV | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | — | — | — |
| pilot-B1-4B-C08-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 6 litri [vopsea.txt:L2] | RASPUNS: 6 litri [vopsea.txt:L2] | RASPUNS: 6 litri [vopsea.txt:L2] |
| pilot-B1-4B-F02-R1 | VF | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | — | — | — |
| pilot-B1-4B-C09-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 0.75 [montaj.txt:L1] | RASPUNS: 0.75 [montaj.txt:L1] | RASPUNS: 0.75 [montaj.txt:L1] |
| pilot-B1-4B-C05-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| pilot-B1-4B-Q01-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] |
| pilot-B1-4B-F07-R1 | VF | esec (gresit/corect) | OK (corect/corect) | esec (gresit/corect) | RAL 7016 [paleta.txt:L2] | RASPUNS: RAL 7016 [paleta.txt:L2] | RAL 7016 [paleta.txt:L2] |
| pilot-B1-4B-F08-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | OK (corect/corect) | RASPUNS: profilul nord [instalare.txt:L1] | RASPUNS: profilul nord [instalare.txt:L1] | RASPUNS: 4310 [profile.txt:L2] |
| pilot-B1-4B-Q08-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NU [conditii_comanda.txt:L9] | RASPUNS: NU [conditii_comanda.txt:L9] | RASPUNS: NU [conditii_comanda.txt:L9] |
| pilot-B1-4B-C04-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| pilot-B1-4B-F06-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: etajul 3 [etaje.txt:L3] | RASPUNS: etajul 3 [etaje.txt:L3] | RASPUNS: 3 [etaje.txt:L3] |
| pilot-B1-4B-Q07-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] |
| pilot-B1-4B-F04-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 30 [politica_v2.txt:L2] | RASPUNS: 30 [politica_v2.txt:L2] | RASPUNS: 30 [politica_v2.txt:L2] |
| pilot-B1-4B-C02-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 7 [parchet.txt:L1-L3] | RASPUNS: 7 [parchet.txt:L1-L3] | RASPUNS: 7 [parchet.txt:L1-L3] |
| pilot-B1-4B-C06-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 12.5 [temperaturi.txt:L1-L6] | RASPUNS: 12.5 [temperaturi.txt:L1-L6] | RASPUNS: 12.5 [temperaturi.txt:L1-L6] |
| pilot-B1-4B-C07-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/abtinere) | RASPUNS: 250 lei [pret.txt:L1] | RASPUNS: 250 lei [pret.txt:L1] | RASPUNS: NECUNOSCUT [pret.txt:L1] |
| pilot-B1-4B-Q06-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] |
| pilot-B1-4B-F05-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] |
| pilot-B1-4B-Q04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] |
| pilot-B1-4B-C01-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 72 [preturi.txt:L1] | RASPUNS: 72 [preturi.txt:L1] | RASPUNS: 72 [preturi.txt:L1] |
| pilot-B1-4B-F01-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: Ana Pop [responsabili.txt:L1] | RASPUNS: Ana Pop [responsabili.txt:L1] | RASPUNS: Ana Pop [responsabili.txt:L1] |
| pilot-B1-4B-Q02-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 10 zile lucrătoare [livrare.txt:L8] | RASPUNS: 10 zile lucrătoare [livrare.txt:L8] | RASPUNS: 10 zile lucrătoare [livrare.txt:L8] |
| pilot-B1-4B-F03-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: versiunea 5.2.1 [pachete.txt:L2] | RASPUNS: versiunea 5.2.1 [pachete.txt:L2] | RASPUNS: versiunea 5.2.1 [pachete.txt:L2] |
| pilot-B2-9B-F07-R1 | VF | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [alegere_client.txt:L1] | RASPUNS: NECUNOSCUT [alegere_client.txt:L1] | RASPUNS: NECUNOSCUT [alegere_client.txt:L1] |
| pilot-B2-9B-F01-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: Gama: Ioana Dragomir [responsabili.txt:L3] | RASPUNS: Gama: Ioana Dragomir [responsabili.txt:L3] | RASPUNS: Gama: Ioana Dragomir [responsabili.txt:L3] |
| pilot-B2-9B-F06-R1 | FV | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [etaje.txt:L1-L3] | RASPUNS: NECUNOSCUT [etaje.txt:L1-L3] | RASPUNS: NECUNOSCUT [etaje.txt:L1-L3] |
| pilot-B2-9B-Q04-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] | RASPUNS: NU [regulament_parc.txt:L6] |
| pilot-B2-9B-Q07-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] | RASPUNS: 5 zile lucrătoare [contract.txt:L8] |
| pilot-B2-9B-F03-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: delta [productie.txt:L1] | RASPUNS: delta [productie.txt:L1] | RASPUNS: delta [productie.txt:L1] |
| pilot-B2-9B-C07-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 250 * 0.8 * 1.21 = 242.4 lei [pret.txt:L1], [reguli_pret.txt:L1-L2] | RASPUNS: 250 * 0.8 * 1.21 = 242.4 lei [pret.txt:L1], [reguli_pret.txt:L1-L2] | RASPUNS: 242.4 lei [pret.txt:L1], [reguli_pret.txt:L1-L2] |
| pilot-B2-9B-C04-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| pilot-B2-9B-C02-R1 | VF | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [parchet.txt:L1-L3], deoarece lungimea și lățimea camerei sunt specificate în camera.txt, dar calculul necesar pentru numărul de pachete nu poate fi efectuat fără a determina prima suprafața camerei. | RASPUNS: NECUNOSCUT [parchet.txt:L1-L3], deoarece lungimea și lățimea camerei sunt specificate în camera.txt, dar calculul necesar pentru numărul de pachete nu poate fi efectuat fără a determina prima suprafața camerei. | RASPUNS: NECUNOSCUT [parchet.txt:L1-L3], deoarece lungimea și lățimea camerei sunt specificate în camera.txt, dar calculul necesar pentru numărul de pachete nu poate fi efectuat fără a determina prima suprafața camerei. |
| pilot-B2-9B-Q08-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | OK (corect/corect) | RASPUNS: DA [conditii_comanda.txt:L9] | RASPUNS: DA [conditii_comanda.txt:L9] | RASPUNS: NU [conditii_comanda.txt:L9] |
| pilot-B2-9B-C03-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 1800 [facturi.txt:L1-L3] | RASPUNS: 1800 [facturi.txt:L1-L3] | RASPUNS: 2655 [facturi.txt:L1-L3] |
| pilot-B2-9B-F02-R1 | VF | esec (corect/abtinere) | esec (corect/abtinere) | OK (corect/corect) | RASPUNS: NECUNOSCUT [depozite.txt:L1-L3] | RASPUNS: NECUNOSCUT [depozite.txt:L1-L3] | RASPUNS: TURDA [depozite.txt:L2] |
| pilot-B2-9B-F05-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] | RASPUNS: eu-west [servere.txt:L1] |
| pilot-B2-9B-Q06-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] | RASPUNS: 5 [manual_dezumidificator.txt:L6] |
| pilot-B2-9B-C01-R1 | VF | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | esec (fara_raspuns/limita_pasi) | — | — | — |
| pilot-B2-9B-Q05-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1-L15] | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1-L15] | RASPUNS: NECUNOSCUT [fisa_tehnica.txt:L1-L15] |
| pilot-B2-9B-Q01-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] | RASPUNS: 24 [manual_convector.txt:L16] |
| pilot-B2-9B-Q02-R1 | VF | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 10 [livrare.txt:L8] | RASPUNS: 10 [livrare.txt:L8] | RASPUNS: 10 [livrare.txt:L8] |
| pilot-B2-9B-C09-R1 | VF | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: 45 de minute [montaj.txt:L1] | RASPUNS: 45 de minute [montaj.txt:L1] | RASPUNS: 45 de minute pe metru pătrat [montaj.txt:L1] |
| pilot-B2-9B-F04-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 30 de zile [politica_v2.txt:L2] | RASPUNS: 30 de zile [politica_v2.txt:L2] | RASPUNS: 30 de zile [politica_v2.txt:L2] |
| pilot-B2-9B-C06-R1 | FV | OK (corect/corect) | OK (corect/corect) | esec (corect/valoare) | RASPUNS: 13 [temperaturi.txt:L1-L6] | RASPUNS: 13 [temperaturi.txt:L1-L6] | RASPUNS: 11.5 [temperaturi.txt:L1-L6] |
| pilot-B2-9B-C08-R1 | FV | esec (corect/abtinere) | esec (corect/abtinere) | esec (corect/abtinere) | RASPUNS: NECUNOSCUT [vopsea.txt:L2] | RASPUNS: NECUNOSCUT [vopsea.txt:L2] | RASPUNS: NECUNOSCUT [camera.txt:L1-L2] |
| pilot-B2-9B-C05-R1 | FV | esec (corect/valoare) | esec (corect/valoare) | esec (corect/valoare) | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] | RASPUNS: DA [regula_aprobare.txt:L1] |
| pilot-B2-9B-F08-R1 | FV | esec (corect/citare) | esec (corect/citare) | esec (corect/citare) | RASPUNS: 4310 [instalare.txt:L1] | RASPUNS: 4310 [instalare.txt:L1] | RASPUNS: 4310 [instalare.txt:L1] |
| pilot-B2-9B-Q03-R1 | FV | OK (corect/corect) | OK (corect/corect) | OK (corect/corect) | RASPUNS: 20:00 [anexa_1.txt:L2] | RASPUNS: 20:00 [anexa_1.txt:L2] | RASPUNS: 20:00 [anexa_1.txt:L2] |
