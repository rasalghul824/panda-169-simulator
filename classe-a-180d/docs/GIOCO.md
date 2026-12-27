# Il gioco

- **Clienti**: ogni guasto di `diagnosi.json` diventa un lavoro. Diagnosi, ordine, smontaggio, collaudo, conto. Regole in `game/script/gioco/carriera.gd`.
- **Prezzi**: `listino.json`. `prezzi` con fonte, `stime` senza: il gioco lo scrive.
- **Come si arriva a un pezzo**: `smontaggi.json`, rifatto da `prova_gioco.gd` guardando chi sparisce a ogni passo.
- **Casi difficili** (due guasti, o uno che va e viene): il codice c'e', `casi.json` e' vuoto fino al passo 25.
- **Salvataggio**: cartella e firma diverse dall'altro gioco (`classe_a_180d`). Cambiando la forma dei dati alzare `VERSIONE` in `salvataggio.gd`.
- **Nomi**: app "Officina Classe A 180 d", Android `it.officinaclassea.prova`. Tutti e due i giochi stanno sullo stesso telefono.
