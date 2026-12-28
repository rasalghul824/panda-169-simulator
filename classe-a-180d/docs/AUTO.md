# L'auto

Raccolto il 27 dicembre 2026. Le fonti stanno in `FONTI.md` col nome tra parentesi. I cataloghi valgono per il TIPO di auto: il telaio di quella vera puo' avere altro.

## Identita'

| Cosa | Valore | Stato | Fonte |
|---|---|---|---|
| Modello | Classe A 180 d, 5 porte, restyling | catalogo | adac |
| Serie | W 177; restyling dal 10/2022, questa versione dal 01/2025 | catalogo | adac |
| Tipo di telaio | 177.010 | catalogo | autodoc, ravenol |
| Motore | OM 654.920 (sigla trasversale: OM 654q DE 20 SCR) | catalogo | adac, wikipedia_om654 |
| Cambio | 8G-DCT, famiglia 724.1 | catalogo | tecmotor, repareo |
| Sottotipo del cambio | 724.103? | da_confermare | tecmotor lo cita, senza dire per quale motore |
| Trazione | anteriore | catalogo | adac |
| Codici tedeschi | HSN/TSN 2222/AWX | catalogo | adac |

**Da non confondere**: 177.003 = A 180 d vecchia col 1.5 OM 608 (fino al 2020, cinghia). 177.012 = A 200 d, 177.014 = A 220 d (ravenol).

## Misure e pesi

| Cosa | Valore | Stato | Fonte |
|---|---|---|---|
| Lunghezza, larghezza, altezza | 4428, 1796, 1423 mm | catalogo | adac |
| Larghezza con specchi | 1992 mm | catalogo | adac |
| Passo | 2729 mm | catalogo | adac |
| Carreggiata davanti | 1567 mm | da_confermare | autodata, per altre versioni |
| Carreggiata dietro | 1558 mm (1547 prima del restyling) | da_confermare | autodata, per altre versioni |
| Diametro di sterzata | 11,0 m | catalogo | adac |
| Massa a vuoto, massima | 1530, 2010 kg | catalogo | adac |
| Serbatoio gasolio | 43 l | catalogo | adac |
| Serbatoio AdBlue | 23,8 l | catalogo | adac |

## Motore

| Cosa | Valore | Stato | Fonte |
|---|---|---|---|
| Cilindrata | 1950 cm3, 4 in linea, 4 valvole per cilindro | catalogo | adac |
| Alesaggio x corsa | 82 x 92,3 mm | catalogo | wikipedia_om654, daimler_om654 |
| Interasse cilindri | 90 mm | catalogo | wikipedia_om654 |
| Rapporto di compressione | 15,5 | da_confermare | dato dell'OM 654 in genere, non di questa taratura |
| Potenza | 85 kW (116 CV) da 3400 giri | catalogo | adac |
| Coppia | 280 Nm | catalogo | adac |
| Giri della coppia | 1300 (adac) oppure 1200-2600 (wikipedia_om654) | da_confermare | non concordano |
| Distribuzione | catena | catalogo | adac |
| Iniezione | common rail, turbo | catalogo | adac |
| Emissioni | Euro 6e-bis (36EB) | catalogo | adac |
| Gas di scarico | catalizzatore SCR con AdBlue e filtro antiparticolato | catalogo | adac |

Blocco d'alluminio, pistoni d'acciaio, canne rivestite: detto dell'OM 654 in genere (automobile_news). Da controllare al passo 7. Anche gli alberi di equilibratura: ci sono nel motore longitudinale da 2 litri, per il trasversale va cercato.

## Freni

| Cosa | Valore | Stato | Fonte |
|---|---|---|---|
| Davanti, di serie | disco autoventilato 305 x 28 mm | catalogo | brembo, autodoc_dischi |
| Minimo davanti | 25,4 mm (Brembo) oppure 25 (ATE, Textar, Pagid, Ferodo) | da_confermare | vale il numero stampato sul disco |
| Davanti, altri impianti | 330 x 30 (AMG Line in un catalogo), 350 x 30 (freno sportivo, codice U29) | catalogo | autodoc_dischi |
| Pastiglie davanti | WVA 22988/22989, 134 x 72 e 63 x 19 mm | catalogo | autodoc_pastiglie |
| Pinza davanti | un pistoncino da 60 mm, flottante, ghisa | catalogo | autodoc_pinze |
| Mozzo davanti | flangia 148, corpo 95, larghezza 74, cinque fori M14x1,5 su 112 | catalogo | autodoc_mozzi |
| Tubo davanti | 575 mm (TRW), M10x1 e occhiello M12; altri 595-615 | catalogo | autodoc_tubi |
| Sensore giri davanti | A 247 905 00 00, Hall, 75,5 mm, senza cavo | catalogo | autodoc_abs |
| Spia pastiglie | una, davanti | catalogo | autodoc_spia |
| Spia, lato | destra | da_confermare | aclassclub_spia, autodoc_spia_003 |
| Dietro, di serie | disco pieno 276 x 11, minimo 9 mm | catalogo | autodoc_dischi |
| Dietro, freno sportivo | 320 x 12, minimo 10 mm | catalogo | autodoc_dischi |
| Pastiglie dietro | WVA 22986, 106,2 x 48,8 x 17,3 mm, senza spia | catalogo | autodoc_pastiglie |
| Pinza dietro | un pistoncino da 38, flottante, ghisa, dietro l'asse | catalogo | autodoc_pinze, pkwteile_pinze |
| Freno di stazionamento | elettrico, un motorino per pinza | catalogo | autodoc_pinze, manuale_uso_2022 |
| Tubo dietro | 315 mm (TRW), M10x1 e occhiello M12; altri 316-345 | catalogo | autodoc_tubi |
| Attacco ruota | 5 fori su 112 mm, centraggio 67 mm | catalogo | autodoc_dischi, brembo |

