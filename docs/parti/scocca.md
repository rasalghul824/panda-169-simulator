# Scocca anteriore e pianale

Gruppo **Scocca**; vista **Insieme > Scocca**: 11 schede, 27 pezzi montati, 24 passi. Regge quello che prima era sospeso in aria: radiatore, vaschetta, batteria, scarico, serbatoio.

![Tutto insieme](../img/scocca_insieme.png)
![Pianale in trasparenza: serbatoio e scarico appesi](../img/scocca_spaccato.png)
![Batteria, fascia, supporto e vaschetta](../img/scocca_batteria.png)
![Traversa superiore tolta](../img/scocca_muso.png)
![Dadi del serbatoio e ganci, da sotto](../img/scocca_smontata.png)

| Pezzo | Quantita' | Quote da catalogo | Da verificare |
|---|---|---|---|
| Puntone (fine del longherone) | 2 | nessuna | 1 su 1 |
| Traversa di rinforzo | 1 | nessuna | 1 su 1 |
| Traversa superiore | 1 | nessuna | 2 su 2 |
| Staffa alta del radiatore | 2 | nessuna | 1 su 1 |
| Staffa della vaschetta | 1 | nessuna | 1 su 1 |
| Supporto della batteria | 1 | nessuna | 1 su 1 |
| Fascia della batteria | 1 | nessuna | 2 su 2 |
| Pianale | 1 | nessuna | 3 su 3 |
| Vite M6 | 6 | nessuna | 6 su 6 |
| Vite M8 | 7 | diametro filetto 8 | 5 su 6 |
| Vite M10 | 4 | diametro filetto 10 | 5 su 6 |

In tutto 28 quote da verificare. **Le sagome non sono nelle quote: sono tutte ipotesi**, ricavate dai pezzi da reggere e dallo spazio libero.

## Dalle fonti

- **Manuale Fiat (eLearn 169, copia)**, 7210A18 e 7210A02: traversa sui puntoni della scocca, viti alte M8, viti basse M10. Prima si tolgono batteria (negativo), manicotto dell'aria, passaruota, griglia, paraurti; per il gruppo frontale completo anche fari e serratura del cofano. Traversa, radiatore e ventola escono insieme.
- **Coppie**: M10 a 40 Nm in tutte e due le pagine. M8: 24 Nm nel gruppo frontale, 40 nella sola traversa. Nel gioco 24, da confermare.
- C'e' anche una staffa di rinforzo centrale, con un dado: non modellata, manca la forma.
- Telaio alto della traversa superiore e barretta bassa di quella di rinforzo: aggiunti col gruppo Carrozzeria, vedi `carrozzeria.md`.
- **Batteria**: un video sulla 169 mostra una fascia fermata da una vite o un dado; Haynes 2004-2012 indica la chiave da 13. Forma, aggancio dietro e vite davanti sono ipotesi.
- **Poli**: il catalogo dà il positivo a destra guardando la batteria dal lato dei poli, per la 1.4 Natural Power. Nel modello i poli guardano avanti, quindi il piu' sta verso il lato guida: coerente col catalogo, ma il verso in cui e' girata la batteria va visto.
- **Fusibili davanti alla batteria**: visto sull'auto. Era gia' cosi' nel modello.
- Ossature frontali dei cataloghi: 3,0-3,4 kg, senza misure e senza dire che cosa comprendono. Qui le due traverse insieme pesano circa 5,4 kg: il confronto non basta a correggere lo spessore.

## Come si reggono i pezzi

| Pezzo | Dove |
|---|---|
| Radiatore, sotto | i due pioli nei gommini, i gommini nella mensola della traversa di rinforzo |
| Radiatore, sopra | due staffe a L: la lamiera sta nella gola del gommino |
| Vaschetta | due orecchie avvitate alla staffa, che ha il piede sul puntone sinistro |
| Batteria | vaschetta, supporto, due M8 sul longherone sinistro; la fascia la preme dall'alto |
| Scarico | quattro ganci saldati al pianale |
| Serbatoio | quattro dadi saldati: due su mensole del gradino, due su piedi dietro |

## Pezzi di altri gruppi cambiati

| Pezzo | Prima | Ora | Perche' |
|---|---|---|---|
| Secondo gancio del tubo di scarico, col suo perno | z = 1560 | z = 1460 | A 1560 il pianale e' gia' salito sopra il serbatoio |
| Quattro cablaggi e tre cavi | senza lamiera attorno | ristesi | Ora passano sopra il pianale e attorno ai puntoni |

## Scelte di modellazione

- `blender/scocca.py`: posizioni. Scrive `game/dati/scocca.json`: **non modificarlo a mano**. Coordinate dell'auto.
- Quasi tutto si ricava dai pezzi retti (pioli, orecchie, ganci, viti del serbatoio): spostando quelli, staffe e fori li seguono rigenerando.
- Il puntone sinistro ha `modello_sx`: prosegue indietro sotto ABS e batteria. A destra li' c'e' la distribuzione.
- Gli scatolati sono vuoti dentro; i dadi saldati hanno filetti veri, in fase con le viti.
- `scatola` vuole uno smusso piu' piccolo di meta' del lato corto: altrimenti il solido si rovescia.

## Cosa provano i test

Solidi chiusi e in un pezzo solo, filetti in presa, ogni gommino trattenuto nei due versi, batteria trattenuta in alto e in basso, quattro ganci e quattro orecchie del serbatoio appoggiati al pianale. **Nessun contatto con tutta l'auto**: ferma, con pedali e marce, motore che dondola di 2 gradi, assale fino a 15 gradi, ruote sterzate di 38. Radiatore che sale e serbatoio che scende dritti; con la traversa montata il radiatore non esce. La ghiera della pompa passa dal foro sotto il sedile.

## Da verificare sull'auto

- **Da che parte guardano i poli** della batteria.
- **Dadi della flangia di scarico**: quanti e che chiave (13 = M8, 17 o 16 = M10). Qui tre M8; il manuale parla di un M10x1,25 a 40 Nm.
- Come e' fermata la batteria: fascia sopra o staffa al piede.
- Traversa superiore: dritta o ad arco, e dove si avvita.
- Quante staffe tengono il radiatore in alto, o se i pioli entrano direttamente nella traversa.
- Vaschetta separata o attaccata al radiatore: se e' attaccata la sua staffa va tolta.
- Pianale: altezze, tunnel centrale, se c'e' il coperchio della pompa sotto il sedile.
- Spessori delle lamiere, sui bordi liberi.

## Non modellati

Paratia, sottoporta, tunnel, rinforzo centrale della traversa, attacchi di ABS, centraline, clacson e fari, coperchio della pompa, supporto motore sul longherone.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/169001940
- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/169001929
- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2752513
- https://www.scegliauto.com/en/video/fiat/tutorial/114470/
- https://us.haynes.com/blogs/step-by-step-guides/battery-check-fiat-panda-2004-2012
- https://cararac.com/batteries/fiat/panda.html
- https://www.espertoautoricambi.it/ricambi-online/pannellatura-anteriore/fiat-panda/panda-169
