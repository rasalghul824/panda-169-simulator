# Carrozzeria anteriore

Gruppo **Carrozz.**; vista **Insieme > Carrozz.**: 15 schede, 64 pezzi montati, 18 passi.

![Chiusa](../img/carrozzeria_chiusa.png)
![Cofano aperto sull'asta](../img/carrozzeria_aperta.png)
![Serratura, tolta la griglia](../img/carrozzeria_serratura.png)
![Paraurti tolto](../img/carrozzeria_paraurti.png)
![Smontata: resta cio' che e' saldato](../img/carrozzeria_smontata.png)

| Pezzo | Quantita' | Quote da catalogo | Da verificare |
|---|---|---|---|
| Asta del cofano | 1 | nessuna | 2 su 2 |
| Cavo di apertura | 1 | nessuna | 2 su 2 |
| Cerniera del cofano | 2 | nessuna | 2 su 2 |
| Cofano | 1 | peso | 5 su 6 |
| Griglia | 1 | nessuna | 2 su 2 |
| Longherina e montante | 2 | nessuna | 1 su 1 |
| Parafango anteriore | 2 | lunghezza, peso, larghezza auto | 3 su 6 |
| Paraurti anteriore | 1 | peso | 2 su 3 |
| Passaruota | 2 | nessuna | 2 su 2 |
| Serratura del cofano | 1 | nessuna | 3 su 3 |
| Tampone del cofano | 2 | nessuna | 1 su 1 |
| Vite autofilettante | 14 | nessuna | 6 su 6 |
| Vite M6 della carrozzeria | 16 | diametro filetto | 5 su 6 |
| Vite M8 delle cerniere | 8 | diametro filetto | 5 su 6 |
| Vite del paraurti | 10 | nessuna | 7 su 7 |

In tutto 48 quote da verificare. **Le superfici non sono nelle quote: sono ipotesi**, tenute dentro larghezza e lunghezza vere dell'auto. Il muso non e' una copia di quello vero.

## Dalle fonti

- **Parafango** (manuale Fiat 7210E18): dal disegno, 7 fissaggi per lato: 3 in alto, 1 e 2 nel vano porta e in basso, 1 davanti in basso. M6, **8 Nm**. Sigillante in basso. Il testo dice "viti e dado": quale sia il dado non si capisce.
- **Paraurti** (7210E10, solo disegni): 6 viti sotto; sopra se ne vedono 3, e la loro posizione fa pensare a 4 (due per lato). Un forum conferma 4, ma parlando di modelli piu' nuovi. Impronta T30: guida Autodoc.
- **Griglia** (7055A42): 4 viti in alto. Confermato dal proprietario di una 2004.
- **Serratura** (7025A34): prima la griglia; 2 viti in asole, regolabile nei quattro versi; poi il cavo.
- **Cofano** (7210E20, 7025A10): si toglie in due, viti lato cofano. Regolazione: serratura, tamponi, cerniere. Cerniere sulla scocca: M8, **24 Nm**. Lato cofano: nessun valore.
- **Passaruota** (7055B91): prima la ruota. Il disegno indica 2 viti; un forum (2011) conta davanti 5 viti e 2 dadi. Qui 5 viti: ipotesi.
- **Pesi**: cofano 8,4 kg, parafango 3,6, paraurti 4,0 (altre schede 4,2 e 3,14). Nel modello 8,3, 3,7 e 3,1.
- **Cavo**: Cofle 1606.50, 1850/1675 mm. Con 1675 di guaina il percorso arriva sotto la plancia a sinistra: coerente.

## Come funziona

| Pezzo | Che cosa fa |
|---|---|
| Forchetta | Tiene la barra dello scontrino. La leva la libera e la barra, salendo, la gira |
| Sicura | Ferma il cofano dopo circa un dito: va spostata a mano |
| Asta | Incernierata davanti a destra, 576 mm, regge il cofano a 50 gradi. Per infilarla si alza un po' oltre |
| Tamponi | Toccano la traversa: se sono consumati il cofano balla |

## Pezzi di altri gruppi cambiati

| Pezzo | Ora | Perche' |
|---|---|---|
| Traversa superiore | Ha un telaio alto: tubo, due gambe, lamiera centrale | Nei disegni Fiat serratura e griglia sono avvitate li' |
| Traversa di rinforzo | Ha una barretta bassa | Ci si avvita da sotto il paraurti. Sull'auto potrebbe essere un riparo di plastica |

Cavi elettrici: nessun contatto, percorsi non ristesi.

## Scelte di modellazione

- `blender/carrozzeria.py`: linee dell'auto, superfici, viti, moti. Scrive `game/dati/carrozzeria.json`: **non modificarlo a mano**.
- `guscio(punti, spessore, verso)`: lamiera curva da una griglia di punti. Pelle, orli e ossatura sono gusci uniti.
- `linea(z)` e `fianco(z, su)` sono il profilo del cofano e della fiancata: cambiandoli si spostano insieme parafango, cofano, cerniere e viti.
- Lo spessore di cofano, parafango e paraurti e' scelto per tornare coi pesi.
- Le due traverse importano `carrozzeria.py` dentro `crea`: cosi' non c'e' un giro di importazioni.
- Fori con facce o vertici sul piano di un guscio rendono la booleana instabile (una volta si', una no): dopo una modifica generare il pezzo tre volte.

## Cosa provano i test

Solidi chiusi, pesi entro il 5% (paraurti dentro l'intervallo delle schede), viti in presa, luci uguali ai due lati. **Nessun contatto con tutta l'auto**: ferma, con pedali e marce, ruota sterzata di 38 gradi sollevata, a terra e su una buca. Forchetta che trattiene, sicura che ferma, cofano che si apre fino a 56 gradi, asta che si infila e regge, smontaggio nell'ordine del gioco. Il passaruota esce flettendosi: non simulato.

## Da verificare sull'auto

- Vite tra parafango e paraurti: posto e chiave (10?).
- Viti del paraurti in alto: 3 o 4. Sotto: sono 6? In che cosa si avvitano?
- Passaruota: quante viti, quanti dadi.
- Asta: a destra o a sinistra, e dove si incerniera.
- Misure facili: larghezza e lunghezza del cofano, distanza tra centro ruota e punto piu' avanti del paraurti (qui 700), raggio dell'arco (318).
- **Foto di fronte e di fianco**: servono per rifare le superfici.

## Non modellati

Molla e leva della serratura dove tira il cavo, clip laterali del paraurti, fendinebbia, targa, frecce laterali, isolante, guarnizioni, coperchio alla base del parabrezza. Il cavo passa la paratia senza gommino. I fari sono ancora quelli squadrati del gruppo elettrico: sopra resta un vuoto col parafango.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753354 (parafango), 2753353 (paraurti), 2753355 e 2753134 (cofano), 2753138 (serratura), 2753303 (griglia), 2753310 (passaruota)
- https://www.fiatforum.com/threads/headlamp-removal.503754/
- https://www.fiatforum.com/threads/panda-grill-bumper-removal.458783/
- https://club.autodoc.co.uk/pdf-manuals/club/ii-169/hatchback/headlights/pdf/EN-how-to-change-headlights-on-fiat-panda-169-replacement-guide.pdf
- https://www.autoparti.it/cofano/fiat/panda-169
- https://www.ebay.it/p/26017003678
- https://www.espertoautoricambi.it/ricambi-online/paraurti/fiat-panda/panda-169
- https://cararac.com/spec/fiat/panda/hatchback-2004/
