# Portellone: serratura, molle a gas, tergilunotto. Frecce

Gruppo **Porte** (portellone) e **Elettrico** (frecce); viste **Insieme > Porte**, **Elettrico**, **Schema**, **Diagnosi**. 14 schede nuove.

![Portellone aperto](../img/portellone_aperto.png)
![Dentro il portellone](../img/portellone_dentro.png)
![Serratura e motorino](../img/portellone_serratura.png)
![Molla a gas](../img/portellone_molla.png)
![Spazzola in alto](../img/portellone_tergilunotto.png)
![Freccia laterale](../img/freccia_laterale.png)
![Cavi delle frecce](../img/elettrico_frecce.png)
![Cavi del portellone](../img/elettrico_portellone.png)
![Schema: frecce](../img/schema_frecce.png)
![Schema: portellone](../img/schema_portellone.png)
![Schema: tergilunotto](../img/schema_tergilunotto.png)
![Diagnosi: la massa del portellone](../img/diagnosi_portellone.png)

## Dalle fonti

- **Scontrino** (manuale Fiat 7015A10): viti **M6** a **8 Nm** (0,8 daNm), in asole, spessori se serve; prima si controlla la guarnizione. Quante viti: non scritto, qui due.
- **Molla a gas** (7015A28): si allargano i fermagli col cacciavite senza toglierli, si sfila dalle sfere; portellone ben sorretto. Cataloghi: **502 mm** estesa (altri 503, 504), corsa 199 (192,5 - 200), cilindro 18, stelo 8, corpo 280, **280 N**, OEM 46827091. Uno dà anche 445 mm e 90 N: non è questa.
- **Serratura** (E3040): N57 dal piedino E2 del body computer, fusibile F38. Il comando arriva da **I33** al piedino G5, il contatto "portellone aperto" dallo stesso I33 al G13, massa **C30**. Un annuncio di ricambio usato mostra due spine, 3 e 2 piedini: per questo qui I33 sta DENTRO la serratura.
- **Tergilunotto** (E3021): motorino N16, fusibile **F52**, piedino E3; fine corsa al F6; comando da H5 (piedino B2) con massa C20. Parte anche in retromarcia, se i tergi davanti lavorano. Spazzola **330 mm** (tutti i cataloghi), OEM 46835901; motorino 51864399 a 3 piedini.
- **Lavavetri**: N22 è una pompa sola, alimentata da due piedini (B3 e B4).
- **Frecce** (E2020): H5 manda una massa ai piedini P8 (sinistra) e P9 (destra); il body computer alimenta davanti C10 e C11, dietro F15 e F18, di lato F16 e F17, e controlla da solo le lampade. Massa C20 per i comandi, C30 per F20. Emergenza sulla mostrina H90, spia al P3.
- **Freccia laterale**: 65 x 28 x 18 mm (catalogo), lampada WY5W 10,3 x 26,8 mm.

## Come si muove

| Pezzo | Moto |
|---|---|
| Molle a gas | Da 313 mm (chiuso) a 501,7 (aperto a 78 gradi): ferma il portellone la molla estesa. Il cilindro segue la sfera sul portellone, lo stelo quella sulla fiancata |
| Forchetta | Asse verticale: segue la barra e si gira di 45 gradi nei primi 10 mm |
| Spazzola | 75 gradi attorno a un albero perpendicolare al vetro; il braccio si alza sulla cerniera fino a 11 gradi per seguire la curva (`alzate` in `porte.json`) |
| Soffietto dei fili | Da 35 a 135 mm: lo disegna il gioco |

I test provano che le due molle reggono davvero il peso: la loro coppia attorno alle cerniere supera quella di portellone, vetro e meccanismi.

## Pezzi di altri gruppi cambiati

| Pezzo | Ora | Perche' |
|---|---|---|
| `portellone` | Due fori di lavoro invece di uno, borchie coi dadi, mensoline, passaggi | Ci si avvitano serratura, motorino e molle |
| `fiancata` | Mensolina col dado per il perno della molla | Prima non c'era dove agganciarla |
| `pannello_coda` | Mensolina dello scontrino, davanti alla parete | Il labbro del paraurti copre la mensola alta |
| `parafango_ant` | Finestra 55 x 23 | Freccia laterale |
| `faro_ant` | Foro dietro lo schermo arancione | Lampada PY21W sfilabile da dietro |
| `body_computer`, `paratia` | Un connettore e un foro in piu' | Cablaggio nuovo |

## Circuiti e guasti

