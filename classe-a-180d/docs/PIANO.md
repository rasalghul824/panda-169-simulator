# Piano

Un passo per chat, il primo non finito. Troppo grande: dividerlo in a, b, c. La convergenza non si fa.

| N. | Passo | Stato |
|---|---|---|
| 0 | Le basi | **Fatto** il 27 dicembre 2026 |
| 1a | Freno anteriore: disco, pastiglie, pinza, supporto, mozzo | **Fatto** il 27 dicembre 2026 |
| 1b | Ruota anteriore: cerchio, gomma, bulloni, valvola | **Fatto** il 27 dicembre 2026 |
| 1c | Tubo del freno, sensore giri, parapolvere, spia pastiglie, spaccato del cuscinetto | **Fatto** il 28 dicembre 2026 |
| 2a | Montante vero, ammortizzatore, molla, supporto; gamba tolta e aperta al banco | **Fatto** il 28 dicembre 2026 |
| 2b | Braccio, sfera, barra stabilizzatrice, biellette, telaietto davanti quanto basta | **Fatto** il 28 dicembre 2026 |
| 2c | Semiassi, smontaggio del mozzo, cuscinetto rumoroso | **Prossimo** |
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

- **2c**: Lo spaccato del mozzo c'e' gia' (variante `spaccato`): aggiungere il guasto del cuscinetto rumoroso. Scanalato 32 mm da catalogo, 33 denti stimati: cercare la semiasse della 177.010. Il collo dell'occhiello del tubo non deve toccarla. Forse il sensore giri entra dalla finestra in basso del montante: guardare.
  La semiasse va da (0, 0) verso l'auto, sopra il braccio e davanti al corno del telaietto (`corno_telaietto`). Quando il montante scende di 130 mm deve seguirlo o uscire dal mozzo: aggiungere il passo se serve. A terra l'auto e' piu' bassa di 66 mm e inclinata di 1,9 gradi: usare `Posa` in `tests/braccio.py`.
  Il fondo del giunto non deve toccare braccio, bielletta e barra. Per togliere il mozzo riusare i passi di `braccio_anteriore`.
- **3**: Cerchio, gomma, bulloni e valvola sono gia' pronti: riusarli.
- **4**: Prima leggere "Sospensioni" in `AUTO.md`: ponte torcente, salvo codice U55.
- **5**: Il montante ha un braccio per la testina (`testina` in `sospensione_ant.json`, stimato). La scatola va sul telaietto (forma da foto, altezze stimate); con lo sterzo la bielletta deve seguire l'ammortizzatore. Sterzata massima: 36 gradi stimati.
- **6**: Il tubo rigido davanti e' uno spezzone (`raccordo_tubo_ant`). Lo spurgo oggi si legge soltanto.
- **15**: `duomo_ant` e `longherone_ant` sono tratti di scocca inventati: rifarli col passaruota vero, e con lui l'attacco del tubo freno.
- **18**: Mancano cavo e spina di sensore giri e spia pastiglie. Portare il banco dei cavi (`script/cavi/`) e `strumenti/percorsi_elettrici.py`.
- **19**: Il banco da esercizio di `schema_elettrico.json` diventa lo schema vero.
- **21**: Portare stazione di ricarica e fisica del gas: vanno rifatte per R-1234yf, se e' lui.
- **22**: Portare `ascolto.gd`, `suoni_auto.gd`, `strumenti/suoni.py`. Scanner vero al posto di quello vuoto.
- **24**: Portare `scuola_elettrica.gd`, e `orecchio.gd` se al 22 ci sono i suoni. Disegni nuovi per diesel e doppia frizione.
- **25**: Portare `esame.gd`. Alzare `RIPOSO` in `carriera.gd`.
- **26**: Provare davvero `strumenti/apk.sh` e `strumenti/windows.sh`: copiati, mai lanciati.
