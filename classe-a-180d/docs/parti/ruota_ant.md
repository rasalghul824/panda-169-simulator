# Ruota anteriore

Vista `freno_anteriore`: sei passi in piu', tre in testa e tre in coda. Posti in `game/dati/freno_ant.json` (`ruota`, `sede_bullone`, `valvola`). Prove: `tests/test_ruota_ant.py`.

## Da catalogo

- **Cerchio** A 177 401 01 00, 6,5J x 16 ET 44, 5 x 112, foro 66,6, cinque coppie di razze, 7,88 kg (negozio ufficiale, meinik). Modello 7,51 kg. Kunzmann: non va col freno sportivo U29.
- **Gomma** 205/60 R16 92V, diametro 652,4. Modello 8,97 kg contro 9,15 di una sola marca.
- **Bullone** A 000 990 49 07: M14x1,5, chiave 17, sfera di raggio 14, collare 24,6, lungo 49. Modello 79 g, Vaico 80.
- **Coppia**: prima 80 Nm al massimo, poi **130 Nm**, in diagonale, ad auto abbassata. Manuale d'uso ufficiale in linea, Classe A 5 porte, aprile 2024.

## Le fonti non concordano

- Gambo del bullone: 27 Eibach, 26 Vaico, 28 Topran. Scelto 27.
- Sensore di pressione: rdks-shop da' A 000 905 41 04 / 72 05, altri A 000 905 21 02.
- Sensori o no: il manuale descrive due sistemi, adac dice che i sensori ci sono.

## Stimato

- Forma delle razze (**disegno nostro**, non quello della casa), del canale e del mozzo; spessori scelti perche' il peso torni.
- Quanta lega c'e' sotto la testa del bullone: 6,7 mm. Decide quanto filetto prende.
- Larghezza vera della gomma, 213 mm; battistrada nuovo, 8 mm, disegno inventato.
- Tutta la valvola. Dado 8 Nm: da confermare.
- Limite di 1,6 mm: a memoria, fonte da aggiungere.

## Controllato sul modello

- La pinza sta nel cerchio da 16: aria minima 3,6 mm, da nuova e da consumata. Dipende da due forme stimate: **non dice quanta ce n'e' sull'auto**.
- La ruota gira e si sfila senza toccare niente. Le bussole da 17, normale e da avvitatore, entrano nel pozzetto.
- I bulloni premono sulla sfera, prendono tutta la flangia del mozzo e sporgono 0,3 mm.
- Con la bussola corta la leva tocca la gomma: serve la bussola lunga o una prolunga.

## Semplificato

- Gomma sempre tonda: a terra non si schiaccia.
- Gomma, cerchio e valvola non si separano: servono smontagomme ed equilibratrice, che mancano. Mancano anche i contrappesi e l'antifurto.
- Per abbassare la ruota si alza il pavimento col basamento della colonnina, poi la scocca scende e carica la molla.
- Il montante e' stato rifatto al passo 2a (`sospensione_ant.md`).

## Guasti

Gomma consumata ai bordi, cerchio piegato all'interno, valvola corrosa che perde.

![Nuova](../img/ruota_nuova.jpg)
![Usata](../img/ruota_usata.jpg)
![Con la leva](../img/lavora.jpg)
![Bordi finiti](../img/ruota_bordi.jpg)
![Cerchio piegato](../img/cerchio_storto.jpg)
