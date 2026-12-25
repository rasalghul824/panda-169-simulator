# Plancia: rivestimento, bocchette, condotti e traversa

Gruppo **Plancia**; vista **Insieme > Plancia**: 14 schede, 32 pezzi montati, 33 passi. Il circuito della ventola e' nella vista **Schema**, tavola "Ventola int.".

![Chiusa](../img/plancia_chiusa.png)
![In trasparenza, ventola accesa](../img/plancia_dentro.png)
![Aria al parabrezza](../img/plancia_parabrezza.png)
![Rivestimento tolto: i condotti](../img/plancia_smontata.png)
![La traversa e cio' che regge](../img/plancia_traversa.png)
![Circuito della ventola](../img/schema_ventola.png)

| Pezzo | Quantita' | Quote da catalogo | Da verificare |
|---|---|---|---|
| Plancia (rivestimento) | 1 | nessuna (OE 46834396, 735320567) | 3 su 3 |
| Cornice del quadro | 1 | nessuna | 2 su 2 |
| Cassetto | 1 | nessuna | 2 su 2 |
| Vano centrale superiore | 1 | nessuna | 2 su 2 |
| Bocchetta dell'aria | 4 | nessuna | 2 su 2 |
| Condotto centrale | 1 | nessuna | 2 su 2 |
| Condotto laterale | 2 | nessuna | 2 su 2 |
| Condotto del parabrezza | 1 | nessuna | 2 su 2 |
| Condotto dei piedi | 1 | nessuna | 2 su 2 |
| Traversa | 1 | nessuna | 5 su 5 |
| Montante, attacco della traversa | 2 | nessuna | 2 su 2 |
| Vite M8 della traversa | 6 | nessuna | 6 su 6 |
| Dado del piantone | 2 | nessuna | 4 su 4 |
| Vite della plancia | 8 | nessuna | 6 su 6 |

In tutto 42 quote, **tutte da verificare**: online non c'e' nessuna misura di questi pezzi. Le forme sono quelle che stanno nello spazio lasciato da riscaldatore, piantone, quadro e volante.

## Dalle fonti

- **Uscite dell'aria** (libretto 603.81.058): parabrezza, due bocchette centrali e due laterali orientabili, due diffusori fissi per i vetri delle porte, uscite basse per i piedi davanti e dietro.
- **Bocchette**: un ricambista vende lo stesso pezzo come "centrale o laterale"; un ricambio stampato in 3D per la 169 e' tondo e gira. Da qui le quattro bocchette tonde e uguali.
- **Smontaggio** (manuale 7040A10): airbag, volante, rivestimento e leve, cornice e quadro, mostrina del cambio, coperchio fusibili, cassetto, bocchette alte, airbag passeggero, vano radio, vano centrale superiore, pulsanti, comandi del riscaldamento; poi viti e plancia. Batteria staccata e **almeno 10 minuti** di attesa; alla fine controllo dell'airbag con lo strumento.
- **Traversa** (7040A97 e 7040A98): via anche battitacchi e porte davanti. Piantone fissato con **dadi davanti e viti dietro**; body computer, presa diagnosi e portafusibili avvitati; il riscaldatore si appende alla traversa con dadi e vite. Il manuale non da' numeri ne' coppie.
- **Ventola** (schema del riscaldatore 1.2 8v): il body computer (M1) comanda il rele' T08, chiuso sotto chiave e aperto in avviamento; T08 da' il positivo alla ventola N85; il selettore H80 porta la massa C16, alla 4 diretta, alle altre attraverso la resistenza O30. Il termofusibile dentro O30 viene da un forum, sulla Punto 199: tecnica uguale, da confermare. F08 da 30 A era gia' nella centralina.

## Ipotesi

- **Numero e posto di tutte le viti**: quattro per la plancia (due sotto il vano, due nei fianchi), due per montante, due per il riscaldatore, due e due per il piantone.
- Ohm della resistenza (0,45 + 0,75 + 1,5) e della ventola (0,8, dai 180 W di un ricambio); come sulla Doblo. F08 sta DOPO T08 (disegno Fiat E6010): vedi `accendisigari.md`.
- Il selettore H80 sta dietro i comandi; la massa C16 vicino alla paratia, a destra.
- **La radio non ci sta**: dietro i comandi il riscaldatore lascia 5 cm, una radio ne chiede 16. Scatola del riscaldatore, posizione in avanti o profondita' della plancia sono quindi sbagliate di parecchio: misurare la distanza tra paratia e faccia della plancia.
- Il condotto dei piedi e' schiacciato per passare tra scatola e pomello in terza: stessa causa.

## Pezzi di altri gruppi cambiati

| Pezzo | Ora | Perche' |
|---|---|---|
| Mezza scatola sinistra | Due borchie in alto | Ci si avvita la traversa |
| Comandi del riscaldamento | Selettore con la spina H80 | Circuito della ventola |
| Cavo del ricircolo | Passa a destra | Attraversava il condotto del parabrezza |
| Ventola dell'abitacolo | Presa piu' in fuori | La spina toccava il motore |
| Schema: lunotto termico | Si chiama LUN | O30 e' il codice della resistenza |

Cavi elettrici ristesi tutti, con le spine N85, O30, H80 e la massa C16.

## Scelte di modellazione

- `blender/plancia.py`: posizioni, sagome, strade dell'aria. Scrive `game/dati/plancia.json`: **non modificarlo a mano**.
- Il pezzo si chiama `rivestimento_plancia` perche' `plancia` e' gia' il modulo delle posizioni.
- `canale` fa un condotto da una fila di sezioni; `profilo` estrude una sagoma (z, su) da un lato all'altro.
- Le borchie sulla scatola stanno in `aria.py` (`ATTACCHI`).

## Cosa provano i test

Solidi chiusi, viti in presa e che stringono davvero, **nessun contatto con tutta l'auto** ferma, coi pedali, in ogni marcia e col volante girato. Una pallina arriva dalla scatola a ogni uscita senza toccare le pareti. Condotti infilati uno nell'altro. Quadro visibile. Cassetto e bocchette che si muovono. Smontaggio nell'ordine del manuale.

## Da verificare sull'auto

- Distanza tra paratia e faccia della plancia; larghezza tra i montanti.
- Bocchette: tonde? diametro?
- Quante viti e dove, e che chiave.
- Piantone: quanti dadi davanti, quante viti dietro.

## Non modellati

Airbag, radio, pulsanti, mostrina del cambio, rivestimento del piantone, gambe della traversa verso il tunnel, condotti per i piedi di dietro, luce dei comandi, bretella D8, presa diagnosi.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753179 (plancia), 2753192 e 2753193 (traversa)
- https://aftersales.fiat.com/eLumData/IT/00/169_PANDA/00_169_PANDA_603.81.058_IT_01_03.06_L_LG/00_169_PANDA_603.81.058_IT_01_03.06_L_LG.pdf
- https://portal-diagnostov.com/7475363-fiat-panda-1-2-8v-heater-wiring-diagram-location-components-operationa
- https://www.fiatforum.com/threads/how-to-change-heater-control-resistor.504216
- https://portal-diagnostov.com/7446015-fiat-doblo-1-6-16v-da-12-03-heater-my-2005-wiring-diagram-location-com
- https://www.thingiverse.com/thing:5674115
- https://picclick.it/Bocchette-bocchetta-aria-centrale-laterale-FIAT-Panda-169-395838302981.html
- https://www.romanarentalcar.it/cruscotti-e-con-kit-airbag/6066-cruscotto-plancia-fiat-panda-169-del-2008-cod-46834396-2400000091110.html
- https://www.ebay.it/itm/387430099188
