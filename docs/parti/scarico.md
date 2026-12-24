# Impianto di scarico

Dal catalizzatore alla coda, per la 1.2 8v 188A4.000 a due ruote motrici, Euro 3/4. La Euro 5 e la 4x4 hanno tubi diversi.
Collettore, catalizzatore e sonda lambda sono nel gruppo Motore: `docs/parti/motore.md`.

![Insieme](../img/scarico_insieme.png)
![Le due sonde lambda](../img/scarico_sonde.png)
![Staffa del catalizzatore](../img/scarico_staffa.png)
![Paracalore sotto il pavimento](../img/scarico_scudo.png)
![I gas nel silenziatore](../img/scarico_gas.png)

## Pezzi

| Pezzo | Quantita' | Quote da catalogo | Da verificare |
|---|---|---|---|
| Tubo di scarico centrale con flessibile | 1 | lunghezza 2130, diametro tubo 42, diametro capo 47 | 8 su 11 |
| Silenziatore posteriore | 1 | lunghezza 820, diametro tubo 44 | 6 su 8 |
| Guarnizione della flangia di scarico | 1 | nessuna | 2 su 2 |
| Dado dello scarico | 5 | diametro filetto 8 | 3 su 4 |
| Fascetta dello scarico | 1 | diametro 48, diametro filetto 8 | 2 su 4 |
| Gommino dello scarico | 4 | altezza 54, larghezza 43, spessore 24.8 | 2 su 5 |
| Gancio sulla scocca | 4 | nessuna | 2 su 2 |
| Paracalore del catalizzatore | 1 | nessuna | 4 su 4 |
| Vite del paracalore | 6 (2 al catalizzatore, 4 al pavimento) | nessuna | 6 su 6 |
| Staffa del catalizzatore | 1 | nessuna | 3 su 3 |
| Vite della staffa | 3 | nessuna | 6 su 6 |
| Paracalore sotto il pavimento | 1 | nessuna | 5 su 5 |

In tutto 49 quote da verificare, piu' le tre dell'arco nella traversa.

## Come funziona nel modello

- **Flessibile**: dando gas il motore gira di 2 gradi sui supporti e la flangia si sposta di circa 6 mm. Il tubo davanti lo segue, quello dietro sta fermo, la calza si deforma in mezzo. I 2 gradi sono un'ipotesi.
- **Silenziatore**: tre camere e tre tubi. I gas vanno in fondo, tornano davanti e ripartono verso la coda. Schema tipico, non quello vero della Panda.
- **Gommini**: due fori. In alto il gancio della scocca, in basso il perno del tubo. Quattro, tutti uguali (Walker 80211, dato sia per il tubo sia per il silenziatore).
- **Innesto**: il tubo da 44 del silenziatore entra 50 mm nel capo da 47 del tubo centrale, stretto da una fascetta da 48.
- **Ordine di smontaggio**: paracalore, silenziatore, tubo centrale, collettore. E' quello del manuale elettronico Fiat (operazione 1076B10). Il manuale smonta prima anche il filtro aria: ora c'e', nella vista 'Aria'.

## Percorso

Sotto coppa e barra, sotto un arco della traversa, lungo il pavimento, sopra l'assale. Luce da terra a ruote cariche: 114 mm. **E' un'ipotesi**: di catalogo sono solo le lunghezze (2130 e 820 mm) e i diametri.

## Pezzi modificati

| Pezzo | Prima | Ora | Perche' |
|---|---|---|---|
| Collettore di scarico | flangia tonda liscia | flangia a tre prigionieri M8, due borchie M6 | Per attaccare tubo e paracalore |
| Traversa | tre fori di alleggerimento | due fori e un arco, raggio 30 | Senza arco il tubo passava 20 mm piu' in basso |

## Masse

| Pezzo | Modello | Cataloghi |
|---|---|---|
| Tubo centrale | 3,7 kg | 3,1 - 3,5 kg |
| Silenziatore | 5,0 kg | 5,4 - 5,8 kg |

## Cosa provano i test

Solidi chiusi, ingombri e diametri di catalogo, masse, **nessun contatto con tutta l'auto attorno**, col motore inclinato di 2 gradi nei due versi e con l'assale da tutto giu' a tutto su, dadi e viti in presa, gommini trattenuti, luce da terra, una pallina da 20 mm che percorre la strada dei gas.

## Da verificare sull'auto

- **Due o tre prigionieri** alla flangia del catalizzatore, e il loro interasse.
- **Il tubo passa sopra o sotto l'assale**, e da che lato sta il silenziatore.
- Se la traversa ha davvero un arco, o se il tubo ci passa sotto.
- Quanti gommini, quali e dove. Alcuni kit ne danno di due tipi per il solo silenziatore.
- Forma e dimensioni del corpo del silenziatore.
- **Seconda sonda lambda**: ora modellata sul tubo d'uscita del catalizzatore (`sonda_valle`). Controllare punto e lunghezza del cavo.
- **Staffa del catalizzatore**: citata in un forum. Forma, posto e viti (due M8 sul basamento, una sul tubo) sono inventati per stare tra filtro olio e catalizzatore.
- **Paracalore sotto il pavimento**: forma, lunghezza e quattro viti M6 su distanziali saldati al pianale sono un'ipotesi. Lungo 355 mm: piu' indietro sporge la vite del sedile destro. Guardare da sotto quanto e' lungo.
- **Dadi della flangia**: il manuale Fiat parla di un dado M10x1,25 a 40 Nm (pagina 2752513), qui sono tre M8.
- Coppie: 25 Nm alla flangia e 20 Nm alla fascetta sono solo un ordine di grandezza.

## Non modellati

Paracalore del silenziatore. Nel gioco il silenziatore si toglie scendendo e attraversa l'assale: sull'auto va ruotato per sfilarlo.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2752511
- https://aftersales.fiat.com/elearnsections/frmMainPage.aspx?nodeID=2752508&languageID=2&markID=1&modelID=2000044&valID=2000900&prodID=169000000&modelName=Fiat+-+169+-+Panda&langDesc=English&sectionName=Procedure&validityName=1.1
- https://www.auto-doc.ie/car-parts/exhaust-pipes-10415/fiat/panda/panda-169/17628-1-2-169-axb11-169-axb1a
- https://www.auto-doc.it/pezzi-di-ricambio/marmitta-10414/fiat/panda/panda-169/26621-1-2-natural-power-169-axb1a
- https://www.autodoc.parts/car-parts/holder-exhaust-system-10427/fiat/panda/panda-169/17628-1-2-169-axb11-169-axb1a
- https://www.autoparti.it/fiat/panda-169/18093/10414/marmitta
- https://www.ebay.co.uk/b/bn_1284799
- https://www.espertoautoricambi.it/fiat-ricambi/panda-169/17628/10414/marmitta
