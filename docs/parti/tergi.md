# Tergicristallo e lavavetri davanti

Gruppo **Tergi**; vista **Insieme > Tergi e lavavetri** (24 passi). 11 schede: `tiranteria_tergicristallo`, `braccio_tergicristallo_guida`, `braccio_tergicristallo_pass`, `spazzola_tergicristallo_guida`, `spazzola_tergicristallo_pass`, `dado_tergicristallo` (2), `vite_tergicristallo` (4), `serbatoio_lavavetri`, `vite_lavavetri` (2), `tubo_lavacristallo`, `ugello_lavacristallo` (2). Motorino N15 e pompa N22 c'erano gia', nel gruppo elettrico, e qui si smontano.

![In moto](../img/tergi_moto.png)
![La vasca sotto la griglia](../img/tergi_vasca.png)
![Serbatoio](../img/tergi_serbatoio.png)
![Tiranteria](../img/tiranteria_tergicristallo.png)

## Dalle fonti

- **Manuale Fiat**: serbatoio nel passaruota destro, due viti, si toglie dopo ruota e passaruota (2752910); pompa verticale (2752913); bracci col dado M8 a **16 Nm** e il cappuccio (2752916); tiranteria con viti M6 a **10 Nm** e un piolo a incastro (2752917); motorino (2752918); ugelli a scatto sul cofano (2752912).
- **Libretto** 603.81.222: **1,8 litri**, liquido al 30% d'estate, 50% d'inverno, puro sotto i 20 sotto zero.
- **Cataloghi**: spazzole 575 e 400 mm (Bosch 3 397 118 304), serbatoio 46804527, tiranteria 46804522.

## Come funziona nel gioco

La manovella gira sempre nello stesso verso, le due aste muovono i perni di circa 88 gradi, e la spazzola segue il vetro curvo alzandosi e abbassandosi col braccio. La tabella dei moti e' calcolata da `blender/tergi.py` sul vetro vero del gioco.

## Guasti

| Guasto | Come si riconosce |
|---|---|
| Serbatoio crepato dal gelo | Si svuota da solo, ma spruzza bene |
| Ugello otturato | Un getto solo |
| Tubo staccato | Pompa che gira, nessun getto davanti, dietro si' |
| Gomme indurite | Saltano e righano tutte e due |
| Molla del braccio fiacca | Da fermo pulisce, in velocita' no |
| Tiranteria grippata | Lenti; il motorino staccato gira veloce |

Prove nuove: "Tergi sul vetro bagnato", "Riempi e spruzza davanti", "Tiranteria mossa a mano".

## Da verificare sull'auto

- Distanza fra i due perni e dove stanno sotto la griglia; lunghezza dei bracci; angolo spazzato.
- Forma del serbatoio e dove spunta il tappo.
- Posizione degli ugelli sul cofano, percorso del tubo.
- 36 quote sono stimate: le trovi segnate nelle schede.

## Come e' fatto

- `blender/tergi.py`: posizioni e moti, scrive `game/dati/tergi.json`. `blender/tergi_forme.py`: bracci e spazzole. `strumenti/percorso_lavacristallo.py`: il tubo.
- `game/script/tergi.gd` e `tests/tergi.py` fanno gli stessi conti: cambiarli insieme.
- Il tubo e' in due tratti che si toccano sull'asse della cerniera del cofano, cosi' si piega senza staccarsi.
- **Se cambia il parabrezza, il cofano o la griglia**: rilanciare `python3 blender/tergi.py`, i pezzi del gruppo, poi `pytest tests/test_tergi.py`.
