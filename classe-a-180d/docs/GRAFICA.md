# Grafica

- **Materiali**: `game/script/libreria_materiali.gd`. `BASI` = materiali puliti; `PEZZI` = per ogni materiale del GLB `[base, da nuovo, da usato, {variante: ritocchi}]`. I ritocchi da usato non si sommano a quelli da nuovo.
- Ci sono gia' ricette pronte per quasi tutto (`ZINCO`, `V_GOMMA`, `V_FUSIONE`, `V_OLIO`, `DENTI`, `V_VANO`, `VETRO`...). Il colore dell'auto (`TINTA_AUTO`) e' da confermare con le foto.
- **Campi**: `strumenti/campi.py <id>` calcola dove si fermano sporco e ruggine. Rifarlo se cambia la forma. Lamiere sottili: prima in `GUSCI`. Vetri e tubi lunghissimi: in `SENZA`.
- **Superfici tagliate**: dare un materiale all'utensile prima di `sottrai`, cosi' i grezzi di fusione restano opachi (esempio: canali del disco).
- **Vista con piu' pezzi**: metterla in `VISTE`, o resta con la luce semplice.
- **Trasparenza**: `velo.gdshader`, dalle funzioni di `Montaggio`. Colori di spiegazione sempre con `LibreriaMateriali.strato`.
- **Scritte sulla gomma**: `strumenti/fianco.py`, con gli stessi raggi di `superficie.gdshaderinc`. Un'altra misura di gomma: cambiarli tutti e due.
- Le varianti che non cominciano come in `FRESCHE` contano come vecchie.
- Pezzi mancanti: `python3 strumenti/grafica_mancante.py`. Texture e licenze: `game/materiali/FONTI.md`.
