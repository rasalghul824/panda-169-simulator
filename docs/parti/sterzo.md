# Sterzo

Dal volante alle ruote. Gruppo **Sterzo**; vista **Insieme > Sterzo**: cursore del volante, 3 manovre e 20 passi di smontaggio e rimontaggio.

![Ruote dritte](../img/sterzo_dritto.png)
![Tutto a sinistra](../img/sterzo_sinistra.png)
![Scatola al banco](../img/sterzo_scatola_banco.png)

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Scatola dello sterzo | lunghezza con tiranti 990, corsa 152, distanza fori 339, diametro stelo 14.2, giri volante 3 | 8 su 13 |
| Tirante dello sterzo | diametro filetto 12, passo filetto 1.5, lunghezza totale 242, lunghezza alla spalla 228, diametro filetto snodo 14, passo filetto snodo 1.5, lunghezza filetto snodo 14, diametro gola 12, diametro snodo 35 | 6 su 15 |
| Cuffia della scatola sterzo | lunghezza 200, diametro interno scatola 55, diametro interno tirante 12 | 1 su 4 |
| Vite della scatola sterzo | nessuna | 6 su 6 |
| Traversa anteriore (parte centrale) | distanza fori 339 | 3 su 4 |
| Albero con due giunti cardanici | diametro stelo 14.2 | 4 su 5 |
| Bullone del giunto dello sterzo | nessuna | 6 su 6 |
| Piantone con servosterzo elettrico | lunghezza 680, larghezza 300, altezza 290 | 5 su 8 |
| Volante | nessuna | 4 su 4 |
| Vite centrale del volante | nessuna | 6 su 6 |

## Come funziona

- Il volante gira l'albero, il pignone sposta la cremagliera: 3 giri, 152 mm. I tiranti spingono i montanti.
- Il servosterzo e' un motore elettrico sul piantone. La scatola e' solo meccanica: niente olio.
- Due giunti cardanici perche' volante e scatola non sono in linea. Il secondo compensa gli scatti del primo.
- I tiranti stanno dietro l'asse: cremagliera a destra, ruote a sinistra. Per questo il pignone sta davanti alla cremagliera.

## Scelte di modellazione

- I pezzi nascono in sede, nelle coordinate dell'auto (`blender/auto.py`). I punti comuni stanno in `game/dati/impianto.json`, letti da Blender, test e gioco.
- `blender/sterzo.py` calcola assi e perni delle crociere. Il pignone e' generato facendolo rotolare sulla cremagliera: ingrana davvero.
- `Sterzo` (gioco) e `tests/sterzo.py` fanno gli stessi conti: cambiarli insieme. `Soffietto` piega la cuffia con due ossa.
- `Avantreno` mostra scatola, traversa e cuffia anche nella vista "Davanti".

## Quote corrette collegando i tiranti

| Quota | Prima | Ora | Perche' |
|---|---|---|---|
| Tirante, centro snodo | 198 | 213 | Catalogo: 242 mm totali, 228 alla battuta |
| Tirante dentro la testina | 35 | 20 | Da punta a punta servono 990 mm |
| Testina verso il centro auto | 46 | 62 | Come sopra |

## Quote corrette montando il cambio

| Quota | Prima | Ora | Perche' |
|---|---|---|---|
| Fissaggi della scatola | 42 davanti alla cremagliera | 42 dietro | Davanti c'e' il differenziale |
| Larghezza della traversa | 210 | 145 | Come sopra |
| Pignone (`pignone_y`) | -828 | -768 | Il suo fondo toccava la corona |
| Sbandamento del pignone | 15 gradi | 16,5 | Cardani sotto i 40 gradi |

## Cosa provano i test

Solidi chiusi, quote, 990 mm da punta a punta, nessun contatto da un fermo all'altro (denti e cardani compresi), filetti in presa, tirante di lunghezza costante, verso giusto, scatola che esce dal passaruota.

## Da verificare sull'auto

- **Diametro di sterzata**: il modello gira in circa 7,2 m, il libretto dice 9,1. Con 152 mm di corsa servirebbe un braccio di sterzo piu' lungo dei 125 mm presi da una foto, ma a 140 la testina tocca il cerchio. Misurare braccio e corsa vera.
- Massa: 3,3 kg calcolati con i tiranti, 4,6 da catalogo. Il corpo vero e' piu' robusto.
- Volante: dal disegno quotato Fiat 2751165 il mozzo sta 807 mm dietro l'asse anteriore e 729 sopra, col piano inclinato di 25 gradi (+-15 mm). Qui 805, 705 e 33 gradi, per far passare il piantone sotto il quadro e davanti alla paratia. La centralina del servosterzo sta ora sotto il tubo: sopra passa il condotto della bocchetta. Da guardare.
- Posizione di piantone e pignone; sagoma di traversa, piantone e volante: stimate.
- Coppie dal manuale Fiat: scatola M12x1,25 a 80 Nm (le viti erano M10), giunto 28, piantone 15, controdado del tirante 34. **Volante: il manuale parla di un dado M16x1,5 a 50 Nm, qui c'e' una vite M12**: da guardare. Snodo sulla cremagliera: nessuna fonte.

## Fonti

- https://www.auto-doc.it/pezzi-di-ricambio/scatola-comando-sterzo-pompa-10299/fiat/panda/panda-169/17627-1-1-169-axa1a
- https://www.dipacommerce.com/it/scatola-sterzo-meccanica-fiat-panda-169.html
- https://www.espertoautoricambi.it/ricambi-online/scatola-guida/fiat-panda/panda-169
- https://www.pezzidiricambio24.it/ricambios/scatola-sterzo/fiat/panda-169
- https://www.tuttoautoricambi.it/pezzi-di-ricambio/fiat/servosterzo/panda-169.html
- https://www.tuttoautoricambi.it/pezzi-di-ricambio/fiat/cuffia-scatola-sterzo/panda-169.html
- https://www.autovaux.co.uk/delphi-ta1969-inner-tie-rod-lh-rh-fiat-panda
- https://www.espertoautoricambi.it/ricambi-online/testine-sterzo/fiat-panda/panda-169
- https://2407.pl/en/traction-steering/fiat-cars/panda-van-169-4177/
- https://www.autoparti.it/ponte-assale/fiat/panda-169
- https://www.auto-doc.it/pezzi-di-ricambio/piantone-di-guida-10302/fiat/panda/panda-169
- https://www.autoricambiusati.eu/home-page/sterzo/piantone-sterzo-elettrico-city/piantone-servosterzo-elettrico-fiat-panda-2-169-03-12-51746818-26096709104.1.1.284.gp.21103.uw
- https://media.carooline.com/media/0161_DOC/XZB1216IT.PDF
