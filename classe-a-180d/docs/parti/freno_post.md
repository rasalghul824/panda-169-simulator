# Ruota e freno posteriore

Passo 3a. Vista `freno_posteriore`, 26 passi, due lati. Posti: `game/dati/freno_post.json`; sagome: `blender/freno_post.py`; movimenti: `game/script/retrotreno.gd`; prove: `tests/test_freno_post.py` e `tests/tubo_post.py`.

**Assi diversi dal davanti**: x = ALTO, y = INDIETRO, z = ruota. Nel gioco tutto sta sotto il nodo `lato`, girato di mezzo giro.

## Da catalogo (nomi in `FONTI.md`)

- **Disco** pieno 276 x 11, minimo 9, alto 43, centraggio 67, codice A 247 423 01 12. Modello 4,27 kg, Textar 4,2: parete e flangia scelte perche' torni, non e' una conferma.
- **Pastiglie** WVA 22986, 106,2 x 48,8 x 17,3, uguali dentro e fuori, senza spia.
- **Pinza**: un pistoncino da 38, ghisa, **dietro l'asse**, per freno di stazionamento **elettrico**. Destra A 247 423 20 00, sinistra A 247 423 19 00.
- **Tubo** A 247 420 36 00: TRW 315 mm, femmina M10x1, occhiello per vite M12x1.
- **Mozzo** per codice U54, A 247 356 02 00: flangia 148,9, larghezza 64,5, quattro viti.
- Cerchio, gomma, valvola e bulloni: quelli davanti.

## Freno di stazionamento elettrico: confermato, con un limite

Sei pinze nell'elenco Autodoc della 177.010 dicono "per freno di stazionamento elettrico", due "con motorino". Il manuale d'uso ufficiale W177 (agosto 2022) lo chiama elettrico. L'edizione 2025 non e' stata letta. Le pagine delle singole pinze nella tabella delle auto elencano la 177.003 e altre, non la 177.010.

## Le fonti non concordano

- **Tubo**: 315, 316, 337 e 345 mm. Preso TRW, come davanti.
- **Interasse del disco**: Bosch 110, Textar 112. Vale 112, quello del cerchio.
- **Marca dell'impianto**: CBI per Ridex, Abakus, A.B.S. e Brembo; TRW per Ferodo.
- **Peso della pinza**: SKV 2,43 kg senza motorino; il modello 1,72. **Non torna**: forse conta l'imballo, forse qui manca ghisa.
- **Parapolvere**: ce ne sono due. Il 247 423 02 20 e' in elenco per auto 4MATIC, quindi multilink. Il 247 423 10 00 e' qui per esclusione: **da confermare**.

## Da foto

Due dita e finestra della pinza, telaio chiuso del supporto coi tubi lunghi, motorino con spina in alto, occhiello del tubo sul dorso, parapolvere stretto dalle viti del mozzo. La foto (pinza sinistra usata) torna con "dietro l'asse": solo cosi' lo spurgo sta in alto.

## Stimato

Tutte le misure di pinza, supporto, motorino e posti dei pezzi. L'angolo della pinza: qui e' orizzontale. Perni, cuffie, vite del disco, vite forata, rondelle, raccordo e viti del mozzo sono **i pezzi davanti riusati**. Dentro la pinza (vite e madrevite) e' un disegno nostro, dal principio; che il pistoncino si spinga senza girare e' da confermare.

**Coppie: nessuna trovata.** Il gioco usa 28 Nm per la pinza e 115 per il supporto, ordini di grandezza da altre Mercedes (2006-2015: 25 e 115) e dal forum per il davanti, e lo dice.

## Provvisorio

`attacco_post` NON e' un pezzo dell'auto: un tratto di braccio e un moncone di ammortizzatore, inventati, col taglio dipinto di rosso. Reggono mozzo, supporto, tubo e gancio fino al passo 4. La sospensione dietro non lavora: per alzare la ruota scende il pavimento.

## Il modo officina

Il motorino tira indietro la madrevite; nel gioco pinza e motorino diventano trasparenti mentre si muove. Lo strumento di diagnosi non c'e' ancora (passo 22): il passo si guarda e basta, e il testo lo dice. Avviso di sicurezza sulle dita in vista, passi e lezioni.

Al ritorno: prima il pedale, poi si chiude il modo officina.

## Controllato sul modello

- Nessun contatto da nuovo e da consumato; la ruota gira libera, aria minima 6,3 mm (dipende da forme stimate: **non dice quanta ce n'e' sull'auto**).
- Tutto esce senza attraversare niente, nell'ordine del gioco. La pinza esce prima all'indietro, poi verso l'auto.
- Il tubo segue la pinza fino al gancio: teso al massimo al 78 %, curva piu' stretta 42 mm.
- La madrevite arretra piu' di quanto sporge il pistoncino, anche con le pastiglie finite.

## Manca (passo 3b)

Smontaggio del mozzo, del parapolvere, del tubo e del motorino; sensore giri dietro; cavo e spina del motorino (18). Per cambiare la pinza serve aprire il tubo: quindi non c'e' ancora il guasto della pinza bloccata.

## Guasti

Pastiglie dietro finite, freno dietro che resta frenato (pastiglie piantate nel supporto arrugginito), disco dietro consumato. Esiti e sintomi sono casi tipici, non misure.

![Nuovo](../img/freno_post_nuovo.jpg)
![Usato](../img/freno_post_usato.jpg)
![Con la ruota](../img/freno_post_ruota.jpg)
![Motorino e tubo](../img/freno_post_motorino.jpg)
![Modo officina](../img/freno_post_officina.jpg)
![Pinza appesa](../img/freno_post_appesa.jpg)
![Parapolvere](../img/parapolvere_post.jpg)
