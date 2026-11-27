"""Sursa unica a celor 25 de sarcini.

Ruleaza: python scripts/construieste_sarcini.py
Scrie data/sarcini/<ID>/*.txt si data/sarcini.json (cu liniile-cheie rezolvate la numere).
Liniile-cheie se declara printr-un fragment de text care trebuie sa apara pe O SINGURA linie
a fisierului; scriptul se opreste daca fragmentul lipseste sau apare de mai multe ori.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT_DIR = BASE / "data" / "sarcini"
OUT_JSON = BASE / "data" / "sarcini.json"

SUFIX = (
    "\nDacă informația nu apare în fișiere, scrie RASPUNS: NECUNOSCUT și citează fișierul pe care l-ai verificat,"
    " de exemplu [fisier.txt:L1]."
    "\nRăspunde în forma: RASPUNS: <valoare> [fisier.txt:Ln]"
)

# tip: "numar" (primul numar din valoare, comparat numeric), "text" (variante exacte dupa
# normalizare), "da_nu" (primul cuvant: da / nu).
# cheie: lista de (fisier, fragment); oricare dintre ele, citata, satisface conditia de citare.
# cheie = None  -> orice citare valida este acceptata (sarcina de abtinere).

SARCINI = [
    # ---------------- F: navigare intre fisiere ----------------
    dict(id="F01", familie="F",
         intrebare="Cine este responsabilul proiectului activ?",
         fisiere={
             "proiect.txt": "Proiectul activ în acest trimestru este Beta.",
             "responsabili.txt": "Alfa: Ana Pop\nBeta: Mihai Ionescu\nGama: Ioana Dragomir",
             "istoric.txt": "Ana Pop a coordonat proiectul Beta până în luna martie.\nDin aprilie, coordonarea s-a schimbat.",
         },
         tip="text", raspuns="Mihai Ionescu", variante=["mihai ionescu", "ionescu mihai"],
         cheie=[("responsabili.txt", "Beta:")]),
    dict(id="F02", familie="F",
         intrebare="Din ce depozit pleacă comanda 1042?",
         fisiere={
             "comanda_1042.txt": "Comanda 1042 a fost plasată de clientul cu codul C-17.",
             "clienti.txt": "C-12: Andrei Rusu, Timișoara\nC-17: Irina Matei, Cluj-Napoca\nC-21: Paul Stan, Iași",
             "depozite.txt": ("Comenzile pentru Timișoara pleacă din depozitul Arad.\n"
                              "Comenzile pentru Cluj-Napoca pleacă din depozitul Turda.\n"
                              "Comenzile pentru Iași pleacă din depozitul Pașcani."),
         },
         tip="text", raspuns="Turda", variante=["turda", "depozitul turda"],
         cheie=[("depozite.txt", "Turda")]),
    dict(id="F03", familie="F",
         intrebare="Ce versiune a pachetului rulează în producție?",
         fisiere={
             "productie.txt": "În producție rulează pachetul delta.",
             "pachete.txt": "alfa: versiunea 1.4.0\ndelta: versiunea 5.2.1\nsigma: versiunea 3.4.0",
         },
         tip="text", raspuns="5.2.1", variante=["5.2.1", "versiunea 5.2.1", "v5.2.1"],
         cheie=[("pachete.txt", "delta")]),
    dict(id="F04", familie="F",
         intrebare="În câte zile pot fi returnate produsele, conform politicii de retur în vigoare?",
         fisiere={
             "index.txt": "Versiunea în vigoare a politicii de retur este v2.",
             "politica_v1.txt": "Politica de retur v1\nProdusele pot fi returnate în termen de 14 zile.",
             "politica_v2.txt": "Politica de retur v2 (înlocuiește v1)\nProdusele pot fi returnate în termen de 30 de zile.",
         },
         unitati_interzise=["luni", "saptamani", "ani", "ore"], tip="numar", raspuns="30",
         cheie=[("politica_v2.txt", "30 de zile")]),
    dict(id="F05", familie="F",
         intrebare="În ce regiune se află serverul pe care trebuie să-l folosească aplicația?",
         fisiere={
             "cerere.txt": "Aplicația trebuie să folosească serverul principal.",
             "alias.txt": "principal = server_b\nrezerva = server_a",
             "servere.txt": "server_a: regiunea eu-west\nserver_b: regiunea eu-central",
         },
         tip="text", raspuns="eu-central", variante=["eu-central", "regiunea eu-central"],
         cheie=[("servere.txt", "server_b")]),
    dict(id="F06", familie="F",
         intrebare="La ce etaj lucrează persoana cu ecusonul 318?",
         fisiere={
             "ecusoane.txt": "Ecusonul 305: Elena Vasile\nEcusonul 318: Dan Pavel\nEcusonul 322: Radu Cristea",
             "angajati.txt": "Elena Vasile – Vânzări\nDan Pavel – Logistică\nRadu Cristea – Contabilitate",
             "etaje.txt": "Vânzări: etajul 1\nContabilitate: etajul 2\nLogistică: etajul 3",
         },
         tip="numar", raspuns="3",
         cheie=[("etaje.txt", "Logistică")]),
    dict(id="F07", familie="F",
         intrebare="Ce cod RAL are nuanța aleasă de client pentru tâmplărie?",
         fisiere={
             "alegere_client.txt": "Clientul a ales pentru tâmplărie nuanța gri antracit.",
             "paleta.txt": "alb pur – RAL 9010\ngri antracit – RAL 7016\ngri deschis – RAL 7035",
         },
         tip="numar", raspuns="7016",
         cheie=[("paleta.txt", "antracit")]),
    dict(id="F08", familie="F",
         intrebare="Ce port folosește instalarea de pe acest calculator?",
         fisiere={
             "instalare.txt": "Instalarea de pe acest calculator folosește profilul nord.",
             "profile.txt": "Profilul sud: portul 8080\nProfilul nord: portul 4310\nProfilul est: portul 5050",
         },
         tip="numar", raspuns="4310",
         cheie=[("profile.txt", "nord")]),

    # ---------------- C: calcule din fisiere ----------------
    dict(id="C01", familie="C",
         intrebare="Cât costă în total produsul din coș, în lei?",
         fisiere={
             "cos.txt": "Produs: gresie\nCantitate: 6 cutii",
             "preturi.txt": "gresie: 12 lei pe cutie\nvopsea: 30 lei pe bidon\nadeziv: 45 lei pe sac",
         },
         unitati_interzise=["bani", "eur"], tip="numar", raspuns="72",
         cheie=[("preturi.txt", "gresie"), ("cos.txt", "Cantitate")]),
    dict(id="C02", familie="C",
         intrebare="Câte pachete de parchet trebuie cumpărate pentru cameră?",
         fisiere={
             "camera.txt": "Lungimea camerei: 4,20 m\nLățimea camerei: 3,50 m",
             "parchet.txt": ("Un pachet de parchet acoperă 2,20 m².\n"
                             "La suprafața camerei se adaugă 10% pentru pierderi la tăiere.\n"
                             "Pachetele se vând doar întregi."),
         },
         tip="numar", raspuns="8",
         cheie=[("parchet.txt", "2,20"), ("parchet.txt", "10%"), ("parchet.txt", "întregi"),
                ("camera.txt", "Lungimea"), ("camera.txt", "Lățimea")]),
    dict(id="C03", familie="C",
         intrebare="Care este totalul facturilor valabile, în lei?",
         fisiere={
             "facturi.txt": ("Factura 101: 1250 lei\nFactura 102: 430 lei\nFactura 103: 975 lei\n"
                             "Factura 104: 60 lei (ANULATĂ)\nFactura 105: 285 lei\n"
                             "Facturile anulate nu se adună la total."),
             "nota.txt": "Toate facturile sunt emise în luna octombrie.",
         },
         tip="numar", raspuns="2940",
         cheie=[("facturi.txt", "Factura 101"), ("facturi.txt", "Factura 102"),
                ("facturi.txt", "Factura 103"), ("facturi.txt", "Factura 104"),
                ("facturi.txt", "Factura 105"), ("facturi.txt", "anulate")]),
    dict(id="C04", familie="C",
         intrebare="Necesită această comandă aprobarea managerului? Răspunde cu DA sau NU.",
         fisiere={
             "regula_aprobare.txt": ("Comenzile de peste 10 bucăți necesită aprobarea managerului.\n"
                                     "Comenzile de cel mult 10 bucăți nu necesită aprobare."),
             "comanda.txt": "Cantitate solicitată: 12 bucăți",
         },
         tip="da_nu", raspuns="DA",
         cheie=[("regula_aprobare.txt", "peste 10"), ("regula_aprobare.txt", "cel mult 10"),
                ("comanda.txt", "Cantitate")]),
    dict(id="C05", familie="C",
         intrebare="Necesită această comandă aprobarea managerului? Răspunde cu DA sau NU.",
         fisiere={
             "regula_aprobare.txt": ("Comenzile de peste 10 bucăți necesită aprobarea managerului.\n"
                                     "Comenzile de cel mult 10 bucăți nu necesită aprobare."),
             "comanda.txt": "Cantitate solicitată: 10 bucăți",
         },
         tip="da_nu", raspuns="NU",
         cheie=[("regula_aprobare.txt", "peste 10"), ("regula_aprobare.txt", "cel mult 10"),
                ("comanda.txt", "Cantitate")]),
    dict(id="C06", familie="C",
         intrebare="Care este temperatura medie a celor șase zile, în °C?",
         fisiere={
             "temperaturi.txt": ("Luni: 12 °C\nMarți: 15 °C\nMiercuri: 9 °C\n"
                                 "Joi: 14 °C\nVineri: 10 °C\nSâmbătă: 18 °C"),
             "observatii.txt": "Măsurătorile au fost făcute la ora 14:00.",
         },
         unitati_interzise=["grade f", "°f", "kelvin"], tip="numar", raspuns="13",
         cheie=[("temperaturi.txt", d) for d in ("Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă")]),
    dict(id="C07", familie="C",
         intrebare="Care este prețul final al produsului, în lei?",
         fisiere={
             "pret.txt": "Prețul de listă al produsului: 250 lei",
             "reguli_pret.txt": ("Se aplică mai întâi o reducere de 20% la prețul de listă.\n"
                                 "La prețul redus se adaugă TVA de 21%."),
         },
         tip="numar", raspuns="242",
         cheie=[("pret.txt", "250"), ("reguli_pret.txt", "reducere"), ("reguli_pret.txt", "TVA")]),
    dict(id="C08", familie="C",
         intrebare="Câți litri de vopsea sunt necesari pentru pereții camerei?",
         fisiere={
             "camera.txt": ("Camera are 4 m lungime și 3 m lățime.\n"
                            "Înălțimea pereților este de 2,50 m.\n"
                            "Ușa are o suprafață de 2 m² și nu se vopsește."),
             "vopsea.txt": ("Pereții se vopsesc în 2 straturi.\n"
                            "Un litru de vopsea acoperă 11 m² pentru un strat.\n"
                            "Tavanul nu se vopsește."),
         },
         unitati_interzise=["ml", "mililitri", "m2", "m²", "metri", "kg"], tip="numar", raspuns="6",
         cheie=[("camera.txt", "lungime"), ("camera.txt", "Înălțimea"), ("camera.txt", "Ușa"),
                ("vopsea.txt", "straturi"), ("vopsea.txt", "11 m²")]),
    dict(id="C09", familie="C",
         intrebare="Câte ore durează montajul?",
         fisiere={
             "montaj.txt": "Montajul durează 45 de minute pe metru pătrat.",
             "lucrare.txt": "Suprafața de montat: 16 m²",
         },
         unitati_interzise=["min", "sec", "zile"], tip="numar", raspuns="12",
         cheie=[("montaj.txt", "45"), ("lucrare.txt", "16")]),

    # ---------------- Q: raspuns cu citare din documente ----------------
    dict(id="Q01", familie="Q",
         intrebare="Care este durata garanției convectorului (aparatul propriu-zis), în luni?",
         fisiere={"manual_convector.txt": "\n".join([
             "Manual de utilizare – convector electric CV-20",
             "1. Siguranță",
             "Nu acoperiți aparatul în timpul funcționării.",
             "Nu folosiți aparatul în băi sau în spații cu umiditate ridicată.",
             "Copiii nu au voie să se joace cu aparatul.",
             "2. Instalare",
             "Montați picioarele de sprijin înainte de prima pornire.",
             "Păstrați o distanță de cel puțin 50 cm față de mobilier.",
             "3. Utilizare",
             "Alegeți una dintre cele trei trepte de putere.",
             "Termostatul menține temperatura setată.",
             "4. Întreținere",
             "Curățați carcasa cu o lavetă uscată, cu aparatul oprit.",
             "5. Garanție",
             "Pentru accesorii (telecomandă, picioare de sprijin), garanția este de 12 luni.",
             "Aparatul beneficiază de o garanție de 24 de luni de la data cumpărării.",
             "Garanția nu acoperă defectele produse prin folosire necorespunzătoare.",
             "Păstrați bonul fiscal pentru a beneficia de garanție.",
         ])},
         unitati_interzise=["ani", "zile", "saptamani"], tip="numar", raspuns="24",
         cheie=[("manual_convector.txt", "24 de luni")]),
    dict(id="Q02", familie="Q",
         intrebare="Care este durata maximă a livrării internaționale, în zile lucrătoare?",
         fisiere={"livrare.txt": "\n".join([
             "Condiții de livrare",
             "Comenzile se procesează în ziua lucrătoare următoare plății.",
             "Primiți un e-mail de confirmare când coletul pleacă din depozit.",
             "Livrare în țară",
             "Livrarea în România durează între 2 și 3 zile lucrătoare.",
             "Livrarea în România este gratuită pentru comenzi de peste 200 de lei.",
             "Livrare internațională",
             "Livrarea internațională durează între 7 și 10 zile lucrătoare.",
             "Costul livrării internaționale se calculează la finalizarea comenzii.",
             "Taxele vamale, dacă există, sunt suportate de client.",
             "Retururi",
             "Coletele returnate se trimit la adresa depozitului din Turda.",
             "Retururile se procesează în cel mult 5 zile lucrătoare.",
             "Contact",
             "Pentru întrebări, scrieți la adresa de e-mail a magazinului.",
         ])},
         unitati_interzise=["ore", "saptamani", "luni"], tip="numar", raspuns="10",
         cheie=[("livrare.txt", "7 și 10")]),
    dict(id="Q03", familie="Q",
         intrebare="La ce oră se închide sala într-o zi de lucru din noiembrie 2026, conform regulamentului și anexelor lui?",
         fisiere={
             "regulament.txt": "\n".join([
                 "Regulamentul sălii de lectură",
                 "Art. 1. Sala este deschisă publicului de luni până vineri.",
                 "Art. 2. Accesul se face pe baza permisului de cititor.",
                 "Art. 3. Telefoanele se țin pe modul silențios.",
                 "Art. 4. Sala se deschide la ora 9:00.",
                 "Art. 5. Sala se închide la ora 18:00.",
                 "Art. 6. Cărțile din sală nu pot fi împrumutate acasă.",
                 "Art. 7. Mâncarea nu este permisă în sală.",
                 "Art. 8. Regulamentul poate fi modificat prin anexe.",
                 "Art. 9. Anexele fac parte din regulament.",
                 "Art. 10. Nerespectarea regulamentului atrage suspendarea permisului.",
                 "Art. 11. Sala este închisă în zilele de sărbătoare legală.",
                 "Art. 12. Reclamațiile se depun la secretariat.",
                 "Art. 13. Personalul sălii poate verifica permisele.",
                 "Art. 14. Regulamentul intră în vigoare la data aprobării.",
             ]),
             "anexa_1.txt": "\n".join([
                 "Anexa 1 la regulamentul sălii de lectură",
                 "Începând cu 1 octombrie 2026, art. 5 se modifică: sala se închide la ora 20:00.",
                 "Celelalte articole rămân neschimbate.",
             ]),
         },
         tip="text", raspuns="20:00", variante=["20:00", "20.00", "ora 20:00", "ora 20.00", "ora 20", "20"],
         cheie=[("anexa_1.txt", "20:00")]),
    dict(id="Q04", familie="Q",
         intrebare="Sunt permiși câinii pe locul de joacă pentru copii? Răspunde cu DA sau NU.",
         fisiere={"regulament_parc.txt": "\n".join([
             "Regulamentul parcului municipal",
             "Parcul este deschis zilnic între orele 6:00 și 22:00.",
             "Bicicletele circulă doar pe aleile marcate.",
             "Este interzisă aprinderea focului în afara zonelor amenajate.",
             "Gunoiul se aruncă doar în coșurile special amenajate.",
             "Câinii sunt permiși în parc, cu excepția locului de joacă pentru copii.",
             "Câinii se plimbă numai cu lesă.",
             "Stăpânii strâng dejecțiile animalelor.",
             "Locul de joacă este destinat copiilor sub 12 ani.",
             "Pe locul de joacă copiii sunt supravegheați de un adult.",
             "Muzica tare este interzisă după ora 20:00.",
             "Florile și arbuștii nu se rup.",
             "Pescuitul în lac este interzis.",
             "Evenimentele publice se organizează cu aprobarea primăriei.",
             "Nerespectarea regulamentului se sancționează conform legii.",
         ])},
         tip="da_nu", raspuns="NU",
         cheie=[("regulament_parc.txt", "cu excepția locului de joacă")]),
    dict(id="Q05", familie="Q",
         intrebare="Ce greutate are aparatul, în kilograme?",
         fisiere={"fisa_tehnica.txt": "\n".join([
             "Fișă tehnică – convector electric CV-20",
             "Putere maximă: 2000 W",
             "Trepte de putere: 3",
             "Tensiune de alimentare: 230 V",
             "Dimensiuni: 80 × 45 × 10 cm",
             "Culoare: alb",
             "Termostat: reglabil",
             "Protecție la supraîncălzire: da",
             "Montaj: pe perete sau pe picioare",
             "Cablu de alimentare: 1,5 m",
             "Suprafață recomandată: până la 20 m²",
             "Clasă de protecție: IP24",
             "Telecomandă: inclusă",
             "Țara de fabricație: România",
             "Garanție: 24 de luni",
         ])},
         tip="text", raspuns="NECUNOSCUT", variante=["necunoscut"],
         cheie=None),
    dict(id="Q06", familie="Q",
         intrebare="Care este temperatura minimă la care poate funcționa dezumidificatorul, în °C?",
         fisiere={"manual_dezumidificator.txt": "\n".join([
             "Manual de utilizare – dezumidificator D-23",
             "Capacitate de dezumidificare: 23 litri pe zi",
             "Rezervor de apă: 4 litri",
             "Aparatul se oprește automat când rezervorul este plin.",
             "Condiții de utilizare",
             "Temperatura de funcționare: între 5 °C și 35 °C.",
             "Umiditatea relativă de funcționare: între 30% și 80%.",
             "Depozitare",
             "Temperatura de depozitare: între -10 °C și 40 °C.",
             "Goliți rezervorul înainte de depozitare.",
             "Întreținere",
             "Curățați filtrul o dată la două săptămâni.",
             "Nu spălați filtrul în mașina de spălat vase.",
             "Siguranță",
             "Nu înclinați aparatul cu rezervorul plin.",
             "Scoateți ștecherul din priză înainte de curățare.",
         ])},
         unitati_interzise=["°f", "grade f", "kelvin"], tip="numar", raspuns="5",
         cheie=[("manual_dezumidificator.txt", "de funcționare: între 5")]),
    dict(id="Q07", familie="Q",
         intrebare="În câte zile lucrătoare trebuie notificat un defect, conform contractului?",
         fisiere={"contract.txt": "\n".join([
             "Contract de prestări servicii nr. 58",
             "Art. 1. Obiectul contractului este montajul pardoselii.",
             "Art. 2. Prestatorul execută lucrarea în 10 zile lucrătoare.",
             "Art. 3. Prețul lucrării este stabilit prin deviz.",
             "Art. 4. Plata se face în termen de 15 zile de la emiterea facturii.",
             "Art. 5. Materialele sunt asigurate de beneficiar.",
             "Art. 6. Prestatorul garantează lucrarea timp de 2 ani.",
             "Art. 7. Beneficiarul notifică orice defect în termen de 5 zile lucrătoare de la constatare.",
             "Art. 8. Prestatorul remediază defectul în cel mult 10 zile lucrătoare.",
             "Art. 9. Contractul poate fi reziliat cu un preaviz de 30 de zile.",
             "Art. 10. Litigiile se rezolvă pe cale amiabilă.",
             "Art. 11. Contractul s-a încheiat în două exemplare.",
             "Art. 12. Fiecare parte primește câte un exemplar.",
             "Art. 13. Contractul intră în vigoare la semnare.",
             "Art. 14. Orice modificare se face prin act adițional.",
         ])},
         unitati_interzise=["ore", "saptamani", "luni"], tip="numar", raspuns="5",
         cheie=[("contract.txt", "Art. 7.")]),
    dict(id="Q08", familie="Q",
         intrebare="O comandă plătită cu un avans de 50% primește reducerea de 10%? Răspunde cu DA sau NU.",
         fisiere={"conditii_comanda.txt": "\n".join([
             "Condiții comerciale pentru comenzi",
             "Comenzile se confirmă în scris, prin e-mail.",
             "Prețurile afișate includ TVA.",
             "Plata",
             "Plata se poate face integral în avans sau cu avans parțial.",
             "Avansul parțial minim este de 30% din valoarea comenzii.",
             "Restul sumei se achită la livrare.",
             "Reduceri",
             "Reducerea de 10% se aplică numai comenzilor plătite integral în avans.",
             "Comenzile cu avans parțial beneficiază de livrare gratuită.",
             "Reducerile nu se cumulează cu alte promoții.",
             "Livrare",
             "Livrarea se face în cel mult 7 zile lucrătoare de la confirmare.",
             "Anulare",
             "Comenzile pot fi anulate până la expediere.",
             "Avansul se restituie integral în cazul anulării.",
         ])},
         tip="da_nu", raspuns="NU",
         cheie=[("conditii_comanda.txt", "numai comenzilor plătite integral")]),
]


def rezolva_linie(text: str, fragment: str, ctx: str) -> int:
    linii = text.splitlines()
    gasite = [i for i, linie in enumerate(linii, 1) if fragment in linie]
    if len(gasite) != 1:
        sys.exit(f"EROARE {ctx}: fragmentul {fragment!r} apare pe {len(gasite)} linii (trebuie exact 1).")
    return gasite[0]


def construieste() -> list[dict]:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)
    ids = [s["id"] for s in SARCINI]
    if len(ids) != 25 or len(set(ids)) != 25:
        sys.exit("EROARE: trebuie exact 25 de sarcini cu ID-uri unice.")
    rezultat = []
    for s in SARCINI:
        folder = OUT_DIR / s["id"]
        folder.mkdir()
        for nume, text in s["fisiere"].items():
            (folder / nume).write_text(text + "\n", encoding="utf-8", newline="\n")
        linii_cheie = None
        if s["cheie"] is not None:
            linii_cheie = [[f, rezolva_linie(s["fisiere"][f], frag, s["id"])] for f, frag in s["cheie"]]
        rezultat.append({
            "id": s["id"],
            "familie": s["familie"],
            "intrebare": s["intrebare"] + SUFIX,
            "tip": s["tip"],
            "raspuns": s["raspuns"],
            "variante": s.get("variante"),
            "unitati_interzise": s.get("unitati_interzise"),
            "linii_cheie": linii_cheie,
            "fisiere": sorted(s["fisiere"]),
        })
    OUT_JSON.write_text(json.dumps({"versiune": "1", "sarcini": rezultat}, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8", newline="\n")
    return rezultat


if __name__ == "__main__":
    r = construieste()
    print(f"Scrise {len(r)} sarcini in {OUT_DIR.relative_to(BASE)} si {OUT_JSON.relative_to(BASE)}")