Tre tavole nuove nello schema (ora 14): **Frecce**, **Portellone**, **Tergilunotto**. Undici guasti elettrici, tutti anche in Diagnosi, piu' due meccanici (molle scariche, braccio spanato).

| Guasto | Come si riconosce |
|---|---|
| Lampada dietro, lampada laterale | Avaria luci; una su tre |
| Leva delle frecce | Un lato morto, con l'emergenza va |
| Pulsante di emergenza | Il contrario |
| N57 interrotto | 12 volt alla spina e nessun clic |
| Contatto I33 | 0 volt alla spina: il comando non parte |
| Contatto "aperto" incollato | La luce del bagagliaio resta accesa |
| Massa nel soffietto | Serratura e tergi morti insieme, 31T a 12 volt |
| Motorino bloccato | F52 salta |
| Fine corsa | Si ferma dove capita |
| Leva del tergilunotto | In retromarcia parte lo stesso |

La massa del fanale destro ora fa accendere fioca anche la freccia: la corrente torna anche da li', come succede sulle auto vere.

## Ipotesi, da verificare sull'auto

- **Fusibile delle frecce**: la pagina Fiat non lo nomina. Qui il body computer le alimenta e le protegge da solo.
- Massa di F21 (qui C11), verso della pompa lavavetri, luce del bagagliaio semplificata, condizioni per aprire (velocita', chiave).
- Lampada davanti da 21 W.
- Posizione di serratura, molle, motorino, soffietto (qui a sinistra) e freccia laterale; misure di serratura e motorino.
- **Spazzolata**: 75 gradi e' quanto permette il vetro del modello, che e' probabilmente piu' basso di quello vero.
- Nel gioco la gomma e' rigida: a braccio alzato resta staccata di qualche millimetro alle estremita'.
- `PTL` e' una sigla nostra per l'innesto sotto il tetto, `D40` e `D40m` per i fili nel soffietto: i codici Fiat non sono stati trovati.
- Un solo connettore sul body computer per tutto il cablaggio nuovo: i veri sono C, E, F, G e B.

## Non modellati

Pannello interno, cerniere e guarnizione del portellone, maniglia esterna, cilindretto, fermagli delle molle, ugello e tubo del lavalunotto, luci targa, terzo stop, retronebbia.

## Come e' fatto

- `blender/portellone_comune.py`: posizioni e conti di serratura, tergilunotto, molle e fili. `porte.py` li monta e scrive i moti in `porte.json`.
- `moto_molla`, `giro_forchetta_portellone`, `spazzolata`: stessi conti in `tests/abitacolo.py` e `game/script/porte.gd`, cambiarli insieme.
- Attenzione ai nomi: `vite_scontrino` e' l'inizio anche di `vite_scontrino_portellone`. In `MOSSE` si mette lo spazio finale.
- Cablaggio `cablaggio_frecce`: percorso da `strumenti/percorsi_elettrici.py cablaggio_frecce`; il foro nella paratia e' l'ultimo di `FORI_PARATIA`.
- Prove veloci: `pytest tests/test_abitacolo.py` (due minuti), `pytest tests/test_circuito.py` (due secondi), `solo_abitacolo.gd`, `solo_elettrico.gd`.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753119 (scontrino), 2753122 (molla a gas), 2753118 (pannello)
- http://4cardata.info/elearn/169/2/2009000/2000901/2001393/2753508 (frecce), 2753518 (tergilunotto), 2753522 (serratura)
- Non lette, stesso indirizzo: 2751429 e 2751471 (disegni di frecce e tergilunotto), 2751430 e 2751472 (posizioni), 2753121 (cerniere del portellone), 2753123 (guarnizione)
- https://www.autoparti.it/molle-a-gas/fiat/panda-169 e https://www.auto-doc.it/pezzi-di-ricambio/pistoncini-portellone-10926/fiat/panda/panda-169 (molle a gas)
- https://www.btricambi.it/spazzola-tergi-lunotto-posteriore-per-fiat-panda-169-dal-2003-con-braccio/ (spazzola), https://www.casoriacar.it/product/motorino-tergilunotto-per-fiat-panda-229492 (motorino)
- https://zizaricambi.it/products/serratura-elettrica-portellone-posteriore-fiat-panda-169-2004-650061-00-3-2-pin (serratura)
- https://www.tuttoautoricambi.it/marca-automobilistica/pezzi-di-ricambio-fiat/panda-169/17628/10563/indicatore-direzione.html (freccia laterale)
