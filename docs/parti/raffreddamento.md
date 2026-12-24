# Raffreddamento

Gruppo **Raffredd.**; vista **Insieme > Raffredd.**: 16 schede, 25 pezzi montati, 28 passi tra prove, smontaggio e rimontaggio, piu' un cursore che e' la temperatura del motore.

![Tutto insieme](../img/raffreddamento_insieme.png)
![Motore caldo, in trasparenza](../img/raffreddamento_caldo.png)
![Manicotto alto e ventola](../img/raffreddamento_ventola.png)
![Manicotto basso e tubo di ferro](../img/raffreddamento_basso.png)
![Tubo di ferro dietro lo scarico](../img/raffreddamento_ferro.png)
![Ventola e tubi tolti](../img/raffreddamento_smontato.png)

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Radiatore | larghezza massa 500, altezza massa 322, spessore massa 23, diametro bocchettone 35 | 7 su 11 |
| Elettroventola con telaio | diametro ventola 292, potenza 85 | 6 su 8 |
| Vite del telaio ventola | nessuna | 6 su 6 |
| Vite di spurgo del radiatore | nessuna | 6 su 6 |
| Gommino del radiatore | nessuna | 3 su 3 |
| Manicotto superiore | lunghezza 370, diametro radiatore 33, diametro motore 26, massa 210 | 1 su 5 |
| Manicotto inferiore | lunghezza 250, diametro radiatore 34, diametro tubo 28 | 1 su 4 |
| Tubo rigido della pompa acqua | massa 360 | 5 su 6 |
| Vite del tubo acqua | nessuna | 6 su 6 |
| Vaschetta di espansione | lunghezza 186, larghezza 146, altezza 135, capacita 0.92 | 4 su 8 |
| Tappo della vaschetta | pressione 1.4, diametro 50, altezza 39 | 0 su 3 |
| Tubo tra radiatore e vaschetta | diametro interno 18.5, massa 190 | 2 su 4 |
| Tubetto di sfiato | nessuna | 2 su 2 |
| Fascetta grande | nessuna | 2 su 2 |
| Fascetta media | nessuna | 2 su 2 |
| Fascetta piccola | nessuna | 2 su 2 |

## Versione scelta

1.2 60 CV **senza climatizzatore**, con **vaschetta separata**. I cataloghi per la stessa auto hanno anche:

- radiatore da 500 mm con la vaschetta attaccata di lato: secondo un forum inglese e' la soluzione piu' comune dal 2006 circa;
- radiatore da 580 mm e ventola da circa 235 W, con il clima.

**E' la prima cosa da guardare aprendo il cofano**: se la vaschetta e' un tutt'uno col radiatore, vanno rifatti radiatore, vaschetta e tubetti.

## Come funziona nel modello

- Sotto 87 gradi (catalogo) il termostato e' chiuso: nel radiatore non passa niente. Tutto aperto a 102, stimato.
- Ventola: parte a 97, seconda velocita' a 102, si ferma a 92. **Soglie stimate**: quelle vere sono nella centralina motore.
- Il livello sale perche' i 4,5 litri dell'impianto si dilatano: circa 11 mm a 90 gradi. Il fondo sta fermo, la superficie sale.
- L'acqua entra in alto a sinistra, attraversa il radiatore ed esce in basso a destra; il tubo di ferro la porta alla pompa.
- Scolando si svuota la vaschetta; la vite di spurgo si apre prima e si chiude quando esce liquido senza bolle.

## Dalle fonti

- Massa radiante 500 x 322 x 23 e bocchettoni da 35 (altri cataloghi 34 o 34,5; spessore 18 o 24).
- Ventola da 292 mm e 85 W senza clima. Due velocita': rele' nel libretto Fiat, resistenza in un forum.
- Manicotto superiore 370 mm, interno 33 e 26, 210 g, "sinistra, superiore, da motore a radiatore".
- Manicotto inferiore "destra in basso", 250 mm; i diametri 34 e 28 vengono da un altro ricambio dello stesso catalogo.
- Tubo di ferro: 360 g, OE 55185422 e 55245750. Forma da un disegno esploso e da una foto del motore 1.2 (FiatForum, discussione 511132): si infila di lato accanto alla pompa, manda un ramo grosso al radiatore e uno sottile, dietro il collettore di scarico, fino al lato cambio. **Una** vite, con chiave da 10 (discussione 472243).
- Vaschetta 186 x 146 x 135 mm; 0,92 litri viene da un altro ricambio per la stessa auto.
- Tappo da 1,4 bar, OE 46799364.
- Procedura Fiat (eLearn 0010T20): si scola dal manicotto basso; due spurghi, sul radiatore e sul tubo del riscaldamento.
- Libretto Fiat, pp. 163-164: PARAFLU UP al 50% con acqua demineralizzata; livello tra MIN e MAX a freddo; la ventola puo' partire da sola.
- Litri dell'impianto: 4,5 "a memoria" di un utente di forum.

## Verifica coi pesi

Il peso di catalogo controlla le quote stimate:

| Pezzo | Catalogo | Modello | Cosa dice |
|---|---|---|---|
| Manicotto superiore | 210 g | 211 g | Lo spessore di 4,4 mm torna |
| Tubo della vaschetta | 190 g | 191 g | Con lo stesso spessore deve essere lungo circa 500 mm |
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
| Basamento | ingresso acqua rivolto in avanti, vite accanto | ingresso rivolto verso il cambio, vite in fondo; nervature davanti piu' basse | Come nella foto; il ramo sottile passa tra muro e catalizzatore |

## Cosa provano i test

Solidi chiusi, misure e pesi di catalogo, 30 tubi e 7 pale contati, ventola che gira libera, lunghezza e curve dei manicotti, **nessun contatto con motore, cambio, comandi e avantreno**, manicotti e fascette trattenuti dal bordino, filetti in presa, vaschetta piu' alta di radiatore e termostato, liquido che a 110 gradi non trabocca.

## Da verificare sull'auto

- **Vaschetta separata o attaccata al radiatore.**
- Posizione di radiatore (qui 53 mm a destra della mezzeria), vaschetta e ventola: ipotesi, scelte perche' i manicotti di catalogo arrivino.
- Diametri del tubo di ferro (28 e 18 qui), altezza a cui passa e punto della staffa.
- Numero di pale, forma del telaio, viti o incastri.
- Soglie della ventola e litri dell'impianto.
- Dove si attacca il tubo della vaschetta: radiatore o ritorno alla pompa.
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
