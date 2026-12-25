# Chat 3: gioco

Ramo `chat3-gioco`. Guida completa: `docs/GIOCO.md`.

- [x] 1. Salvataggio con versione e recupero
- [x] 2. Lavori su commissione
- [x] 3. Soldi, tempo, reputazione
- [x] 4. Menu e guida
- [ ] 5. Prestazioni sul telefono
- [ ] 6. APK di prova per Android

## Per le altre chat

- Un guasto nuovo in `diagnosi.json` diventa da solo un lavoro: niente da aggiungere qui.
- Un pezzo nuovo ha gia' un prezzo stimato dal nome o dal gruppo.
- Se cambiano i passi di una vista, `solo_gioco.gd` rifa' `game/dati/smontaggi.json` e lo dice: va messo nel commit. Se vi dimenticate il gioco se ne accorge e lo ricalcola al volo.
- Cambiato in `lavoro.gd` e `accesso.gd`: le viti di un cliente sono solo quelle del suo lavoro; cambiando vista si liberano le mesh (prima la memoria cresceva di 100 MB a vista).
