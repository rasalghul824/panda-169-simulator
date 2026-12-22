# Istruzioni di progetto

Simulatore didattico di una sola auto: Fiat Panda (169) 1.2 8v. L'utente impara a fare il meccanico. Rispondere in italiano.

**All'inizio di ogni chat leggere `docs/STATO.md`.** Una chat = un componente.

## Procedura per ogni componente

1. Cercare quote e foto su cataloghi ricambi. Mai inventare: ogni quota ha uno stato.
2. Scrivere la scheda `game/dati/parti/<id>.json`.
3. Scrivere `blender/parti/<id>.py`, che legge le quote dalla scheda.
4. Scrivere `tests/test_<id>.py`, che misura il GLB esportato. Confrontare la massa col catalogo quando c'è.
5. Integrare nel gioco e aggiungere prove in `game/test/esegui_test.gd`.
6. Lanciare `strumenti/test.sh`: deve passare tutto.
7. Fare render (`strumenti/render.py <id>`) e screenshot del gioco, e guardarli davvero.
8. Aggiornare `docs/STATO.md` e creare `docs/parti/<id>.md`.
9. Commit e push. Chiudere con riepilogo, screenshot e messaggio pronto per la chat successiva.

## Convenzioni

- Quote in mm nelle schede, mesh in metri.
- Blender: Z = asse del pezzo, +Z = lato ruota/esterno. In Godot diventa +Y.
- Stati delle quote: `misurato`, `catalogo`, `da_foto`, `stimato`, `da_confermare`.
- Coppie di serraggio: `da_confermare` finché non verificate sul manuale d'officina.
- Nomi in italiano. Niente loghi o marchi sui modelli; non salvare foto dei cataloghi nella repo.
- Importare `bpy` prima di `bmesh`.
- Assegnare i materiali con `comune.vesti` dopo le booleane, che lasciano slot vuoti.
- `tests/misure.py` separa i solidi per materiale. Ogni nuovo pezzo ha anche test di accoppiamento coi vicini.
- Se un test di accoppiamento fallisce, correggere la quota stimata, non la tolleranza.
- La scheda contiene anche `controllo` (misura e diagnosi) e `mostra` (quote nel pannello).

## Screenshot del gioco senza schermo

`xvfb-run -a godot --path game --rendering-driver opengl3 --audio-driver Dummy -- --foto=/tmp/a.png --vista=pastiglia_freno_ant --variante=usurata --azione`

Viste: `disco_freno_ant`, `pastiglia_freno_ant`, `montati` (varianti `nuovi`, `usurati`).
