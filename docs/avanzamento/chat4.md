# Chat 4: misure da verificare

## Blocco 1, plancia: FATTO

**PLANCIA PRONTA**

Per chi ci lavora sopra:

- **Radio** (chat 1): vano DIN in `vano_plancia`, centro a su 735, y -678, faccia a z 725. Dietro sono liberi 160 mm per il corpo (182 x 53) e 30 per le spine, tenute in alto (su 731-757): sotto passa il condotto del parabrezza. Lo prova `test_posto_per_la_radio`. Misure in `blender/plancia.py`: `Z_RADIO`, `RADIO`, `PROFONDITA_RADIO`.
- **Faccia laterale** a z 685 (`Z_FACCIA`): sportello dell'airbag del passeggero nelle foto da y -446 a -222, su 610-700, sopra il cassetto (`FINESTRA_CASSETTO`, ora 490-606). Bocchette laterali a 538 mm dal centro.
- **Consolle** (`CONSOLLE`): tre facce verticali a z 725, 733 e 745.
- **Mobiletto**: torretta tra z 760 e 921, vaschetta con la presa P50 davanti, z 590-775. Sempre da `blender/mobiletto_comune.py`.
- **Chat 2**: i pezzi della plancia (gruppo 11) si possono vestire. Quelli gia' vestiti hanno i campi rifatti.

Trovato (posizioni nelle coordinate dell'auto, z = indietro dall'asse anteriore):

- **La radio non sta dietro i comandi**: sta in cima alla consolle, sotto un vano aperto e sopra le due bocchette centrali. Disegni Fiat 7040A78 (2753191) e 7040A72 (2753190).
- Profondita' della plancia, dalle feritoie del parabrezza alla faccia della radio: circa 325 mm, nel modello erano 190. Ricostruzione 3D da tre foto dello stesso pezzo usato, codice 735320567; scala = apertura DIN da 182 mm.
- Nuova faccia: circa z 725 alla radio, 685 ai lati. Prima 627 dappertutto.
- Volante: mozzo a circa z 807 (era 760), dal disegno quotato Fiat 2751165, che ne mostra la sagoma.

## Blocco 2, flangia di scarico: FATTO

**FLANGIA PRONTA**

- Non era una flangia: due collari con un dado solo, M10x1,25 a 40 Nm (disegni Fiat 2046238 e 2046237). Dettagli in `docs/parti/scarico.md`.
- Pezzi: nuovo `fascetta_catalizzatore`; rifatti `fascetta_scarico`, `dado_scarico` (ora 2), `guarnizione_scarico` (anello), `tubo_scarico_centrale`, `collettore_scarico`; ritoccato `silenziatore_post`.
- **Chat 2**: `fascetta_catalizzatore` ha gli stessi materiali di `fascetta_scarico` (`staffa` = bullone, `sella` = nastro) e va vestito col gruppo 7.

## Blocco 3, vaschetta dell'acqua: FATTO

- Senza clima e' **attaccata al fianco destro del radiatore** (manuale Fiat 1088B20, disegni 2046255 e 2045476). Col clima e' separata.
- Rifatti `vaschetta_acqua` (cilindro, collo inclinato) e `radiatore` (spostato di 73 mm a sinistra); mossi il bocchettone del termostato e il capo del tubo di ferro. Tolti `tubo_vaschetta`, `tubo_sfiato`, `fascetta_piccola`, `staffa_vaschetta` e i loro passi: le viti M6 della scocca ora sono 2.
- Il liquido ha due materiali: `liquido` (sale e scende) e `liquido_sotto` (fermo).

## Blocco 4, riscaldamento e litri: FATTO

- **Litri: 4,6** (manuale Fiat 2751183, 1.2 8v). I 6,5 erano della 1.3 Multijet.
- **Manicotti del riscaldamento**: nessuna quota cambiata. Lo schema Fiat mostra una giunta a meta' strada su tutti e due: spiega il ricambio da 265 mm. Da misurare sull'auto.

## Blocco 5, paraurti e volano: FATTO

- **Paraurti in alto: 3 viti**, non 4 (disegni Fiat 2046253 e 2046259): due ai lati, una accanto alla serratura.
- **Viti del volano: M8x1,25 a 44 Nm** (Fiat 2751297), non M10.

## Blocco 6, coppie: FATTO

- 109 coppie su 122 hanno ora una fonte: elenco in `docs/parti/coppie.md`. Cambiate nel modello anche le viti che la tabella smentiva: ingranaggio dell'albero M11x1, cappelli camme M8, scatola sterzo M12.
- Valori molto diversi da prima: semiasse 240 (era 185), bielletta 50 (23), banco 20 + 90 gradi (40 + 90), ruote 86 coi cerchi in acciaio (98).
- Senza fonte: ghiera della pompa benzina, corona, snodo della cremagliera, sensore ABS, staffe di batteria e radiatore, supporto batteria, canister, ventola. Traverse davanti: il manuale da' due valori.

## Blocco 7, quote stimate: FATTO quel che ha una fonte

- Dal manuale: supporti delle camme 24, punterie 34,985, gioco valvole 0,40, perni di banco, pistoni, luce delle fasce, corsa del pedale frizione, olio del cambio, filetti di fuso, mozzi, supporto pinza e cilindretto.
- **Sbalzo davanti 713** (era 700) e dietro 526: paraurti, targa, fendinebbia e i loro fili spostati.
- Non concordano, lasciate e annotate nella scheda: stelo valvole (5 o 7), alzata camme, molle, barra stabilizzatrice (19 o 20), dischi frizione, spinotto e piede di biella.

## Da misurare sull'auto

| Cosa guardare | Attrezzo | Nel modello |
|---|---|---|
| Vaschetta attaccata al fianco destro del radiatore? Diametro e altezza del cilindro | occhi, calibro o metro da sarta | attaccata, 96 e 202 mm |
| Numero del motore: prima o dopo 2533529 | torcia | stelo valvole da 5 mm (dopo); prima e' da 7 |
| I due manicotti alla paratia hanno una giunta a meta'? Lunghezza dei tratti | torcia, metro da sarta | un pezzo solo, 735 e 387 mm |
| Manicotto alto del radiatore: lunghezza | metro da sarta | 410 mm (ricambi: 370-410) |
| Plancia: dalle feritoie del parabrezza alla faccia della radio; larghezza tra gli spigoli | metro rigido | 308 e 1360 mm (foto: 325 e 1235) |
| Dadi dei due collari dello scarico: chiave | calibro o chiavi 15 e 17, auto sui cavalletti | 17 |
| Barra stabilizzatrice: diametro | calibro, auto sui cavalletti | 19 mm (Fiat: 20) |
| Molle: filo e spire, davanti e dietro | calibro, auto sui cavalletti | 12 mm e 5,8 spire (Fiat: 11,6 e 4,09; dietro 12 e 4,5) |

Volante (dado M16 o vite M12?): solo quando si smonta per altri motivi, perche' c'e' l'airbag.

## Fonte nuova per tutti

Il manuale si scarica anche dalla shell con `curl`, disegni compresi: `https://4cardata.info/elearn/169/2/2009000/2000901/2001392` (dati tecnici: coppie, quote del motore, capacita', dimensioni) e `https://4cardata.info/image/schemes/fiat/<numero>.png`.
