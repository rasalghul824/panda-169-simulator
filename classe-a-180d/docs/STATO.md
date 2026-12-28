# Stato

Aggiornato: 29 dicembre 2026. **Fatti i passi 0, 1a, 1b, 1c, 2a, 2b, 2c, 3a, 3b e 3c. Prossimo: passo 4, sospensione posteriore** (`PIANO.md`).

## Che cosa c'e'

- Il gioco parte da solo da questa cartella: menu, officina coi clienti, officina libera, Impara, diagnosi, cassetta degli attrezzi.
- **Ruota anteriore**: cerchio in lega da 16, gomma 205/60 R16, cinque bulloni, valvola col sensore (`parti/ruota_ant.md`). Si allenta a terra, si alza, si toglie; al ritorno 80 e poi 130 Nm, in diagonale.
- **Freno anteriore completo**, 23 pezzi, da nuovo e da usato: con la ruota si smonta e si rimonta in 40 passi, a destra e a sinistra (`parti/freno_ant.md`). Il montante e' rifatto dalla foto di quello vero.
- **Ruota e freno posteriore** (`parti/freno_post.md`): disco pieno, pastiglie, pinza col motorino del freno di stazionamento, supporto, tubo, parapolvere, mozzo. Vista nuova da 26 passi, due lati. Nel modo officina si vede dentro la pinza. Il pezzo che li regge e' un segnaposto.
- **Freno di stazionamento, pinza e tubo dietro** (`parti/freno_post.md`): il motorino si cambia da dietro con due viti (12 passi) e l'alberino si gira a mano; la pinza e il tubo si cambiano aprendo l'impianto (20 passi). Spie e automatismi dal manuale d'uso ufficiale.
- **Mozzo, parapolvere e sensore giri dietro** (`parti/mozzo_post.md`): vista nuova da 34 passi, due lati. Mozzo rifatto dal disegno quotato di FAG, con variante spaccata e rumorosa. Il sensore si cambia da dietro senza toccare il freno; il parapolvere esce dopo il mozzo.
- **Gamba molleggiata**: ammortizzatore, molla, supporto, cuscinetto, tampone, cuffia (`parti/sospensione_ant.md`). Si toglie dall'auto in 28 passi e si apre al banco in 14. Abbassando l'auto la molla si carica davvero.
- **Braccio e barra** (`parti/braccio_ant.md`): braccio con sfera e silent block, bielletta, barra stabilizzatrice, telaietto. Vista nuova da 18 passi, viti del braccio strette a terra. Scendendo e salendo, braccio, barra e bielletta seguono l'auto. La colonnina finta non c'e' piu'.
- **Semiasse e mozzo** (`parti/mozzo_semiasse_ant.md`): semiasse coi due giunti che si piegano, quello interno che scorre, le cuffie che li seguono; destra e sinistra di lunghezza diversa. Due viste nuove: Semiasse (18 passi) e Mozzo (38 passi). Per togliere la gamba ora si sfila anche la semiasse.
- **Tubo del freno** che si piega e segue la pinza fino al gancio, **sensore giri**, **parapolvere**, **spia delle pastiglie** (solo a destra), **cuscinetto spaccato** con le sfere (pezzo Mozzo, variante Spaccato).
- Ventisette guasti: cuscinetto dietro rumoroso, sensore giri dietro ossidato, motorino del freno di stazionamento bloccato, pinza dietro bloccata, pastiglie dietro finite, freno dietro che resta tirato, disco dietro consumato, cuscinetto rumoroso, cuffia della semiasse strappata, giunto che scatta, sfera col gioco, silent block crepato, bielletta che batte, ammortizzatore che perde, molla spezzata, cuscinetto del duomo, supporto ceduto, disco, pastiglie, perno della pinza, tubo gonfio, sensore giri, filo della spia, parapolvere piegato, gomma consumata ai bordi, cerchio piegato, valvola che perde. Quaranta prove per trovarli.
- Ventuno lezioni pratiche (cuscinetto, sensore giri e parapolvere dietro, motorino, pinza e tubo dietro, pastiglie dietro, dischi dietro, semiasse, mozzo, braccio, bielletta, togliere la gamba, aprirla al banco, ruota, pastiglie, dischi, perni, tubo, sensore giri, parapolvere) e due di teoria (il fusibile, il freno di stazionamento elettrico).
- Attrezzi nuovi: l'arretratore per pistoncini, la chiave combinata da 21, la bussola a stella E14.
- Un banco elettrico da esercizio. **Non e' lo schema dell'auto.**
- Identita' dell'auto e fonti: `AUTO.md`, `FONTI.md`.

