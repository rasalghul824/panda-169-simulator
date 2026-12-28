# Stato

Aggiornato: 28 dicembre 2026. **Fatti i passi 0, 1a, 1b, 1c e 2a. Prossimo: passo 2b, braccio, sfera, barra e biellette** (`PIANO.md`).

## Che cosa c'e'

- Il gioco parte da solo da questa cartella: menu, officina coi clienti, officina libera, Impara, diagnosi, cassetta degli attrezzi.
- **Ruota anteriore**: cerchio in lega da 16, gomma 205/60 R16, cinque bulloni, valvola col sensore (`parti/ruota_ant.md`). Si allenta a terra, si alza, si toglie; al ritorno 80 e poi 130 Nm, in diagonale.
- **Freno anteriore completo**, 23 pezzi, da nuovo e da usato: con la ruota si smonta e si rimonta in 40 passi, a destra e a sinistra (`parti/freno_ant.md`). Il montante e' rifatto dalla foto di quello vero; sotto lo regge ancora una colonnina finta.
- **Gamba molleggiata**: ammortizzatore, molla, supporto, cuscinetto, tampone, cuffia (`parti/sospensione_ant.md`). Si toglie dall'auto in 16 passi e si apre al banco in 14. Abbassando l'auto la molla si carica davvero.
- **Tubo del freno** che si piega e segue la pinza fino al gancio, **sensore giri**, **parapolvere**, **spia delle pastiglie** (solo a destra), **cuscinetto spaccato** con le sfere (pezzo Mozzo, variante Spaccato).
- Quattordici guasti: ammortizzatore che perde, molla spezzata, cuscinetto del duomo, supporto ceduto, disco, pastiglie, perno della pinza, tubo gonfio, sensore giri, filo della spia, parapolvere piegato, gomma consumata ai bordi, cerchio piegato, valvola che perde. Ventuno prove per trovarli.
- Nove lezioni pratiche (togliere la gamba, aprirla al banco, ruota, pastiglie, dischi, perni, tubo, sensore giri, parapolvere) e una di teoria (il fusibile).
- Attrezzo nuovo: l'arretratore per pistoncini.
- Un banco elettrico da esercizio. **Non e' lo schema dell'auto.**
- Identita' dell'auto e fonti: `AUTO.md`, `FONTI.md`.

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

Visore, officina, banco, materiali e shader, cassetta con 145 attrezzi, viti e coppie, calcolo del circuito, multimetro, oscilloscopio, scuola pratica e teoria, carriera, salvataggi, script di prova e foto.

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

- Gamba: inclinazione, lunghezza dell'ammortizzatore, molla (cambia con l'assetto) e posto della staffa del tubo stimati o da confermare. **Coppie di dado dello stelo, duomo e morsetto non trovate**: il gioco usa un ordine di grandezza da altre Mercedes e lo dice. Compressore non disegnato, duomo inventato. Mancano bielletta, braccio, sfera (2b), semiasse (2c).
- Freno: forme di pinza, supporto, perni e pastiglie stimate; misure delle viti e **tutte le coppie da confermare** (forum). Del disco il minimo non concorda: 25,4 o 25 mm.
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

162 in `tests/` (solidi chiusi, misure, pesi, contatti da nuovo e da usato, a ruota alzata e a terra, spinta della molla, banco, strade di uscita, tubo con sterzo e molleggio), 128 in `esegui_test`, 34 in `prova_lavoro`, 103 in `prova_gioco`, 8 in `prova_tocco`: tutte passate il 28 dicembre.
