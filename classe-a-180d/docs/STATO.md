# Stato

Aggiornato: 27 dicembre 2026. **Fatto il passo 0. Prossimo: passo 1, ruota e freno anteriore** (`PIANO.md`).

## Che cosa c'e'

- Il gioco parte da solo da questa cartella: menu, officina coi clienti, officina libera, Impara, diagnosi, cassetta degli attrezzi.
- **Un pezzo solo dell'auto: il disco freno anteriore**, provvisorio (`parti/disco_freno_ant.md`). Sta su un supporto inventato, con cinque viti commerciali.
- Un guasto solo (disco consumato): basta per fare un lavoro intero, dal cliente al conto.
- Una lezione pratica e una di teoria, scritte da capo, per provare le pagine.
- Un banco elettrico da esercizio (batteria, rele', lampada, motorino, tre guasti). **Non e' lo schema dell'auto.**
- Identita' dell'auto e fonti: `AUTO.md`, `FONTI.md`.

![Il disco usato](img/disco_usato.jpg)
![Il supporto di prova](img/prova_usata.jpg)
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

- Del disco, 13 quote su 20 non hanno fonte. Il minimo non concorda: 25,4 o 25 mm.
- Sospensione dietro: quasi di sicuro ponte torcente, da confermare (`AUTO.md`).
- Carreggiate, olio, gas del clima: da confermare.
- La coppia delle viti di prova (60 Nm) e' un numero inventato apposta, e il gioco lo dice.
- Tempi, prezzi stimati e reputazione: numeri di gioco. Anni e chilometri dei clienti pure.
- Versioni Android e Windows: script copiati, **mai lanciati**. Fluidita' su un dispositivo vero: mai misurata.

## Da misurare sull'auto

| Che cosa | Con che cosa |
|---|---|
| Codice U54 o U55, o una foto da sotto dietro | occhi, telefono |
| Diametro del disco davanti e dietro | metro |
| Spessore dei dischi, e MIN TH stampato | calibro o micrometro, pila |
| Viti che fissano il disco: quante, dove | occhi, a ruota smontata |
| Alette del disco: quante | conta |

A ruota smontata: cavalletti, mai solo il cric.

## Prove

12 in `tests/`, 38 in `esegui_test`, 19 in `prova_lavoro`, 32 in `prova_gioco`, 8 in `prova_tocco`: tutte passate il 27 dicembre.