![Mozzo dietro](img/mozzo_post_dietro.jpg)
![Mozzo dietro spaccato](img/mozzo_post_spaccato.jpg)
![Sensore giri dietro](img/sensore_post_sfilato.jpg)
![Mozzo dietro tolto](img/mozzo_post_tolto.jpg)
![Freno dietro](img/freno_post_nuovo.jpg)
![Modo officina](img/freno_post_officina.jpg)
![Viti del motorino](img/motorino_viti.jpg)
![Alberino girato a mano](img/motorino_alberino.jpg)
![Pinza che se ne va](img/pinza_post_staccata.jpg)
![Teoria del freno di stazionamento](img/teoria_stazionamento.jpg)
![Semiasse](img/semiasse_nuova.jpg)
![Mozzo tolto](img/mozzo_tolto.jpg)
![Braccio e barra](img/braccio_nuovo.jpg)
![Sfera staccata](img/sfera_staccata.jpg)
![Sospensione](img/sosp_nuova.jpg)
![Montante abbassato](img/montante_abbassato.jpg)
![Gamba aperta al banco](img/gamba_banco.jpg)
![Ruota nuova](img/ruota_nuova.jpg)
![Ruota usata](img/ruota_usata.jpg)
![Freno nuovo](img/freno_nuovo.jpg)
![Freno usato](img/freno_usato.jpg)
![Pinza appesa col tubo](img/freno_pinza_appesa.jpg)
![Tubo e spia](img/tubo_e_spia.jpg)
![Cuscinetto aperto](img/cuscinetto_spaccato.jpg)
![Il menu](img/menu.jpg)

## Copiato dal gioco vicino

Visore, officina, banco, materiali e shader, cassetta con 158 attrezzi, viti e coppie, calcolo del circuito, multimetro, oscilloscopio, scuola pratica e teoria, carriera, salvataggi, script di prova e foto.

Cambiato copiando:

- Il visore non conosce piu' nessun pezzo: legge `game/script/catalogo.gd`.
- `paziente.gd` e `segnali.gd` rifatti vuoti: quelli di prima erano un motore a benzina.
- Il calcolo del circuito non ha piu' nomi di pezzi dentro.
- Nel pannello le quote senza fonte lo dicono: "(stimato)", "(da confermare)".
- Il serraggio conosce la coppia in due giri, e la bussola lunga non scende piu' sotto la testa del bullone.
- Il multimetro contava male gli hertz lenti: corretto qui. Nell'altro gioco c'e' ancora.

## Non copiato, e quando arriva

Banco dei cavi (18), scanner vero (19 e 22), stazione del clima (21), suoni (22), lezioni di diagnosi (24), esame (25). Erano legati ai guasti dell'altra auto. Lo scanner si apre e dice che non ci sono ancora centraline.

## Stimato o mancante

