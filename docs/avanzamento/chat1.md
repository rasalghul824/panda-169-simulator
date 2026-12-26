# Chat 1: pezzi mancanti

| Blocco | Stato |
|---|---|
| 1. Presa accendisigari P50 | Fatto: 3 schede, tavola 18 nello schema, 3 guasti. `docs/parti/accendisigari.md` |
| 2. Cinture dietro, soglie, alette, specchietto, maniglie, rivestimenti | Fatto: 16 schede, 4 guasti, cavi delle porte ristesi. `docs/parti/rivestimenti.md` |
| 3. Guarnizioni delle porte, cilindretti, tiranti | Fatto: 4 schede, 3 guasti, vestiti. `docs/parti/porte.md` |
| 4. Tamponi del portellone, ugello e tubo del lavalunotto | Fatto: 3 schede, 3 guasti, vestiti. `docs/parti/portellone.md` |
| 5. Ruota di scorta | Fatto: 4 schede, 2 guasti, vestiti. Sta nel bagagliaio, dove prevista. `docs/parti/ruota_scorta.md` |
| 6. Chiavette, interruttore della retro, valvola dell'olio, fascette dei tubi freno | Fatto: 5 schede, 4 guasti, vestiti. Le chiavette sono rulli, molle e cursori (manuale Fiat); l'interruttore I20 c'era gia', col circuito. `docs/parti/cambio.md` |
| 7. Airbag | Fatto: 8 schede, tavola 19 nello schema, 5 guasti, vestiti. `docs/parti/airbag.md` |
| 8. Radio e altoparlanti | Fatto: 6 schede (anche antenna), tavola 20 nello schema, 5 guasti, vestiti. `docs/parti/radio.md` |
| 9. Tergicristallo e lavavetri davanti | Fatto: 11 schede, vista nuova, 6 guasti, 3 prove, vestiti. `docs/parti/tergi.md` |
| 10. Passi per i pezzi che nessuna vista toglieva | Fatto: 12 passi e i loro contrari in Elettrico, Freni, Porte, Aria e Carrozzeria. Resta a tempo solo cio' che e' saldato |

## Per tutte

- **Tutti gli otto blocchi sono finiti.** `esegui_test.gd` intero dura piu' di 40 minuti e non e' mai arrivato in fondo in questa chat: fatte invece le prove `solo_*` di diagnosi, elettrico, plancia, abitacolo, materiali, gioco e lavoro, piu' tutti i test Python tranne freni (una nota qui sotto) senza errori.

- **Dopo `percorsi_elettrici.py` rilanciare anche `strumenti/percorso_lavalunotto.py`**, poi `tubo_lavalunotto`, `tappeto_pavimento` e `paratia` (il foro e' in `FORI_PARATIA`).

## Per la chat 4

- **Tergi davanti (blocco 9)**: N15 spostato e inclinato come la tiranteria; fori nuovi in `cofano_ant` (ugelli), `griglia_parabrezza` (perni), dadi in `paratia` e nel `longherone_ant` destro. La corsa in piu' del cofano, per infilare l'asta, passa da 1,12 a 1,08: a 1,12 toccava i bracci.

- **Airbag e radio**: la plancia ha una finestra per lo sportello dell'airbag, il cassetto un foro per il suo interruttore, `tunnel_pianale` una staffa, le porte tre dadi per altoparlante, il tetto un foro. Nei pannelli delle porte la tasca e' piu' corta e c'e' la griglia.

- **`test_impianto_freni.py::test_col_resto_davanti` non passa su main**: l'asta dell'albero dello sterzo attraversa il servofreno (1690 mm3), dopo lo spostamento del volante. Non l'ho toccato.
- **Terza e quarta**: nei disegni Fiat 2046586-2046589 il loro mozzo sta sul primario, da noi sul secondario.

- **La presa segue il mobiletto da sola**: le misure del mobiletto stanno ora in `blender/mobiletto_comune.py`. Spostandolo basta cambiarle li', poi rilanciare `elettrico.py`, `interni.py`, `mobiletto`, `mostrina_tunnel`, `presa_accendisigari`, `accendisigari` e `percorsi_elettrici.py cablaggio_porte`.
- Sul `mobiletto` ho aggiunto solo un passaggio per il filo. Il disegno Fiat 7040L20 mostra un rivestimento del tunnel piu' lungo (freno a mano in mezzo, portabicchieri dietro, tre dadi): se lo rifate, la mostrina sta subito davanti al freno a mano.
- **Spostata la plancia, ristendere i cavi**: `percorsi_elettrici.py` senza nomi segue gia' l'ordine giusto. `rivestimento_montante_ant` e `raccordo_soglia` partono dal bordo della plancia di oggi (z 627): i contorni sono in `blender/rivestimenti.py`.

## Per la chat 2

- Gia' vestiti coi blocchi 7 e 8: airbag, centralina, interruttore, cavi, radio, altoparlanti, antenna. Campi rifatti: volante, cassetto, plancia, tunnel, devioguida, quadro, body computer, tappeto, porte, pannelli, tetto.

- Vestiti: `presa_accendisigari`, `accendisigari`. Da vestire col gruppo 11: `mostrina_tunnel` e le 16 schede di `docs/parti/rivestimenti.md`.
- Cambiati di forma e coi campi gia' rifatti: `fiancata`, `tetto`, `sottoporta`, `pianale`, `paratia`.