I cataloghi non concordano su quale allestimento abbia quale disco: **si misura sull'auto**. Il gioco parte dal 305.

## Sospensioni

- **Davanti**: MacPherson (gebrauchtwagenberater, autodata). Stelo 22, morsetto 55, supporto A 247 323 00 20, ammortizzatori diversi a destra e a sinistra (autodoc_ammortizzatori, autodoc_duomo). La molla cambia con cambio e assetto: da confermare (`parti/sospensione_ant.md`).
- **Dietro: quasi di sicuro ponte torcente, ma va guardato il codice sull'auto.**

Perche' le fonti si contraddicono: la W177 esiste con tutti e due.

| Che cosa dice | Fonte |
|---|---|
| Codice **U54** = ponte torcente, **U55** = multilink. Dipende da peso, motore e accessori | motor_talk (un forum) |
| Bilstein vende per la 177.010 ammortizzatori marcati U54 e altri marcati U55 | mk_fahrwerk, autodoc_ammortizzatori |
| Sachs ha per la 177.010 tre ammortizzatori "ponte torcente", uno col codice A 177 320 65 03 | autodoc_ammortizzatori |
| A 180 d: ponte torcente | gebrauchtwagenberater |
| Alla nascita: la A 180 d ha SEMPRE il ponte torcente, il multilink non si poteva avere | autocar, completecar |
| Restyling, A 200 d a trazione anteriore: molle e ponte torcente | thecarspec |
| SKF, FAG e gli altri vendono per la 177.010 due mozzi dietro e due sensori giri: U54 e U55 | autodoc_mozzi, autodoc_abs |
| Dietro il multilink e' obbligato con la trazione integrale | autozine |

Le prove inglesi del 2018 parlano della A 180 d col vecchio 1.5, non di questa. Nessuna fonte trovata nomina l'asse di QUESTA versione del 2025. Quindi: **stato `da_confermare`**. Se l'utente non risponde, al passo 4 si modella il ponte torcente e lo si scrive.

Come saperlo in un minuto: cercare U54 o U55 nella lista degli equipaggiamenti (libretto digitale o officina autorizzata, col numero di telaio). Oppure guardare sotto: una sola traversa che unisce le due ruote = ponte torcente; tanti bracci e un telaietto = multilink.

## Ruote

Gomme 205/60 R16 di serie (adac), cerchio in lega 6,5J x 16 ET 44, codice A 177 401 01 00 (negozio_casa, kunzmann). Altre misure possibili: 17 e 18 pollici. Bulloni M14x1,5 a sfera, 130 Nm in due giri (manuale_uso). Sensori di pressione nelle ruote (adac); il manuale d'uso parla anche di auto senza.

Pressione delle gomme: non raccolta. Vale l'etichetta sull'auto.

## Liquidi e gas

Nessuna quantita' qui sotto e' sicura: tutte `da_confermare`.

| Cosa | Che cosa dicono le fonti |
|---|---|
| Olio motore | 6,8 l quasi tutti i venditori per questo motore, 6,5 uno solo, 5,5 repareo |
| Olio del cambio | 5,5 l (repareo), 6 l (kit tecmotor), 8 l (gearboxlist). Tipo MB 236.22 |
| Gas del clima | R-1234yf, 630 g: dato di A 180 e A 250 a benzina. Per alcune il catalogo cita anche R-134a, 690 g |

Il gas e la carica giusti sono scritti sull'etichetta nel vano motore.

## Che cosa monta (adac, di serie)

Airbag guida, passeggero, laterali davanti, a tendina, ginocchia di chi guida. Laterali dietro: a pagamento. ABS, ESP, controllo di trazione, assistente di frenata. Frenata automatica in citta', avviso di collisione, mantenimento di corsia, riconoscimento pedoni, limitatore, partenza in salita, telecamera dietro, sensori luce e pioggia, cofano attivo per i pedoni, avviamento e spegnimento automatici.

Non trovato: se sulla A 180 d c'e' la rete a 48 volt (le benzina "mild hybrid" ce l'hanno; adac non la nomina qui).

## Richiami da ricordare (adac)

- **Agosto 2024**: il fusibile pirotecnico puo' allentarsi, auto con guida a sinistra costruite tra gennaio e novembre 2024. Un'auto del 2025 di solito e' fuori, ma quella vera va controllata col telaio.

## Da guardare sull'auto vera

1. Codice U54 o U55, oppure una foto da sotto, dietro.
2. Dischi davanti e dietro: diametro (metro) e spessore (calibro), e il MIN TH stampato.
3. Misura delle gomme, sul fianco.
4. Codici di motore e cambio: libretto e targhette.
5. Etichetta del gas del clima.
