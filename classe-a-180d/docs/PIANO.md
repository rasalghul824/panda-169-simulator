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
| 2c | Semiassi, smontaggio del mozzo, cuscinetto rumoroso | **Fatto** il 28 dicembre 2026 |
| 3a | Ruota e freno posteriore: disco, pastiglie, pinza col motorino, supporto, parapolvere, tubo | **Fatto** il 28 dicembre 2026 |
| 3b | Freno di stazionamento: motorino che si cambia, alberino a mano, pinza e tubo dietro, due guasti, tre lezioni, teoria | **Fatto** il 28 dicembre 2026 |
| 3c | Mozzo dietro col cuscinetto (rumoroso, spaccato), sensore giri dietro, smontaggio del parapolvere dietro | **Prossimo** |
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

- **3c**: Mozzo (`mozzo_post`) e parapolvere sono gia' al loro posto: mancano i movimenti in `retrotreno.gd` e le strade di uscita. Il parapolvere e' stretto dalle quattro viti del mozzo: esce dopo di lui. Alle viti del mozzo si arriva da dietro: controllare con `prova_lavoro.gd`. Oggi le viti sono `vite_mozzo_ant` riusate, gia' montate anche dietro: manca `_svita`. Il sensore giri U54 (Hella 6PU 358 217-061, 46 mm) va nella torretta del coperchio del mozzo. Guasti: cuscinetto dietro, sensore giri dietro.
- **4**: `attacco_post` e' un segnaposto inventato: toglierlo, e con lui la staffa del tubo e l'appiglio del gancio. Posti in `freno_post.json` (`tubo.capo`, `moncone`). Prima leggere "Sospensioni" in `AUTO.md`: ponte torcente, salvo codice U55.
- **5**: Il montante ha un braccio per la testina (`testina` in `sospensione_ant.json`, stimato). La scatola va sul telaietto (forma da foto, altezze stimate); con lo sterzo la bielletta deve seguire l'ammortizzatore. Sterzata massima: 36 gradi stimati. La semiasse e' provata solo a ruote dritte: con lo sterzo il giunto della ruota si piega fino a circa 40 gradi e le cuffie vanno riprovate. La testina va staccata anche nelle viste Semiasse, Mozzo e Sospensione: aggiungere il passo.
- **6**: Il tubo rigido davanti e' uno spezzone (`raccordo_tubo_ant`). Lo spurgo oggi si legge soltanto: davanti, e dietro nelle lezioni `pinza_post` e `tubo_freno_post`. Aggiungere il passo in `pinza_posteriore.gd` prima di chiudere il modo officina.
- **14**: Il giunto interno finisce nel vuoto: `semiasse.interno` in `sospensione_ant.json` e' stimato. Rifarlo con l'uscita vera del cambio, l'albero intermedio a destra, paraolio e anelli di fermo. La sinistra (543 mm) e' `da_confermare`.
- **15**: `duomo_ant` e `longherone_ant` sono tratti di scocca inventati: rifarli col passaruota vero, e con lui l'attacco del tubo freno.
- **18**: Mancano cavo e spina di sensore giri e spia pastiglie. Portare il banco dei cavi (`script/cavi/`) e `strumenti/percorsi_elettrici.py`.
- **19**: Il banco da esercizio di `schema_elettrico.json` diventa lo schema vero.
- **21**: Portare stazione di ricarica e fisica del gas: vanno rifatte per R-1234yf, se e' lui.
- **22**: Il modo officina e la taratura del motorino nuovo si fanno con lo strumento: oggi si vedono soltanto. Portare `ascolto.gd`, `suoni_auto.gd`, `strumenti/suoni.py`. Scanner vero al posto di quello vuoto.
- **24**: Portare `scuola_elettrica.gd`, e `orecchio.gd` se al 22 ci sono i suoni. Disegni nuovi per diesel e doppia frizione.
- **25**: Portare `esame.gd`. Alzare `RIPOSO` in `carriera.gd`.
- **26**: Provare davvero `strumenti/apk.sh` e `strumenti/windows.sh`: copiati, mai lanciati.
