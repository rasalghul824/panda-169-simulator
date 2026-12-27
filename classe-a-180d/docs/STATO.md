# Stato

Aggiornato: 27 dicembre 2026. **Fatti i passi 0 e 1a. Prossimo: passo 1b, ruota anteriore** (`PIANO.md`).

## Che cosa c'e'

- Il gioco parte da solo da questa cartella: menu, officina coi clienti, officina libera, Impara, diagnosi, cassetta degli attrezzi.
- **Freno anteriore completo**, 14 pezzi, da nuovo e da usato: si smonta e si rimonta in 18 passi, a destra e a sinistra (`parti/freno_ant.md`). Sta su un cavalletto da officina, con un montante provvisorio.
- Tre guasti: disco consumato, pastiglie finite, perno della pinza piantato. Cinque prove per trovarli.
- Tre lezioni pratiche (pastiglie, dischi, perni) e una di teoria (il fusibile).
- Attrezzo nuovo: l'arretratore per pistoncini.
- Un banco elettrico da esercizio. **Non e' lo schema dell'auto.**
- Identita' dell'auto e fonti: `AUTO.md`, `FONTI.md`.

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
- Il multimetro contava male gli hertz lenti: corretto qui. Nell'altro gioco c'e' ancora.

## Non copiato, e quando arriva

Banco dei cavi (18), scanner vero (19 e 22), stazione del clima (21), suoni (22), lezioni di diagnosi (24), esame (25). Erano legati ai guasti dell'altra auto. Lo scanner si apre e dice che non ci sono ancora centraline.

## Stimato o mancante

- Freno: forme di pinza, supporto, perni e pastiglie stimate; misure delle viti e **tutte le coppie da confermare** (forum). Del disco il minimo non concorda: 25,4 o 25 mm.
- Freno, mancano: tubo, sensore giri, parapolvere, spia delle pastiglie (1c).
- L'ordine in croce c'e' nel codice ma nessuna vista lo usa finche' non arrivano i bulloni (1b).
- Sospensione dietro: quasi di sicuro ponte torcente, da confermare (`AUTO.md`).
- Carreggiate, olio, gas del clima: da confermare.
- Tempi, prezzi stimati e reputazione: numeri di gioco. Anni e chilometri dei clienti pure.
- Versioni Android e Windows: script copiati, **mai lanciati**. Fluidita' su un dispositivo vero: mai misurata.

## Da misurare sull'auto

| Che cosa | Con che cosa |
|---|---|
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

52 in `tests/` (solidi chiusi, misure, pesi, contatti da nuovo e da consumato, strade di uscita), 62 in `esegui_test`, 18 in `prova_lavoro`, 46 in `prova_gioco`, 8 in `prova_tocco`: tutte passate il 27 dicembre, anche in una copia della sola cartella.
