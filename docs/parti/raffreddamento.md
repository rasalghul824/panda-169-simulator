# Raffreddamento

Gruppo **Raffredd.**; vista **Insieme > Raffredd.**: 13 schede, 21 pezzi montati, 24 passi tra prove, smontaggio e rimontaggio, piu' un cursore che e' la temperatura del motore.

![Tutto insieme](../img/raffreddamento_insieme.png)
![Motore caldo, in trasparenza](../img/raffreddamento_caldo.png)
![Manicotto alto e ventola](../img/raffreddamento_ventola.png)
![Manicotto basso e tubo di ferro](../img/raffreddamento_basso.png)
![Tubo di ferro dietro lo scarico](../img/raffreddamento_ferro.png)
![Ventola e tubi tolti](../img/raffreddamento_smontato.png)

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Radiatore | larghezza massa 500, altezza massa 322, spessore massa 23, diametro bocchettone 35 | 5 su 11 |
| Elettroventola con telaio | diametro ventola 292, potenza 85 | 6 su 8 |
| Vite del telaio ventola | nessuna | 6 su 6 |
| Vite di spurgo del radiatore | nessuna | 6 su 6 |
| Gommino del radiatore | nessuna | 3 su 3 |
| Manicotto superiore | lunghezza 410, diametro radiatore 33, diametro motore 26, massa 210 | 1 su 5 |
| Manicotto inferiore | lunghezza 250, diametro radiatore 34, diametro tubo 28 | 1 su 4 |
| Tubo rigido della pompa acqua | massa 360 | 5 su 6 |
| Vite del tubo acqua | nessuna | 6 su 6 |
| Vaschetta di espansione | diametro 96 e 71, altezza 202, collo 143 inclinato di 18 gradi (dal disegno Fiat) | 5 su 11 |
| Tappo della vaschetta | pressione 1.4, diametro 50, altezza 39 | 0 su 3 |
| Fascetta grande | nessuna | 2 su 2 |
| Fascetta media | nessuna | 2 su 2 |

## Versione scelta

1.2 60 CV **senza climatizzatore**: radiatore da 500 mm con la **vaschetta attaccata al fianco destro**. Lo dice il manuale Fiat:

- 1088B20, senza clima (procedura 2752537, disegno 2046255): il radiatore si sfila con la vaschetta attaccata, guardando da davanti sta a sinistra, cioe' sul lato destro dell'auto;
- schema dell'impianto (2753463, disegno 2045476): "6, Reservoir" e' sul fianco del radiatore, dal lato della distribuzione; bocchettone alto a sinistra, basso a destra;
- 1088B24, col clima (procedura 2752538): qui invece c'e' un tubo della vaschetta da staccare, e il radiatore esce senza. E' la versione da 580 mm, con la vaschetta separata (cataloghi: 186 x 146 x 135 mm, 0,92 o 1,1 litri).

La somma torna: 500 mm piu' la vaschetta occupano il posto dei 580 mm con clima. Fino al 25 dicembre 2026 il modello aveva la vaschetta separata a sinistra, con due tubetti, due fascette e una staffa: tolti.

## Come funziona nel modello

- Sotto 87 gradi (catalogo) il termostato e' chiuso: nel radiatore non passa niente. Tutto aperto a 102, stimato.
- Ventola: parte a 97, seconda velocita' a 102, si ferma a 92. **Soglie stimate**: quelle vere sono nella centralina motore.
- Il livello sale perche' i 4,6 litri dell'impianto si dilatano: circa 25 mm a 90 gradi, perche' il cilindro e' stretto. Il fondo sta fermo, la superficie sale.
- L'acqua entra in alto a sinistra, attraversa il radiatore ed esce in basso a destra; il tubo di ferro la porta alla pompa.
- Scolando si svuota la vaschetta; la vite di spurgo si apre prima e si chiude quando esce liquido senza bolle.

## Dalle fonti

- Massa radiante 500 x 322 x 23 e bocchettoni da 35 (altri cataloghi 34 o 34,5; spessore 18 o 24).
- Ventola da 292 mm e 85 W senza clima. Due velocita': rele' nel libretto Fiat, resistenza in un forum.
- Manicotto superiore 370, 394 o 410 mm secondo il ricambio: qui 410, il solo che arriva col radiatore spostato a sinistra. Interno 33 e 26, 210 g, "sinistra, superiore, da motore a radiatore".
- Manicotto inferiore "destra in basso", 250 mm; i diametri 34 e 28 vengono da un altro ricambio dello stesso catalogo.
- Tubo di ferro: 360 g, OE 55185422 e 55245750. Forma da un disegno esploso e da una foto del motore 1.2 (FiatForum, discussione 511132): si infila di lato accanto alla pompa, manda un ramo grosso al radiatore e uno sottile, dietro il collettore di scarico, fino al lato cambio. **Una** vite, con chiave da 10 (discussione 472243).
- Tappo da 1,4 bar, OE 46799364.
- Procedura Fiat (eLearn 0010T20): si scola dal manicotto basso; due spurghi, sul radiatore e sul tubo del riscaldamento.
- Libretto Fiat, pp. 163-164: PARAFLU UP al 50% con acqua demineralizzata; livello tra MIN e MAX a freddo; la ventola puo' partire da sola.
- Litri dell'impianto: **4,6** (capacita', manuale Fiat 2751183). I 6,5 della procedura 2752378 sono della 1.3 Multijet.

