# Casi difficili ed esame finale

## Casi difficili

Nella Diagnosi, "Allenati su" → **Casi difficili**. In Impara: le lezioni "Va e viene" e "Due guasti insieme". Dati: `game/dati/casi.json`. I guasti sono quelli di `diagnosi.json`: qui si combinano.

- **Due insieme (7)**: uno copre o ha causato l'altro. `Paziente.new("a+b")` somma i due guasti, in gioco e in Python. Riparato il primo, l'auto cambia, i minuti restano, le misure vecchie passano nel quaderno e `dopo` dice che cosa si nota.
- **Va e viene (7)**: l'auto e' sana finche' non si rifanno le condizioni giuste (caldo, acqua, cavi scossi, porte, portellone, buche). Allora tutti gli strumenti vedono il guasto. Ripetendo la mossa, o con lo spray freddo, sparisce. Con `memoria` lo scanner tiene l'errore e il quadro del momento.

Regole per un caso nuovo, controllate da `tests/test_casi.py`: i due guasti non devono cambiare lo stesso valore di `p`, e possono condividere solo l'esito di `strada`. Prova del gioco: `solo_casi.gd`.

Le situazioni sono inventate per insegnare: quale pezzo della Panda ceda davvero cosi', e quanto spesso, non e' verificato.

## Esame finale

In Impara, in fondo a sinistra. 23 domande a sorte (teoria, meccanica, elettronica, sicurezza, procedure, orecchio) e tre auto: una meccanica, una elettrica, un caso difficile. Una risposta sola, nessun indizio. Si puo' uscire e riprendere: la risposta gia' data resta.

![Le competenze](img/esame.jpg)

- Si passa col 70 per cento, due auto su tre e **nessun errore di sicurezza**. Trovare il guasto pesa il triplo.
- Voto di un'auto: un quarto in meno per ogni pezzo buono cambiato, un quarto se ci si mette troppo.
- Alla fine le competenze in sette aree e che cosa ripassare.
- Dati: `game/dati/esame.json` (sicurezza, procedure, auto, domande `fuori` perche' senza la lezione non si capiscono). Codice: `game/script/gioco/esame.gd`. Prova: `solo_esame.gd`.
- E' un esame del gioco, non un titolo.

## Nella carriera

Arrivano coi clienti, dopo i primi sei lavori: regole in `docs/GIOCO.md`. Un caso nuovo in `casi.json` ci entra da solo; le prove sono in `solo_gioco.gd`.
