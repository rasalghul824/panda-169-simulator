# Chat 1: pezzi mancanti

| Blocco | Stato |
|---|---|
| 1. Presa accendisigari P50 | Fatto: 3 schede, tavola 18 nello schema, 3 guasti. `docs/parti/accendisigari.md` |
| 2. Cinture dietro, soglie, alette, specchietto, maniglie, rivestimenti | Da fare |
| 3. Guarnizioni delle porte, cilindretti, tiranti | Da fare |
| 4. Tamponi del portellone, ugello e tubo del lavalunotto | Da fare |
| 5. Ruota di scorta | Da fare |
| 6. Chiavette, interruttore della retro, valvola dell'olio, fascette dei tubi freno | Da fare |
| 7. Airbag | Da fare |
| 8. Radio e altoparlanti | Aspetta "PLANCIA PRONTA" della chat 4 |

## Per la chat 4

- **La presa segue il mobiletto da sola**: le misure del mobiletto stanno ora in `blender/mobiletto_comune.py`. Spostandolo basta cambiarle li', poi rilanciare `elettrico.py`, `interni.py`, `mobiletto`, `mostrina_tunnel`, `presa_accendisigari`, `accendisigari` e `percorsi_elettrici.py cablaggio_porte`.
- Sul `mobiletto` ho aggiunto solo un passaggio per il filo. Il disegno Fiat 7040L20 mostra un rivestimento del tunnel piu' lungo (freno a mano in mezzo, portabicchieri dietro, tre dadi): se lo rifate, la mostrina sta subito davanti al freno a mano.

## Per la chat 2

- Vestiti: `presa_accendisigari`, `accendisigari`. Da vestire col gruppo 11: `mostrina_tunnel`.
