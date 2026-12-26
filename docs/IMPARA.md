# Impara: le procedure passo per passo

Dal menu, **Impara**: 44 lezioni in sette gruppi, dal cambio di una ruota alla guarnizione della testata.

![L'elenco](img/impara_elenco.jpg)
![Una lezione](img/impara_corso.jpg)
![Un passo](img/impara_passo.jpg)

## Che cosa c'e' in una lezione

La copertina dice quando si fa il lavoro, i pericoli, che cosa comprare, gli attrezzi e tutti i passi. Poi tre modi:

1. **Guarda come si fa**: a ogni passo le azioni in ordine, l'avviso, le viti con chiave e coppia, il perche'. Il cerchio segna le viti o il pezzo; "Fammi vedere" fa il movimento.
2. **Fallo tu con gli attrezzi**: la modalita' Lavora, vite per vite, con le istruzioni a fianco. "Dammi l'attrezzo" mette in mano quello giusto. Alla fine il collaudo delle viti.
3. **Mettiti alla prova**: "Che cosa fai adesso?", tre risposte. Si passa con almeno quattro risposte su cinque giuste al primo colpo.

Uscendo si riprende dallo stesso passo. Da un lavoro di un cliente c'e' il pulsante per la lezione di quel pezzo.

## Diagnosi elettronica

L'ultimo gruppo di Impara: 21 lezioni, 171 passi, un componente alla volta, dal multimetro alla rete tra le centraline.

![Lo schema](img/impara_schema.jpg)
![La spina](img/impara_spina.jpg)
![L'onda](img/impara_onda.jpg)

Ogni lezione va cosi': il percorso della corrente sullo schema, le misure sull'auto sana, le stesse su un'auto guasta, "dov'e' il guasto?". Si lavora col multimetro e l'oscilloscopio veri della Diagnosi: il pannello a sinistra dice che cosa collegare e si spunta da solo, sul disegno e' segnato dove mettere il puntale. "Fallo per me" fa il collegamento. Poi **Ora da solo**: un guasto a caso tra quelli della lezione, con due indizi.

- Testi: `game/dati/scuola_elettrica.json`. `vuole` = strumenti, puntali e auto; `atteso` = il campo della misura; `segui` = il percorso; `auto` = il guasto sul ponte da quel passo.
- Codice: `game/script/gioco/scuola_elettrica.gd`; la spina disegnata e' `game/script/strumenti/schema_sensore.gd`.
- Prova: `solo_elettrica.gd` fa ogni lezione e controlla che la misura cada dove dice il testo. Una lezione nuova va scritta e poi provata cosi'.

## Come e' fatto

- `game/dati/scuola.json`: `passi` (testo di ogni passo, per vista e `proprieta=valore`), `corsi` (le lezioni), `extra` (le cose da fare che nel modello non si muovono: controlli, spurgo, prova su strada).
- `game/script/gioco/scuola.gd`: la lezione aperta e il pannello. Le pagine sono in `pagine_gioco.gd`. Si ricorda tutto in `user://scuola.cfg`, separato dalle partite.
- Le coppie e le chiavi non sono scritte nei testi: arrivano da `Serraggio`, con la fonte. `game/dati/scuola_viti.json` e' rifatto da solo da `solo_scuola.gd`.
- `Lavoro.attrezzi_per` prova gli attrezzi del carrello e scarta quelli che non vanno o non ci stanno.

## Aggiungere una lezione

Una voce in `corsi`: `vista`, `passi` (nomi delle proprieta'; con `=valore` se ne serve uno solo, con `!` se conta solo l'ultima volta), `extra` (`["inizio" | "fine" | "proprieta=valore", nome]`), `pezzi` che insegna a cambiare. Un passo nuovo di una vista vuole il suo testo in `passi`: almeno due azioni. Se la lezione salta di proposito dei passi che servirebbero, dirlo in `senza`: il giocatore lo legge.

Poi `godot --headless --path game -s res://test/solo_scuola.gd [-- lezione ...]`: controlla i testi, che non manchi nessun passo, e percorre ogni lezione nei tre modi.

I tempi delle lezioni sono stimati per chi e' alle prime armi. I limiti di usura e le quantita' nei testi vengono dal manuale dove e' scritto, gli altri sono valori usuali d'officina.
