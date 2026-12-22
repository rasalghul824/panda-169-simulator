# Freno posteriore a tamburo

Quindici pezzi, schede `game/dati/parti/*_post.json`. Nel gioco: gruppo **Post.** e vista **Insieme > Dietro** (28 passi, destra e sinistra).

![Freno aperto](../img/post_ganasce.png)
![Ganasce sul banco](../img/post_smontato.png)

| Pezzo | Quote da catalogo (mm) | Da verificare |
|---|---|---|
| Tamburo freno posteriore | diametro interno 180, diametro massimo 181.3, diametro esterno 214, altezza totale 54, profondita pista 40, diametro centraggio 59, interasse fori 98, numero fori bulloni 4 | 6 su 14 |
| Ganascia freno posteriore | diametro tamburo 180, larghezza 32, spessore nuovo 4.5 | 6 su 9 |
| Cilindretto freno posteriore | diametro pistoncini 20.64, interasse viti 35, diametro filetto tubo 10, passo filetto tubo 1 | 5 su 9 |
| Vite del cilindretto | nessuna | 6 su 6 |
| Puntone con registro | nessuna | 4 su 4 |
| Leva del freno a mano | nessuna | 3 su 3 |
| Cavo del freno a mano (estremità) | nessuna | 3 su 3 |
| Molla superiore delle ganasce | nessuna | 4 su 4 |
| Molla inferiore delle ganasce | nessuna | 4 su 4 |
| Fermo della ganascia | nessuna | 4 su 4 |
| Piatto portaganasce | nessuna | 5 su 5 |
| Mozzo posteriore con cuscinetto | diametro flangia 117, altezza totale 60.8, diametro interno 30, diametro sede coperchietto 52, interasse fori 98 | 8 su 13 |
| Dado del mozzo posteriore | chiave 32 | 5 su 6 |
| Coperchietto del mozzo | diametro 52 | 2 su 3 |
| Fuso (tratto di assale) | diametro fuso 30 | 4 su 5 |

## Come funziona

- **Pedale**: il cilindretto spinge le due ganasce in alto; in basso poggiano sul fermo del piatto.
- **Freno a mano**: il cavo tira la leva, la leva spinge il puntone, il puntone allarga le stesse ganasce.
- **Puntone**: allungandolo si riprende il gioco delle guarnizioni consumate.
- Il fuso sta fermo: girano mozzo, tamburo e ruota.

## Scelte di modellazione

- Origine comune: asse ruota, faccia del mozzo su cui appoggia il tamburo. Quasi tutti i pezzi nascono gia' in sede; le altre posizioni stanno in `game/script/freno_posteriore.gd` e `tests/posteriore.py`: cambiarle insieme.
- La ganascia dietro e' la stessa di quella davanti, girata di mezzo giro.
- Ruota, bulloni, viti del tamburo e raccordo del tubo sono i modelli dell'anteriore (ipotesi: stesse viti).
- Il tamburo ha una quota massima, non minima: `quota_massima` nel `controllo` della scheda.
- Il braccio dell'assale e' ipotizzato: passa sotto l'asse perche' il perno del fermo anteriore esca da dietro.

## Cosa provano i test

Solidi chiusi, quote, masse vicine al catalogo (tamburo 3,16 kg contro 3,1; mozzo 1,20 contro 1,19), nessun contatto a freno montato (nuovo e usurato), gioco 0,4 mm che si chiude quando i pistoncini spingono, leva che spinge il puntone, ogni pezzo che esce senza urti nell'ordine del gioco.
Le masse di tamburo e mozzo sono state avvicinate al catalogo ritoccando quote stimate: non confermano quelle quote.

## Da verificare sull'auto

- **Impianto**: scelto Bosch. I ricambi Lockheed non sono intercambiabili: controllare prima di comprare.
- Filetto del dado (M22x1,5 stimato) e coppie: dado 280 Nm, viti tamburo 10 Nm, viti cilindretto 10 Nm.
- Spessore minimo della guarnizione: 1,5 mm, da confermare sul manuale.
- Sagoma di piatto, leva, puntone e molle: da foto o stimate.

## Fonti

- https://www.auto-doc.it/pezzi-di-ricambio/tamburo-freno-10133/fiat/panda/panda-169/17628-1-2-169-axb11-169-axb1a
- https://www.auto-doc.it/pezzi-di-ricambio/tamburo-freno-10133/fiat/panda/panda-169/26621-1-2-natural-power-169-axb1a
- https://www.tuttoautoricambi.it/pezzi-di-ricambio/fiat/freno-a-tamburo/panda-169.html
- https://www.motordoctor.it/freni-a-tamburo/fiat/panda
- https://club.auto-doc.it/manuals/come-cambiare-ganasce-freno-della-parte-posteriore-su-fiat-panda-169-guida-alla-sostituzione-10401
- https://club.auto-doc.it/manuals/come-cambiare-cuscinetto-ruota-della-parte-posteriore-su-fiat-panda-169-guida-alla-sostituzione-10130
- https://www.mister-auto.it/kit-ganasce-freno/fiat/panda/panda-169-1-2-44kw-2003/
- https://www.bremboparts.com/europe/it/catalogue/fiat-panda-169-1-2-169axf2a-169axf1a/000000504-1
- https://www.motordoctor.it/cilindretto-freno/fiat/panda
- https://www.auto-doc.it/pezzi-di-ricambio/cilindretto-ruota-10128/fiat/panda/panda-169/17628-1-2-169-axb11-169-axb1a
- https://www.auto-doc.it/pezzi-di-ricambio/cilindretto-ruota-10128/fiat/panda/panda-169/33070-1-2-lpg-169-axb1a
- https://www.auto-doc.it/skf/1362653
- https://www.rexbo.it/skf/kit-cuscinetto-ruota-vkba3540
