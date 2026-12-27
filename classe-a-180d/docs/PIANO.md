# Piano

Un passo per chat, il primo non finito. Troppo grande: dividerlo in a, b, c. La convergenza non si fa.

| N. | Passo | Stato |
|---|---|---|
| 0 | Le basi | **Fatto** il 27 dicembre 2026 |
| 1a | Freno anteriore: disco, pastiglie, pinza, supporto, mozzo | **Fatto** il 27 dicembre 2026 |
| 1b | Ruota anteriore: cerchio, gomma, bulloni, valvola | **Fatto** il 27 dicembre 2026 |
| 1c | Tubo del freno, sensore giri, parapolvere, spia pastiglie, spaccato del cuscinetto | **Prossimo** |
| 2 | Sospensione anteriore e semiassi |  |
| 3 | Ruota e freno posteriore, freno di stazionamento |  |
| 4 | Sospensione posteriore |  |
| 5 | Sterzo |  |
| 6 | Impianto freni, servofreno, ABS/ESP |  |
| 7 | Motore: basamento, albero, pistoni, lubrificazione |  |
| 8 | Motore: testata e distribuzione |  |
| 9 | Iniezione common rail: pompa alta pressione, rail, iniettori, filtro gasolio, serbatoio |  |
| 10 | Aria e turbo: filtro, turbocompressore, intercooler, tubi |  |
| 11 | Antinquinamento: EGR, catalizzatore, filtro antiparticolato, SCR e AdBlue. Solo cio' che questa versione monta davvero |  |
| 12 | Scarico |  |
| 13 | Raffreddamento |  |
| 14 | Cambio 8G-DCT: doppia frizione, ingranaggi, meccatronica, olio e filtro |  |
| 15 | Scocca, traverse e carrozzeria |  |
| 16 | Porte, vetri e portellone |  |
| 17 | Interni, plancia con i due schermi, sedili e airbag |  |
| 18 | Impianto elettrico: batteria, centraline, fusibili, sensori, cavi in 3D |  |
| 19 | Schema elettrico simulato, reti di bordo |  |
| 20 | Telecamere e radar di assistenza: dove sono, che cosa fanno, quando vanno ricalibrati |  |
| 21 | Climatizzatore e stazione di ricarica, col gas usato da questa versione |  |
| 22 | Diagnosi: guasti, prove, scanner, multimetro, oscilloscopio, suoni |  |
| 23 | Diagnosi diesel: pressione rail, ritorno iniettori, candelette, turbo, EGR, filtro antiparticolato, AdBlue |  |
| 24 | Impara: teoria con disegni che si muovono, lavori passo per passo, diagnosi guidata |  |
| 25 | Carriera: clienti, prezzi, casi difficili, esame finale |  |
| 26 | Controllo finale e versioni Android e Windows |  |

## Appunti per i passi

Cose lasciate indietro nel passo 0 ("gioco vicino" = quello nella cartella `game/` della repo).

- **1c**: Il foro del tubo nella pinza e' chiuso da un tappo arancione: toglierlo. Tubo: 550 o 575 mm, da chiarire. Tubo, sensore e parapolvere devono stare dentro il cerchio (raggio 181 davanti, 188 dietro) e lasciar uscire la ruota: aggiungerli a `montato()` in `test_freno_ant.py`, cosi' li controlla anche `test_ruota_ant.py`.
- **2**: L'ammortizzatore deve passare tra gomma e montante: la gomma arriva a z -102 nel sistema del disco. `alzata` oggi muove il pavimento: con l'auto intera va rifatta.
  Rifare `montante_ant` (provvisorio) e togliere `cavalletto_freno`; il gancio della pinza va sulla molla. Il mozzo si smonta qui.
  Portare `soffietto.gd` se serve per le cuffie. `tubo_flessibile.gd` c'e' gia'.
- **3**: Cerchio, gomma, bulloni e valvola sono gia' pronti: riusarli.
- **4**: Prima leggere "Sospensioni" in `AUTO.md`: ponte torcente, salvo codice U55.
- **18**: Portare il banco dei cavi (`script/cavi/`) e `strumenti/percorsi_elettrici.py`.
- **19**: Il banco da esercizio di `schema_elettrico.json` diventa lo schema vero.
- **21**: Portare stazione di ricarica e fisica del gas: vanno rifatte per R-1234yf, se e' lui.
- **22**: Portare `ascolto.gd`, `suoni_auto.gd`, `strumenti/suoni.py`. Scanner vero al posto di quello vuoto.
- **24**: Portare `scuola_elettrica.gd`, e `orecchio.gd` se al 22 ci sono i suoni. Disegni nuovi per diesel e doppia frizione.
- **25**: Portare `esame.gd`. Alzare `RIPOSO` in `carriera.gd`.
- **26**: Provare davvero `strumenti/apk.sh` e `strumenti/windows.sh`: copiati, mai lanciati.