## Verifica coi pesi

Il peso di catalogo controlla le quote stimate:

| Pezzo | Catalogo | Modello | Cosa dice |
|---|---|---|---|
| Manicotto superiore | 210 g | 211 g | Lo spessore di 4,4 mm torna |
| Tubo di ferro | 360 g | 359 g | Con i due rami torna con parete da 1 mm. Prima, senza il ramo sottile, ne servivano 2,5 |

## Scelte di modellazione

- `blender/raffreddamento.py`: posizioni, percorsi, soglie. Scrive `game/dati/raffreddamento.json`: **non modificarlo a mano**. Coordinate dell'auto.
- `tests/raffreddamento.py` e `game/script/raffreddamento.gd` fanno gli stessi conti: cambiarli insieme.
- I manicotti sono calzati davvero sui bocchettoni: dentro seguono il bordino, fuori portano la fascetta. La lunghezza e' fissa e la curva si adatta.
- `condotto` fa un tubo cavo senza booleane, `auto.bocchettone` il profilo comune dei bocchettoni.
- Le alette sono blocchi con le lamelle dipinte, i 30 tubi sono veri.

## Quote corrette provando i manicotti

| Pezzo | Prima | Ora | Perche' |
|---|---|---|---|
| Bocchettoni del termostato | 32 mm | 28 mm | Il manicotto da quel lato ha 26 o 28 di interno |
| Bocchettone verso il radiatore | in basso e avanti | quasi dritto avanti | Con 370 mm il manicotto non arrivava |
| Bocchettone del termostato | dritto avanti | girato di 24 gradi verso il cambio | Verso il radiatore, ora piu' a sinistra |
| Fine del tubo di ferro | su 114, y -434 | su 160, y -400 | Perche' il manicotto basso da 250 mm non facesse un gomito |
| Basamento | ingresso acqua rivolto in avanti, vite accanto | ingresso rivolto verso il cambio, vite in fondo; nervature davanti piu' basse | Come nella foto; il ramo sottile passa tra muro e catalizzatore |

## Cosa provano i test

Solidi chiusi, misure e pesi di catalogo, 30 tubi e 7 pale contati, ventola che gira libera, lunghezza e curve dei manicotti, **nessun contatto con motore, cambio, comandi e avantreno**, manicotti e fascette trattenuti dal bordino, filetti in presa, bocca della vaschetta piu' alta di radiatore e termostato, vaschetta trattenuta dal radiatore, liquido che a 110 gradi non trabocca.

## Da verificare sull'auto

- Diametro e altezza della vaschetta, come si aggancia al radiatore (qui una spina in basso e un perno a scatto in alto, ipotesi).
- Posizione di radiatore (qui 20 mm a sinistra della mezzeria) e ventola: ipotesi, scelte perche' ci stia la vaschetta e i manicotti di catalogo arrivino.
- Diametri del tubo di ferro (28 e 18 qui), altezza a cui passa e punto della staffa.
- Numero di pale, forma del telaio, viti o incastri.
- Soglie della ventola.
- Fascette a vite o elastiche.

## Non modellati

Sensore di temperatura, connettori, interno delle vaschette laterali.

## Fonti

- https://www.auto-doc.it/pezzi-di-ricambio/radiatore-acqua-componenti-10203/fiat/panda/panda-169/18093-1-2-4x4-169-axb2a
- https://www.espertoautoricambi.it/fiat-ricambi/panda-169/9159/10203/radiatore-acqua-componenti
- https://www.tuttoautoricambi.it/marca-automobilistica/pezzi-di-ricambio-fiat/panda-169/1553/10203/radiatore-acqua-componenti.html
- https://www.auto-doc.it/pezzi-di-ricambio/ventola-10437/fiat/panda/panda-169/18093-1-2-4x4-169-axb2a
- https://www.auto-doc.it/pezzi-di-ricambio/flessibili-condotti-acqua-di-raffreddamento-10200/fiat/panda/panda-169/17628-1-2-169-axb11-169-axb1a
- https://www.autoparti.it/fiat/panda-169/26621/10200/flessibili-condotti-acqua-di-raffreddamento
- https://www.topautoricambi.it/pezzi-di-ricambio/flessibili-condotti-acqua-di-raffreddamento/10200/fiat-panda-169/26621-1-2-natural-power-169-axb1a
- https://www.autoparti.it/fiat/panda-169/17628/10212/serbatoio-di-compensazione
- https://www.autoparti.it/fiat/panda-169/504/15068/tappo-vaschetta-radiatore
- https://www.autoparti.it/fiat/panda-169/17628/10195/termostato
- https://www.autoricambicimino.it/tubi-acqua-ferro/10489-tubo-acqua-in-ferro-500-panda-169.html
- https://4cardata.info/elearn/169/2/2009000/2000902/2001394/2752378/
- https://www.fiatforum.com/threads/loosing-coolant.511132/ (forma del tubo di ferro)
- https://www.fiatforum.com/threads/identifying-rusty-pipe.472243/ (vite del tubo)
- https://fiatforum.com/threads/coolant-pipe-help.431583 (due diametri d'innesto)
- https://www.fiatforum.com/threads/coolant-loss-on-1-2-panda.496545/page-2
- https://www.fiatforum.com/threads/panda-169-1-2-radiator-fan.501709/
- https://www.fiatforum.com/threads/panda-169-overheating.502425/
