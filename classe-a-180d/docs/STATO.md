# Stato

Aggiornato: 27 dicembre 2026. **Fatti i passi 0, 1a e 1b. Prossimo: passo 1c, tubo del freno, sensore giri, parapolvere, spia pastiglie, spaccato del cuscinetto** (`PIANO.md`).

## Che cosa c'e'

- Il gioco parte da solo da questa cartella: menu, officina coi clienti, officina libera, Impara, diagnosi, cassetta degli attrezzi.
- **Ruota anteriore**: cerchio in lega da 16, gomma 205/60 R16, cinque bulloni, valvola col sensore (`parti/ruota_ant.md`). Si allenta a terra, si alza, si toglie; al ritorno 80 e poi 130 Nm, in diagonale.
- **Freno anteriore completo**, 14 pezzi, da nuovo e da usato: con la ruota si smonta e si rimonta in 24 passi, a destra e a sinistra (`parti/freno_ant.md`). Sta su un cavalletto da officina, con un montante provvisorio.
- Sei guasti: disco, pastiglie, perno della pinza, gomma consumata ai bordi, cerchio piegato, valvola che perde. Nove prove per trovarli.
- Quattro lezioni pratiche (ruota, pastiglie, dischi, perni) e una di teoria (il fusibile).
- Attrezzo nuovo: l'arretratore per pistoncini.
- Un banco elettrico da esercizio. **Non e' lo schema dell'auto.**
- Identita' dell'auto e fonti: `AUTO.md`, `FONTI.md`.

![Ruota nuova](img/ruota_nuova.jpg)
![Ruota usata](img/ruota_usata.jpg)
![Freno nuovo](img/freno_nuovo.jpg)
![Freno usato](img/freno_usato.jpg)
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

- Freno: forme di pinza, supporto, perni e pastiglie stimate; misure delle viti e **tutte le coppie da confermare** (forum). Del disco il minimo non concorda: 25,4 o 25 mm.
- Freno, mancano: tubo, sensore giri, parapolvere, spia delle pastiglie (1c).
- Ruota: razze disegnate da noi, forme del canale, valvola e battistrada stimate. Pressione delle gomme: non raccolta. Mancano contrappesi, antifurto, smontagomme ed equilibratrice.
- Coppia dei bulloni ruota: 130 Nm da manuale d'uso ufficiale, edizione aprile 2024. L'edizione 2025 non e' stata controllata.
- Sospensione dietro: quasi di sicuro ponte torcente, da confermare (`AUTO.md`).
- Carreggiate, olio, gas del clima: da confermare.
- Tempi, prezzi stimati e reputazione: numeri di gioco. Anni e chilometri dei clienti pure.
- Versioni Android e Windows: script copiati, **mai lanciati**. Fluidita' su un dispositivo vero: mai misurata.

## Da misurare sull'auto

| Che cosa | Con che cosa |
|---|---|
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

A ruota smontata: cavalletti, mai solo il cric.

## Prove

83 in `tests/` (solidi chiusi, misure, pesi, contatti da nuovo e da consumato, ruota che gira, strade di uscita), 70 in `esegui_test`, 30 in `prova_lavoro`, 59 in `prova_gioco`, 8 in `prova_tocco`: tutte passate il 27 dicembre, in una copia della sola cartella.
