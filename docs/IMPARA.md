# Impara: le procedure passo per passo

Dal menu, **Impara**, 111 lezioni in tre parti:

- **Come funziona**: 15 temi di teoria, coi disegni che si muovono.
- **Le procedure**: 52 lavori in otto gruppi, dal cambio di una ruota alla guarnizione della testata.
- **La diagnosi**: 20 lezioni meccaniche e 24 elettroniche.

![L'elenco](img/impara_elenco.jpg)
![Una lezione](img/impara_corso.jpg)
![Un passo](img/impara_passo.jpg)

## Come funziona

Corrente, rele', quattro tempi, distribuzione, iniezione, accensione, acqua, olio, freni, ABS, frizione, cambio, sospensione, ricarica, climatizzatore: 72 pagine.

![Il motore](img/teoria_motore.jpg)
![L'acqua](img/teoria_acqua.jpg)

A sinistra poche righe, a destra il disegno. Si ferma, si rallenta, e coi cursori si cambia una cosa e si guarda che cosa succede. Le pagine "Prova tu" chiedono di portare un cursore in un punto; le domande vogliono la risposta giusta per andare avanti. Alla fine: che cosa ricordare, e le lezioni dove usarlo.

- Testi: `game/dati/teoria.json`. `par` = valori di partenza, `cursori` = `[nome, scritta, da, a, passo, unita]`, `fai` e `vuole` = la richiesta, `numeri` = da dove vengono i numeri (si legge sotto il disegno), `poi` = le lezioni collegate.
- Codice: `game/script/gioco/scuola_teoria.gd` (pagine) e `disegno_teoria.gd` (un metodo `_nome` per disegno; i conti sono funzioni statiche, con quote e rapporti presi dalle schede).
- Prova: `solo_teoria.gd` controlla i conti e percorre ogni pagina muovendo i cursori veri.

## Che cosa c'e' in una lezione di lavoro

La copertina dice quando si fa il lavoro, i pericoli, che cosa comprare, gli attrezzi e tutti i passi. Poi tre modi:

1. **Guarda come si fa**: a ogni passo le azioni in ordine, l'avviso, le viti con chiave e coppia, il perche'. Il cerchio segna le viti o il pezzo; "Fammi vedere" fa il movimento.
2. **Fallo tu con gli attrezzi**: la modalita' Lavora, vite per vite, con le istruzioni a fianco. "Dammi l'attrezzo" mette in mano quello giusto. Alla fine il collaudo delle viti.
3. **Mettiti alla prova**: "Che cosa fai adesso?", tre risposte. Si passa con almeno quattro risposte su cinque giuste al primo colpo.

Uscendo si riprende dallo stesso passo. Da un lavoro di un cliente c'e' il pulsante per la lezione di quel pezzo.

## Diagnosi meccanica

20 lezioni, 186 passi: il clima (basi, manometri, perdite, stazione di ricarica: `docs/parti/clima.md`), l'orecchio (motore e ruote, vedi `docs/SUONI.md`), i guasti che vanno e vengono e quelli doppi (vedi `docs/CASI.md`, dove c'e' anche l'esame finale), metodo, compressione, benzina, aria falsa, acqua, olio, scarico, freni (consumo e pedale), rumori, giochi, frizione e cambio.

![Le prove](img/impara_prove.jpg)

Si usa la pagina "Prove" della Diagnosi: prima l'auto sana, poi quelle col difetto, e a ogni risultato che cosa vuol dire. Poi **Ora da solo**, come sotto.

- Testi: `game/dati/scuola_meccanica.json`, stesso formato delle elettroniche. `vuole.prova` = la prova di `diagnosi.json`, `dice` = le parole che devono comparire nel risultato.
- Codice e prova sono gli stessi: `scuola_elettrica.gd`, `solo_elettrica.gd`.

## Diagnosi elettronica

L'ultimo gruppo di Impara: 24 lezioni, 211 passi, un componente alla volta, dal multimetro alla rete tra le centraline.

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
