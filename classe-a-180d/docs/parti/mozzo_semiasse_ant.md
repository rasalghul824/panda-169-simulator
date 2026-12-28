# Semiasse e mozzo davanti

Passo 2c. Due viste: `semiasse_anteriore` (18 passi, il freno resta su) e `mozzo_anteriore` (38 passi). La `sospensione_anteriore` ora ne ha 28: prima di abbassare il montante si sfila la semiasse. Posti: `semiasse` in `game/dati/sospensione_ant.json`. Movimenti: `game/script/semiasse.gd`, rifatti in `tests/semiasse.py`: **cambiarli insieme**.

## Da catalogo (nomi in `FONTI.md`)

- **Semiasse destra** A 177 330 25 00: il negozio dell'usato della casa la elenca per la 177.010 con OM 654 e cambio a otto marce, 7 kg, "albero intermedio non compreso". EAI T78862, stesso codice: 505 mm, 30 denti alla ruota, 27 al cambio, giunti 99 e 93. Il modello pesa 7,03 kg.
- **Filetto** M14x1,5 femmina nel codolo: la tiene una **vite**, non un dado. SKF col mozzo nuovo da' una vite e quattro viti.
- **Mozzo**: 30 denti (GSP 9330093, in elenco per la 177.010). I 33 stimati prima erano sbagliati: corretto.

## Le fonti non concordano, o non dicono

- **Lunghezza destra**: 492, 500, 501, 505, 509, 511, 512. Quasi tutte quelle in elenco dicono "cambio manuale", una sola "automatico" (492). Presa 505 perche' il codice della casa e' quello giusto. Nessuno dice da dove a dove si misura.
- **Sinistra**: codice non trovato. Tutte quelle in elenco 540-545, il cambio e' manuale o non detto. Nel gioco 543, `da_confermare`. Che finisca con un codolo da 27 denti e' dedotto: a destra due marche scrivono denti interni.
- **Giunto interno**: 86, 93 o 94 secondo la marca.
- Una sinistra da 585 e' per la A 180 a benzina: scartata.

## Stimato

Posto del giunto interno (70 mm sopra l'asse ruota a ruota appesa, circa pari a terra): cambio e motore non ci sono, e il telaietto lascia poco altro spazio. La destra finisce a 312 mm dalla mezzeria: li' ci sara' l'albero intermedio. Forma e proporzioni da una foto GSP. Limite di 23 gradi del giunto interno: valore tipico, non di questo.

**Coppie non trovate**: vite della semiasse (nel gioco 115 Nm, una M14 su altre marche: quasi di sicuro la casa vuole anche un angolo) e viti del mozzo (80, valore comune per una M12). Il gioco lo dice. Non usarle sull'auto.

## Come si muove

- Da ruota appesa a terra il giunto interno scorre di 3,6 mm e passa da 12,7 a 1,5 gradi. L'albero non si allunga mai.
- **Per sfilarla** il montante si tira in fuori di 7 gradi attorno al duomo. Nel gioco il montante sta fermo e si sposta l'auto. Il codolo arriva 44 mm dietro il mozzo.
- **Perche' si sfila anche per togliere la gamba**: con il montante giu' di 130 mm il giunto interno dovrebbe piegarsi di 32 gradi. Viene dai conti del modello, non dal manuale: **da confermare**. Sfilata, si lega dietro la gamba.
- Il tubo del freno va sganciato prima: agganciato resta teso come una corda (99,6 % della sua lunghezza).
- Le cuffie sono mesh con due ossa: le pieghe si dividono la strada. `soffietto.gd` del gioco vicino e' servito solo come idea.

## Controllato sul modello

- Nessun contatto da ruota appesa a 110 mm di corsa, da nuovo e da usato, a destra e a sinistra; ne' mentre esce, mentre il montante scende, mentre la gamba esce.
- Esce dall'auto da sotto e in avanti, senza passare dove ci sara' il motore. La sinistra, piu' lunga, ha la sua strada.
- Mozzo e viti escono diritti. Con la semiasse nel mozzo alle quattro viti non si arriva.
- **Il giunto copre il dado della sfera**: la bussola non entra, ci va la chiave combinata da 21 (aggiunta alla cassetta). La dinamometrica li' non arriva: sull'auto vera serve una chiave a zampa. Dipende dal posto stimato della sfera.
- **Tubo del freno**: con la semiasse montata passava a 2 mm dal giunto. Girato l'occhiello di 4 gradi e spostata la staffa di 8 mm (posti stimati): ora passa a circa un centimetro, con gli stessi limiti di prima.
- Il `montante_ant` ha preso 3 mm di aria attorno al giunto, dalla parte dell'auto.

## Il sensore giri

Guardato: nel modello sta dietro e in alto, a 1 mm dall'anello. Con la semiasse montata resta libero, quindi non l'ho spostato. Se sull'auto entra dalla finestra in basso e avanti **resta da vedere**.

## Semplificato o mancante

- Dentro i giunti ci sono una stella e tre rulli pieni: sfere, gabbia e grasso no.
- Albero intermedio, cambio, paraolio e anello di fermo destro: passo 14. Testina dello sterzo da staccare: passo 5.
- Lo sterzo non piega ancora il giunto: provato solo a ruote dritte.
- SKF mette nel kit anche un tappo di protezione: non si sa dove va, non fatto.
- Cambiare solo la cuffia o solo il giunto non si fa: si monta la semiasse intera.
- La variante Rumoroso del mozzo e' uguale a quella arrugginita, con in piu' il grasso colato.

## Guasti

Cuscinetto rumoroso, cuffia strappata, giunto che scatta. Esiti e sintomi sono casi tipici, non misure.

![Semiasse](../img/semiasse_nuova.jpg)
![Cuffia strappata](../img/semiasse_strappata.jpg)
![Sfilata dal mozzo](../img/semiasse_sfilata.jpg)
![Legata mentre il montante scende](../img/semiasse_legata.jpg)
![Mozzo tolto](../img/mozzo_tolto.jpg)
![Cuscinetto rumoroso](../img/mozzo_rumoroso.jpg)