- Gamba: inclinazione, lunghezza dell'ammortizzatore, molla (cambia con l'assetto) e posto della staffa del tubo stimati o da confermare. **Coppie di dado dello stelo, duomo e morsetto non trovate**: il gioco usa un ordine di grandezza da altre Mercedes e lo dice. Compressore non disegnato, duomo inventato.
- Semiasse: codice destro, 505 mm, denti e filetto da catalogo; **sinistra (543 mm) e suo codice da confermare**. Dove finisce il giunto interno e' stimato: cambio e albero intermedio non ci sono. Forma da foto, dentro dei giunti semplificato. **Coppie della vite della semiasse e delle viti del mozzo non trovate.** Che si sfili per togliere la gamba viene dai conti del modello.
- Braccio e barra: lunghezze, filetti e pesi da catalogo; altezze, posti e viti stimati. Telaietto da foto, codice da confermare col telaio. Longherone inventato. **Coppie di sfera, bielletta, braccio e barra non trovate.** Che la sfera vada staccata per togliere la gamba viene dai conti del modello.
- Freno: forme di pinza, supporto, perni e pastiglie stimate; misure delle viti e **tutte le coppie da confermare** (forum). Del disco il minimo non concorda: 25,4 o 25 mm.
- Freno dietro: misure principali e codici da catalogo, forma da foto, posti stimati. **Nessuna coppia trovata.** La pinza pesa meno del catalogo (1,74 contro 2,43 kg). Codice del parapolvere e asse U54 da confermare. Dentro la pinza: disegno nostro. Modo officina solo da guardare: lo strumento arriva al 22. `attacco_post` inventato.
- Mozzo dietro: flangia, 64,5 dal disco all'asse, filetto delle viti e peso da catalogo; forma da foto. **Da confermare**: stella E14, altezza col coperchio. Stimati: da che parte guarda il sensore, lunghezza delle viti, sfere. **Coppie di viti del mozzo e del sensore non trovate.** Che alle viti si arrivi con bussola e cricchetto dipende dal segnaposto.
- Freno di stazionamento: codici del motorino (A 247 423 02 98 sinistro, 04 98 destro), impronta delle due viti, codolo e verso dell'alberino **da confermare**. Dentro la pinza: disegno nostro. Coppia delle viti del motorino non trovata. Taratura e modo officina arrivano al 22, spurgo al 6. Dell'edizione 2025 del manuale d'uso non si sa.
- Tubo: 575 mm da catalogo (altri 595-615); strada e attacchi stimati, provato con sterzo e molleggio. Sensore: ingombro da catalogo, posto stimato. Parapolvere: forma da foto, misure stimate. Spia: che ci sia e' da catalogo, **ruota e pastiglia da confermare**. Sfere del cuscinetto stimate.
- **Coppie non trovate** per vite forata, raccordo del tubo, viti di sensore e parapolvere: il gioco usa un ordine di grandezza e lo dice.
- Mancano i cavi di sensore e spia (18) e lo spurgo fatto con gli attrezzi (6).
- Ruota: razze disegnate da noi, forme del canale, valvola e battistrada stimate. Pressione delle gomme: non raccolta. Mancano contrappesi, antifurto, smontagomme ed equilibratrice.
- Coppia dei bulloni ruota: 130 Nm da manuale d'uso ufficiale, edizione aprile 2024. L'edizione 2025 non e' stata controllata.
- Sospensione dietro: quasi di sicuro ponte torcente, da confermare (`AUTO.md`).
- Carreggiate, olio, gas del clima: da confermare.
- Tempi, prezzi stimati e reputazione: numeri di gioco. Anni e chilometri dei clienti pure.
- Versioni Android e Windows: script copiati, **mai lanciati**. Fluidita' su un dispositivo vero: mai misurata.

## Da misurare sull'auto

