# Chat 3: gioco

Ramo `chat3-gioco`. Guida completa: `docs/GIOCO.md`.

- [x] 1. Salvataggio con versione e recupero
- [x] 2. Lavori su commissione
- [x] 3. Soldi, tempo, reputazione
- [x] 4. Menu e guida
- [x] 5. Prestazioni sul telefono (misurate qui, non ancora su un telefono vero)
- [x] 6. APK di prova per Android: `strumenti/apk.sh`

## Per le altre chat

- Un guasto nuovo in `diagnosi.json` diventa da solo un lavoro: niente da aggiungere qui.
- Un pezzo nuovo ha gia' un prezzo stimato dal nome o dal gruppo.
- Se cambiano i passi di una vista, `solo_gioco.gd` rifa' `game/dati/smontaggi.json` e lo dice: va messo nel commit. Se vi dimenticate il gioco se ne accorge e lo ricalcola al volo.
- Cambiato in `lavoro.gd` e `accesso.gd`: le viti di un cliente sono solo quelle del suo lavoro; cambiando vista si liberano le mesh (prima la memoria cresceva di 100 MB a vista).
- Cambiato in `parte.gd`: `separa` tiene le forme semplificate dei pezzi. Chi divide un pezzo da solo faccia lo stesso, o da lontano si disegnano tutti i triangoli.
- La prima scena ora e' `scene/gioco.tscn`. `foto.sh` funziona come prima.

## Servirebbe

- Chat 1 e 4: un passo che tolga i pezzi elencati in fondo a `docs/GIOCO.md`. Finche' manca, li' la riparazione e' solo un pulsante.
- Chat 4: `esegui_test.gd` riga 105 aspetta ancora le misure vecchie di `vano_plancia` e `bocchetta_plancia` (tre errori "scala reale" dopo la plancia nuova). Non le ho toccate.
- Chat 1: `esegui_test.gd` aspetta ancora il testo vecchio di `vite_sedile` ("pulsanti: vite_sedile, stato 0"). Non l'ho toccato.
