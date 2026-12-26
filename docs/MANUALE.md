# Passi del gioco e manuale Fiat

L'utente (26 dicembre 2026) vuole i passi **il piu' fedeli possibile ai manuali di riparazione**. La fonte e' il manuale elettronico Fiat, versione 1.2 8v:
`https://4cardata.info/elearn/169/2/2009000/2000901/2001394/<id>` procedure, `/2001392/<id>` tabelle delle coppie, `/2001393/<id>` schemi.
Non copiare nella repo testi ne' disegni: si riscrivono i fatti (ordine, coppie, misure, avvertenze) con parole nostre.

## Come si confronta un gruppo

1. Aprire l'indice del gruppo e leggere le procedure "R.R." (togli e rimetti) dei suoi pezzi.
2. Segnare: ordine, che cosa va tolto prima, coppie, attrezzi speciali, misure, avvertenze.
3. Correggere `PASSI` e i testi. Se l'ordine cambia, rifare `solo_gioco`, `solo_lavoro` e la prova della vista.
4. Aggiornare la tabella qui sotto. Dove il manuale si contraddice, dirlo nel testo del passo.

| Gruppo | Indice | Vista | Stato |
|---|---|---|---|
| 33 Freni | 2752705 | Davanti, Freno dietro, Freni | Davanti: letto, coppie, avvertenze e ordine a posto. Resto da fare |
| 44 Sospensioni e ruote | 2752792 | Davanti, Al banco, Assale dietro | Davanti: letto, coppie e avvertenze a posto. Dietro da fare |
| 41 Sterzo | 2752774 | Sterzo | Da fare |
| 10 Motore | 2752397 | Motore, Raffredd., Aria, Benzina, Scarico | Solo le coppie e i giochi delle valvole |
| 18 Frizione | 2752644 | Cambio, Comandi | Da fare |
| 21 Cambio | 2752657 | Cambio | Solo coppie della campana e olio |
| 27 Trasmissione | 2752697 | Davanti | Da fare |
| 50 e 55 Ausiliari, elettrico | 2752843, 2752923 | Tergi, Elettrico | Tergi fatto |

## Davanti: che cosa dice di diverso il manuale

- **Pinza e supporto (fatto, 26 dicembre 2026)**. Procedure 2752712 e 2752713: prima la pinza, poi le pastiglie, poi il supporto con le sue due viti, poi il disco. Nel gioco sono i passi "Svita il perno di guida" e "Togli la pinza". Il manuale non parla di coppiglia e perno inferiore: li abbiamo perche' si vedono sui ricambi. Dove appendere la pinza lo dicono le nostre prove, non il manuale.
- **Vite della pinza**. I disegni mostrano una vite a testa esagonale sul lato interno, M10x1,25. Il nostro `perno_guida_pinza_ant` ha l'esagono incassato, visto in una foto di catalogo. Va guardata sull'auto.
- **55 o 57 Nm** per quella vite: 5,5 daNm nella tabella (2745904), 5,7 nelle procedure. Non e' chiaro se valga anche per le due viti del supporto sul montante.
- **Braccio sulla traversa**: 120 Nm nella tabella (2751329), 85 nella procedura (2752798). Si stringe con l'auto a terra e carica, 631 mm fra centro ruota e bordo del parafango.
- **Dado dello stelo**: 45 Nm nella tabella, 40 nella procedura (2752795).
- **Spurgo** (2752385): con l'apparecchio a pressione, prima le due pinze davanti e poi i due tamburi.

## Coppie che il manuale non ha ancora dato

`ghiera_pompa`, `staffa_batteria`, `supporto_batteria`, `staffa_radiatore`, `tirante_sterzo_ant` (snodo sulla cremagliera), `traversa_rinforzo_ant`, `traversa_superiore_ant`, `vite_canister`, `vite_corona`, `vite_ventola`.
