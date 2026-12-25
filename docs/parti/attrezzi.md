# Attrezzi e modalita' "Lavora"

I passi dello smontaggio si fanno con le mani: si sceglie l'attrezzo, si tocca la vite, si svita, si imbocca con le dita, si stringe alla coppia giusta. Il modello e' il gioco Wrench: viti con filetto e coppia veri, si puo' sbagliare, due modi di girare la chiave (un tocco, oppure a mano).

![La ruota](../img/lavoro_ruota.png)
![La testata, con la prolunga](../img/lavoro_testata.png)
![Scegliere l'attrezzo](../img/lavoro_cassetta.png)
![Un cassetto](../img/attrezzi_cassetto.png)
![Il pannello](../img/attrezzi_carrello.png)

## Come si gioca

1. In una vista di **Insieme** con passi di smontaggio (tutte tranne Schema, Diagnosi e Attrezzi) si preme **Lavora**, in alto.
2. Cerchi arancioni = viti da fare. Azzurro = imboccata o accostata. Verde = a posto. Rosso = rovinata.
3. In basso a sinistra c'e' quello che hai in mano: toccalo per aprire la cassetta.
4. Finite le viti si preme il pulsante del passo. Alcuni passi vogliono un attrezzo speciale: cavalletti, estrattore, dime.
5. Rimontando: **Dita**, poi cricchetto, poi dinamometrica regolata coi pulsanti Nm. Testata, banco e ingranaggio vogliono anche i gradi: snodato, e goniometro nell'altra mano.
6. **Ripeti sulle altre** rifa' lo stesso lavoro sulle viti uguali, nell'ordine giusto. **Che vite e'?** dice misura, coppia e da dove viene il numero. **Collaudo** elenca le viti lente, troppo strette o mancanti.
7. **Un tocco / A mano**: nel secondo la leva segue il dito, il cricchetto torna a vuoto e al clic ci si deve fermare.

Errori possibili: misura sbagliata (non entra, gira a vuoto, arrotonda), bussola cromata sull'avvitatore, dinamometrica per svitare, chiave prima delle dita, vite spezzata, ordine sbagliato (croce, dal centro), altro capo non tenuto fermo.

## La cassetta

Vista **Insieme > Attrezzi**: carrello a cinque cassetti, pannello, cric e gru. 145 voci; toccandone una si legge a cosa serve.

- `game/dati/attrezzi.json`: misure con stato e fonte, testo, coppia massima. Bussole 1/4 e 1/2, lunghezze di cricchetti, dinamometriche e meta' delle chiavi da catalogo; il resto stimato. I diametri di catalogo sono di bussole a 12 lati.
- `blender/attrezzi.py`: un GLB solo (`attrezzi.glb`), un oggetto per voce. Bussola con la bocca a 0, leve con la spalla del quadro a 0.
- `game/icone/attrezzi.png`: icone nell'ordine del json. Aggiunto un attrezzo, rifarle: `xvfb-run godot --path game --rendering-method gl_compatibility --rendering-driver opengl3 -s res://test/fai_icone.gd`.

## Come e' fatta

- `Bulloneria`: le viti di un passo non sono in un elenco. Si muove il passo e si guarda chi gira ed esce lungo il proprio asse. **Un pezzo nuovo si lavora da solo** se la sua vite ha `chiave`, `chiave_esagonale` o `impronta` nella scheda e un nome che comincia per `vite_`, `dado_`, `bullone_`...
- `Serraggio`: le regole, senza disegno. Coppia dalla scheda (`serraggi`); se manca, valore usuale per il diametro, e il gioco lo dice.
- `Accesso`: raggi contro le mesh vere. Decide se la bussola entra e se la leva ha spazio per girare: da qui nasce il bisogno di prolunghe e chiavi.
- `Lavoro`: passo, camera, tocchi, animazioni, suoni, pannelli.
- `Cassetta`: la vista del carrello.
- `game/dati/lavori.json`: attrezzi speciali per passo, chi si tiene fermo, ordine, gradi, viti solo accostate finche' l'auto e' alzata (`accosta`) e strette a terra (`riprendi`).

## Prove

`pytest tests/test_attrezzi.py` (modelli e misure) e `solo_lavoro.gd` (un minuto): un giocatore automatico smonta e rimonta OGNI vista vite per vite e il collaudo deve dire "a posto". `prova_tocco.gd`: dita vere sui pulsanti e sulle viti. Una vista sola: `-- motore`.

Foto: `--lavora`, poi `--salta=N`, `--prendi=cricchetto_38,bussola_38_13,altra:chiave_15`, `--vite=N`, `--tieni=N`, `--ripeti`, `--nm=24`, `--cassetta=0..6`, `--indizio`, `--collaudo`. `--lavora` riparte dal primo passo: va messo prima di `--salta`.

## Stimato, da sapere

- Quanto tira ogni leva (forza di una mano per la lunghezza), +25% per sbloccare, x1,5 con la ruggine, rottura a 2 volte la coppia, minuti.
- Coppie "usuali" quando la scheda non ne ha: ordine di grandezza, NON del manuale.
- Lo spazio dipende dalle forme dei pezzi, spesso stimate. Se nel modello non passa nessun attrezzo si lavora lo stesso.

## Non fatto

- Raccordi dei tubi freno sulla pompa, morsetti e poche altre viti che non sono pezzi a se': li' basta l'attrezzo giusto.
- La posizione dell'altra mano non e' disegnata. Snodo cardanico: solo dritto. Zampa di gallina: citata, non c'e'.
- Il lavoro non si salva uscendo dalla vista.
