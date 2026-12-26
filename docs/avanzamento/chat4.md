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

## Fonte nuova per tutti

Il manuale si scarica anche dalla shell con `curl`, disegni compresi: `https://4cardata.info/elearn/169/2/2009000/2000901/2001392` (dati tecnici: coppie, quote del motore, capacita', dimensioni) e `https://4cardata.info/image/schemes/fiat/<numero>.png`.