| Che cosa | Con che cosa |
|---|---|
| Vite al centro del mozzo: e' una vite? che testa ha (esagono da 21? Torx?) | occhi, pila, bussola in prova, dal foro del cerchio |
| Semiassi: lunghezza dell'albero nudo tra le due cuffie, a destra e a sinistra | metro, da sotto, auto sui cavalletti |
| Semiassi: diametro dell'albero nudo e del giunto verso la ruota | calibro |
| A destra: c'e' un albero intermedio col suo supporto? | telefono, foto da sotto |
| Giunto interno: piu' alto o piu' basso del centro ruota, auto a terra, e di quanto | metro, da terra |
| Codice sull'etichetta della semiasse, se c'e' (A 177 330 25 00 a destra?) | pila, telefono |
| Viti del mozzo: quante, che testa | specchietto, pila, da dietro la ruota |
| Dado della sfera: quanto spazio c'e' sotto il giunto della semiasse | spessimetro o dita, telefono |
| Braccio: distanza tra il centro della sfera e il silent block davanti (386?) | metro, auto sui cavalletti |
| Braccio davanti: quante viti ha la staffa dietro, che teste | occhi, telefono, da sotto |
| Barra: diametro del tubo (22?), davanti o dietro la scatola dello sterzo | calibro, telefono da sotto |
| Bielletta: da che parte guardano i due dadi, misura della chiave | telefono, chiave da 18 |
| Telaietto: codice stampato (A 177 620 44 00?) | pila, telefono da sotto |
| Altezza da terra del silent block davanti e della sfera, auto a terra | metro |
| Molla davanti: colori e codice sull'etichetta | pila, telefono |
| Altezza dal centro della ruota al parafango, davanti | metro |
| Morsetto del montante: quante viti, che testa, da che lato | occhi, telefono, a ruota smontata |
| Ammortizzatore: diametro del corpo e codice stampato | calibro, telefono |
| Dove e' agganciato il tubo del freno: montante o ammortizzatore | telefono |
| Inclinazione della gamba | livella del telefono sull'ammortizzatore, ruota smontata |
| Misura scritta sulla gomma e sul cerchio (dietro una razza): 205/60 R16, 6,5J x 16 ET 44? | occhi, pila |
| Bullone ruota: lunghezza del gambo (26, 27 o 28 mm), sfera o cono | calibro, a bullone tolto |
| Aria tra pinza e cerchio | spessimetro o filo di stagno, a ruota montata |
| Valvola: di metallo col dado (sensore) o di gomma | occhi |
| Peso della ruota completa | bilancia pesapersone |
| Pressione scritta sull'etichetta dell'auto | occhi, telefono |
| Codice U54 o U55, o una foto da sotto dietro | occhi, telefono |
| Diametro del disco davanti e dietro | metro |
| Pinza dietro: dietro l'asse? orizzontale o inclinata, e di quanto | telefono, livella del telefono, a ruota smontata |
| Motorino: da che parte sta la spina, e codice sull'etichetta (02 98 a sinistra, 04 98 a destra?) | pila, specchietto, telefono |
| Viti del motorino: quante, esagono incassato da 5 o Torx | inserti da 5, T25, T30 in prova, senza forzare |
| Tirando e aprendo il freno: ronzano tutti e due i lati, e per quanti secondi | orecchie, orologio, un aiutante |
| Viti di pinza e supporto dietro: testa, filetto (M8? M12?), interasse delle due del supporto (110?) | calibro, metro |
| Numero fuso sulla pinza dietro (38?) e codice | pila, telefono |
| Parapolvere dietro: codice, e quattro fori chiusi o aperti | pila, telefono |
| Mozzo dietro: testa delle quattro viti (stella esterna E14?) e lunghezza | bussola a stella in prova, pila, da dietro la ruota |
| Sensore giri dietro: da che parte sta (in alto, avanti, dietro?), testa della sua vite (10 o E10?) | pila, telefono, da sotto; bussole in prova |
| Mozzo dietro: dalla faccia del disco alla faccia dell'asse (64,5?) e al fondo del coperchio (81,6?) | calibro di profondita', a mozzo tolto |
| Spazio dietro alle viti del mozzo: ci passano bussola e cricchetto? | mano, metro, telefono |
| Tubo dietro: lunghezza, dove si attacca all'asse | metro da sarta, telefono |
| Spessore dei dischi, e MIN TH stampato | calibro o micrometro, pila |
| Pinza: quante viti, che testa (esagono o Torx), davanti o dietro l'asse | occhi, telefono, a ruota smontata |
| Viti della pinza e del supporto: diametro del filetto (M8 o M10, M12 o M14) | calibro, a vite tolta |
| Vite del disco: dove sta, che impronta | occhi, inserto Torx |
| Quale pastiglia e' la piu' alta: interna o esterna | occhi |
| Alette del disco: quante | conta |
| Spia pastiglie: su quale ruota, e in quale pastiglia | occhi e pila, dalle razze: due fili sopra la pinza |
| Tubo freno: dove si attacca alla pinza, dove passa, quante staffe | telefono, foto da dietro a ruota smontata |
| Vite forata del tubo: esagono della testa | calibro, senza svitarla |
| Tubo freno: lunghezza | metro da sarta, seguendo la curva |
| Sensore giri: dove entra nel montante (dietro in alto, o nella finestra in basso), che testa ha la vite | occhi, pila |
| Parapolvere: diametro esterno, quante viti e che testa | metro, occhi |

A ruota smontata: cavalletti, mai solo il cric.

## Prove

299 in `tests/` (solidi chiusi, misure, pesi, contatti da nuovo e da usato, a ruota alzata e a terra, spinta della molla, banco, strade di uscita, tubo e ruota con sterzo e molleggio, freno dietro col motorino e il tubo che escono, mozzo, sensore giri e parapolvere dietro, braccio, barra e semiasse che seguono l'auto), 273 in `esegui_test`, 48 in `prova_lavoro`, 191 in `prova_gioco`, 8 in `prova_tocco`: tutte passate il 29 dicembre.
