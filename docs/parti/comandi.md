# Comandi di frizione e cambio

Gruppo **Comandi** (e tre pezzi nel gruppo **Cambio**); vista **Insieme > Comandi**: 10 schede, 29 passi tra prove, smontaggio e rimontaggio.

![Tutto insieme](../img/comandi_insieme.png)
![Frizione premuta](../img/comandi_frizione.png)
![In prima](../img/comandi_prima.png)
![Cavi staccati dal cambio](../img/comandi_cavi.png)
![Leva e squadretta](../img/comandi_leva.png)

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Pedale della frizione | nessuna | 5 su 5 |
| Cavo della frizione | lunghezza 995, lunghezza guaina 625 | 5 su 7 |
| Dado di registro con bussola | nessuna | 5 su 5 |
| Leva del cambio | nessuna | 8 su 8 |
| Cavo d'innesto delle marce | lunghezza 1250, lunghezza guaina 940 | 3 su 5 |
| Cavo di selezione delle marce | lunghezza 1140, lunghezza guaina 853 | 3 su 5 |
| Molletta del cavo marce | nessuna | 3 su 3 |
| Staffa dei cavi sul cambio | nessuna | 2 su 2 |
| Rinvio della selezione | nessuna | 4 su 4 |
| Vite della staffa dei cavi | nessuna | 6 su 6 |

## Come funziona nel modello

- **Ogni cavo ha lunghezza fissa.** Quanto entra da un lato esce dall'altro: gli angoli di pedale e leva escono da questo conto, non sono disegnati a mano.
- Frizione: 140 mm al piede, 14 al cavo, 8,1 al reggispinta. Il pedale tira perche' il gancio sta sopra il perno.
- Innesto: il cavo spinge e tira la leva in cima all'albero di comando, che gira di 26 gradi.
- Selezione: il cavo muove il rinvio, che alza e abbassa l'albero di 16 mm. Sotto la leva una squadretta trasforma destra-sinistra in avanti-indietro.
- Pomello: circa 60 mm avanti e indietro, 37 di lato. 1a avanti a sinistra, retro indietro a destra.
- `cavo_lento`: 2 mm persi al dado abbassano il pedale di 20 mm e il reggispinta fa 6,9 mm invece di 8,1.

## Dalle fonti

- Cavo frizione 995 / 625 mm in piu' cataloghi (Triscan, Ridex, Cofle, Metzger); altri danno 995 / 650 o 1000 / 625. Uno spiega che il secondo numero e' la guaina.
- Cavi marce 1250 / 1140 e 940 / 853 mm, OE 55210266. **Che 1250 vada con 940 e sia il cavo d'innesto e' una nostra lettura**: i cataloghi non lo dicono.
- Corsa del pedale 140 mm: un utente di forum riporta la scheda Fiat della Panda; il testo della stessa procedura dice 115.
- La guaina della frizione non ha registro e si infila in una staffa; il tirante filettato attraversa la leva, con una bussola di plastica e il dado (forum).
- I terminali delle marce scattano su due sfere di misura diversa, senza grasso (forum).
- Bollettino Fiat 21.03.06, "all versions": cavo d'innesto che si grippa per il tubetto interno in PTFE.

## Scelte di modellazione

- `blender/comandi.py`: attacchi, percorsi delle guaine, moti. Scrive `game/dati/comandi.json`: **non modificarlo a mano**. Coordinate dell'auto.
- `blender/comandi_sfere.py`: sfere e terminali. Staffa, rinvio e viti stanno con il cambio (`blender/cambio.py`), perche' scendono con lui.
- `tests/comandi.py` e `game/script/comandi.gd` fanno gli stessi conti: cambiarli insieme.
- I percorsi delle guaine sono stati cercati al calcolatore: lunghezza di catalogo, curve da 75 mm, almeno 3 mm d'aria dai pezzi vicini. Se si sposta un vicino vanno rifatti.
- I colori dei cavi nel gioco servono a seguirli: sull'auto sono neri.

## Quote corrette provando i cavi

| Quota | Prima | Ora | Perche' |
|---|---|---|---|
| Leva della frizione | 85 mm, in avanti | 66 mm, a sinistra | Con 625 mm di guaina il cavo non ci arrivava |
| Albero di comando | due leve | leva d'innesto con contrappeso e collare | Serviva un moto separato per scegliere |
| Scatola del cambio | senza attacchi | tre borchie M8 | Per la staffa dei cavi |

## Cosa provano i test

Solidi chiusi, lunghezze di catalogo, cavi che non si allungano in nessuna marcia, griglia al pomello, **nessun contatto in 21 posizioni e con tutta l'auto attorno**, terminali e mollette che tengono nei due versi, raggio minimo delle guaine.

## Da verificare sull'auto

- **Da che parte guarda la leva della frizione** sul cambio, e quanto e' lunga.
- **Posizione della leva**: spostata 194 mm piu' indietro insieme alla consolle della plancia. Le lunghezze di catalogo dei cavi marce tornano meglio di prima: percorsi piu' dritti e 18-22 mm d'aria invece di 3. Misurare la distanza tra pomello e manopole.
- Percorso delle guaine e punto dove passano la paratia.
- Posizione di leva e pedale, forma di telaio, staffa, rinvio e squadretta: tutte ipotesi.
- Quale cavo marce e' il lungo: misurarli.
- Corsa del pedale: 140 o 115 mm.
- Tirante della frizione (M6) e chiave del dado (10).
- Se la pedaliera e' unica per freno e frizione.

## Non modellati

Cuffia e mobiletto della leva, soffietti dei terminali, molla di richiamo e boccole del pedale, viti di pedaliera e telaio (manca la scocca), interruttore della frizione. Il blocco della retro, se c'e', non e' stato trovato nelle fonti. La fune e' dritta anche dentro i capi della guaina.

## Fonti

- https://www.autoparti.it/triscan/7219634
- https://www.autoparti.it/valeo/15240752
- https://www.auto-doc.it/metzger/9538434
- https://www.auto-doc.it/ridex/15230821
- https://www.fiatforum.com/threads/clutch-cable-adjustment.494531
- https://www.fiatforum.com/threads/clutch-cable-adjustment.515355
- https://www.fiatforum.com/threads/shifter-cables.493053/
- https://www.fiatforum.com/threads/gear-change-cables.489785
- https://www.fiatforum.com/attachments/gear-pdf.474857/
