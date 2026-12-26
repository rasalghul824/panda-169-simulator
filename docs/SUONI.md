# Suoni dell'auto

Nella Diagnosi la pagina **Ascolta**: si avvia, si cambiano giri, velocita', sterzo, frizione, freno, strada, freddo o caldo, e il posto da cui si ascolta. Serve a capire che cosa SEGUE il rumore: i giri, le ruote, la strada. L'onda in alto fa vedere il ritmo anche col telefono muto.

![Ascolta](img/ascolta.jpg)

- In folle giri e velocita' sono separati: se cambiano i giri e il rumore no, il motore e' innocente.
- Fuori dall'abitacolo l'auto e' sul ponte: niente strada e niente buche.
- Dal risultato di una prova, "Ascoltala" mette gia' l'auto come serve.
- In Impara: due lezioni ("L'orecchio sul motore", "L'orecchio sulle ruote") e **Allena l'orecchio**, dieci rumori a caso con tre risposte.
- Opzioni: suoni accesi o spenti.

## Come sono fatti

Nessuna registrazione: li calcola `strumenti/suoni.py` in `game/suoni/*.ogg`. I ritmi sono veri (scoppi a 820 giri, un cilindro o due che mancano, giri di ruota con la gomma di catalogo). **Il timbro e' ricostruito e nessuno l'ha confrontato con una Panda vera**: volumi, note dei fischi e risonanze sono stimati. Sotto i 350 Hz un telefono e' muto: ai suoni bassi si aggiungono armoniche.

- `game/dati/suoni.json`: `regole` (guasto, condizioni, che cosa segue, quanto si sente da ogni posto), `prove` (come mettere l'auto per ogni prova), `marce` (chi gratta), `quiz`.
- `game/script/suoni_auto.gd`: `livelli` dice che cosa si sente, senza altoparlanti; il resto mescola. `strumenti/ascolto.gd` e' la pagina, `gioco/orecchio.gd` il gioco.
- Un guasto nuovo che fa rumore: una funzione in `suoni.py`, una regola nel json, rilanciare `suoni.py` e l'import.
- Prove: `tests/test_suoni.py` (ritmi, giunte, niente gracchi) e `solo_suoni.gd`.

## Mancano

Rumori delle spazzole, della ventola e della radio; una registrazione vera con cui confrontare il timbro.
