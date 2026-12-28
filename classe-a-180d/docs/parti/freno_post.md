# Ruota e freno posteriore

Passo 3a. Vista `freno_posteriore`, 26 passi, due lati. Posti: `game/dati/freno_post.json`; sagome: `blender/freno_post.py`; movimenti: `game/script/retrotreno.gd`; prove: `tests/test_freno_post.py` e `tests/tubo_post.py`. Passo 3b: motorino, pinza e tubo, piu' sotto.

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

## Che cosa dice il manuale d'uso (W177, agosto 2022, pagine 209-212 e 451-455)

- **Si tira da solo** col cambio in P quando si spegne l'auto, o quando si slaccia la cintura e si apre la porta di guida. Anche quando l'auto e' tenuta ferma da HOLD, dal parcheggio assistito o dal regolatore di distanza.
- **Si apre da solo** a porta chiusa, cintura allacciata, auto avviata, marcia inserita, accelerando.
- **A mano**: levetta spinta = tira, levetta tirata = apre (a quadro acceso).
- **Frenata di emergenza**: levetta tenuta premuta in marcia. La rossa lampeggia; a ruote ferme il freno resta tirato.
- **Spie**: rossa fissa = tirato. Gialla = guasto. Gialla con rossa che lampeggia = non si e' chiuso o aperto: non si parte.
- Autolavaggio e traino: quadro acceso, o si tira da solo.

Manca l'edizione 2025. Del modo officina il manuale d'uso, nelle pagine lette, non parla.

## Passo 3b: motorino, pinza, tubo

Due viste. `motorino_posteriore` (12 passi): due viti da dietro, impianto chiuso, alberino girato a mano. `pinza_posteriore` (20 passi): tubo staccato, pinza via col suo motorino, tubo via.

- **Motorino**: codice letto sull'etichetta del pezzo nella foto della pinza SINISTRA A 247 423 19 00: **A 247 423 02 98**. Un annuncio da' lo stesso al sinistro e **A 247 423 04 98** al destro. La pagina di uno dei due annunci mescola codici di pinze e di motorini. **Da confermare** sul pezzo.
- **Viti del motorino**: ora un pezzo a parte (`vite_motorino_post`). Testa cilindrica con impronta incassata, in orecchie fuori dalla scatola: da foto. Una si vede, l'altra e' stimata di fronte. **Esagono da 5 o Torx: non si capisce.** Guide generiche: T25-T30 o esagono 5.
- **Alberino** (`alberino_freno_post`): nuovo, disegno nostro. La madrevite e' stata allungata a 30 mm, quanto la cavita' del pistoncino: con le pastiglie finite la vite resta in presa per 5 mm. Il filetto dentro la madrevite non e' disegnato.
- **Girare l'alberino a mano**: lo dicono guide generiche sui freni elettrici, non una fonte Mercedes. Verso di rotazione e forma del codolo da confermare.
- **Tubo scostato**: l'occhiello resta in alto, 120 mm sopra il suo posto. Posto scelto da noi: teso al 76 %, curva piu' stretta 43 mm, e la pinza passa senza toccarlo.

## Le fonti non concordano

- **Tubo**: 315, 316, 337 e 345 mm. Preso TRW, come davanti.
- **Interasse del disco**: Bosch 110, Textar 112. Vale 112, quello del cerchio.
- **Marca dell'impianto**: CBI per Ridex, Abakus, A.B.S. e Brembo; TRW per Ferodo.
- **Peso della pinza**: SKV 2,43 kg senza motorino; il modello 1,74, col motorino 2,12. **Non torna**: forse conta l'imballo, forse qui manca ghisa.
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
- Tutto esce senza attraversare niente, nell'ordine del gioco: anche motorino, pinza col tubo scostato, tubo con e senza pinza. La pinza esce prima all'indietro, poi verso l'auto.
- Il tubo segue la pinza fino al gancio: teso al massimo al 78 %, curva piu' stretta 42 mm.
- La madrevite arretra piu' di quanto sporge il pistoncino, anche con le pastiglie finite.

## Manca

Smontaggio del mozzo e del parapolvere, sensore giri dietro (3c); spurgo con gli attrezzi (6); cavo e spina del motorino (18); strumento di diagnosi e taratura (22).

## Guasti

Pastiglie dietro finite, freno dietro che resta frenato (pastiglie piantate nel supporto arrugginito), disco dietro consumato. Dal 3b: **motorino bloccato** (gialla accesa, da un lato niente ronzio, alla spina la corrente arriva) e **pinza bloccata** (cuffia strappata, pistoncino fermo anche con lo spurgo aperto). Quattro prove nuove: spie, ascolto, volt alla spina, pistoncino. I volt alla spina vengono dal principio di un motorino a due fili. Esiti e sintomi sono casi tipici, non misure.

![Nuovo](../img/freno_post_nuovo.jpg)
![Usato](../img/freno_post_usato.jpg)
![Con la ruota](../img/freno_post_ruota.jpg)
![Motorino e tubo](../img/freno_post_motorino.jpg)
![Modo officina](../img/freno_post_officina.jpg)
![Pinza appesa](../img/freno_post_appesa.jpg)
![Parapolvere](../img/parapolvere_post.jpg)
![Viti del motorino](../img/motorino_viti.jpg)
![Motorino tolto](../img/motorino_tolto.jpg)
![Alberino a mano](../img/motorino_alberino.jpg)
![Pinza che se ne va](../img/pinza_post_staccata.jpg)
![Motorino bloccato](../img/motorino_bloccato.jpg)
![Cuffia strappata](../img/pinza_post_bloccata.jpg)
![Teoria](../img/teoria_stazionamento.jpg)
