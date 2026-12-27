# Climatizzatore

La versione **col clima** della Panda 1.2 8v: 43 pezzi, 63 posizioni. Vista "Clima" (Insieme), scheda **Gas clima** nella Diagnosi, gruppo "Climatizzatore" in Impara.

![Il gas nel circuito](../img/clima_circuito.jpg)
![La stazione di ricarica](../img/clima_stazione.jpg)
![La stazione nella Diagnosi](../img/clima_ricarica.jpg)

## Che cosa c'e'

- **Circuito del gas**: compressore a spirali con frizione smontabile, condensatore col filtro disidratatore, tre tubi, valvola di espansione, evaporatore, sensore di pressione, prese alta e bassa, sei anelli verdi.
- **Attorno**: staffa, cinghia 5PK1145, tenditore, alternatore, puleggia dell'albero, supporto motore, radiatore piu' alto, ventola, vaschetta separata, scatola dell'aria, scarico della condensa, filtro abitacolo.
- **Stazione**: manometri, bilancia, pompa del vuoto, ampolle, tubi rosso e blu. Senza marca.

Nella vista: trasparenza, frizione che attacca, spirale che orbita, gas colorato per stato, lancette vere. Poi 14 smontaggi e il rimontaggio. In "Clima" ruota e sospensione spariscono dal disegno mentre si lavora: sull'auto si toglie solo la ruota.

## I fili

`cablaggio_clima`: 3,4 metri, 13 tratti, dalle spine M10 B (centralina motore) e B1 Y (fusibili) a frizione L20, sensore K120, termostato N86, pulsante H80 e masse C11 e C16. Nella vista, tre passi accendono un ramo alla volta. Collegamenti e masse dallo schema Fiat E6021; percorso, spessori e forma delle spine stimati.

Sull'auto questi fili stanno dentro i fasci grandi: qui sono un cablaggio a parte. `comandi_clima` e' il pannello del riscaldamento col pulsante in piu', posto e forma da guardare. `blender/clima_fili.py` scrive le spine, `strumenti/percorsi_clima.py` trova la strada. L'elettroventola resta collegata al cablaggio anteriore.

![I fili della frizione](../img/clima_fili.jpg)

## La stazione

`game/script/strumenti/ricarica_clima.gd` (che cosa succede) e `stazione_clima.gd` (pannello). Attacca, accendi, recupera, vuoto, tenuta, olio, tracciante, carica a peso. Gli sbagli si vedono nei manometri: senza vuoto l'alta sale, vuoto corto e la valvola gela, troppo gas e raffredda meno, perdita non riparata e il gas riesce. Cambiato un pezzo del circuito, la diagnosi propone "Non e' finita: vuoto e ricarica".

Nella carriera chi apre il circuito spende un'ora di stazione in piu' (stimata). La carica sbagliata si guarisce direttamente con la stazione, senza ordinare pezzi.

## La fisica

`game/script/clima_gas.gd` e `tests/clima_gas.py`: gli stessi conti, da cambiare insieme.

- **Con fonte**: curva di saturazione dell'R134a (tabella pubblicata), carica 500 g piu' o meno 40, olio da aggiungere (filtro 15 cm3, condensatore 40, evaporatore 40, tubi 5 al metro), campo del sensore 3,018-29,508 bar.
- **Modello semplice, tarato sui valori usuali**: come si spostano pressioni e temperature con un difetto, volume del circuito, tempi di vuoto, grammi d'acqua, gradi alle bocchette. Serve a imparare il ragionamento. Tutti i numeri valgono con 25 gradi fuori.

## Diagnosi

21 guasti e 16 prove: condensatore bucato, anello che perde, tubo corroso, tubo schiacciato, valvola chiusa, acqua nel gas, compressore stanco, troppo gas, aria nel gas, sensore che mente, frizione che slitta, cuscinetto, tenditore, filtro, muffa, condensa tappata, e cinque elettrici (F19, T05, bobina, termostato, filo). Tavola "Climatizzatore" dello schema (E6020 ed E6021).

## Fonti

Manuale Fiat su 4cardata.info: smontaggi 2752877-2752892, ricarica 2752386, coppie 2745917, gas 2751365, schemi 2751603 e 2751615, precauzioni 2753575. Cataloghi: vedi `fonti` in ogni scheda.

Coppie dal manuale: compressore e staffa 50 Nm, raccordi sul compressore 9, altri raccordi M6 da 7 a 11. Sensore 8 Nm dal manuale della Grande Punto, stesso sensore. **Da confermare**: valvola 5 Nm, piattello 13 Nm.

**Contraddizione**: per il manuale l'attacco della bassa e' il piu' largo; la norma SAE J639 dice 13 mm la bassa e 16 mm l'alta. Il modello segue la norma: va misurato.

## Che cosa e' stimato

Posizioni di compressore, staffa e tenditore, percorsi dei tubi, forma di staffa e scatola, spirali, ventola, gioco della frizione 0,35-0,65 mm, 3,7 ohm della bobina. Lunghezza della cinghia, misure di condensatore, evaporatore, filtri, puleggia e bocche sono di catalogo.

Non rifatti per il clima, quindi in contrasto nel modello: fori della staffa nel basamento, traversa e staffe del radiatore, scatola del riscaldamento della versione senza clima (al suo posto c'e' `scatola_clima`; il radiatore del riscaldamento dentro non e' disegnato). La vista "Clima" non mostra i manicotti dell'acqua.

## Da misurare sull'auto (se ha il clima)

1. Calibro: diametro delle due prese di servizio, senza tappo.
2. Spessimetro: gioco tra piattello e puleggia, in tre punti.
3. Tester: ohm della bobina a spina staccata.
4. Foto: staffa del compressore da sotto, percorso dei tubi, etichetta coi grammi di gas.
5. Metro: altezza del radiatore e distanza dal condensatore.

## Attenzione

Il gas si recupera, mai all'aria. Chi lo maneggia per mestiere ha l'attestato F-gas: il resto (filtro, frizione, cinghia, fili, misure) si puo' fare da soli.

## Prove

`tests/test_clima.py`, `tests/test_clima_gas.py`, `game/test/solo_clima.gd`; lezioni in `solo_scuola.gd`, `solo_elettrica.gd`, `solo_teoria.gd`.
