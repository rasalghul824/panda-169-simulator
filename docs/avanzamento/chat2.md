# Chat 2: grafica realistica

| Gruppo | Stato |
|---|---|
| 9, scocca e cellula | Fatto: 17 pezzi (la staffa della vaschetta non esiste piu'). Viste "Scocca" e "Cellula" accese |
| 10, carrozzeria, porte e vetri | Fatto: 68 pezzi, vista "Carrozz." accesa |
| 12, attrezzi | Fatto: 151 oggetti, anche in mano nella modalita' Lavora. Pulsanti "Nuovi" e "Usati" nella cassetta |
| 7, benzina e scarico | Fatto sullo scarico nuovo coi due collari: 31 pezzi, viste "Benzina" e "Scarico" accese |
| 11, plancia e interni | Fatto sulla plancia nuova: 33 pezzi, viste "Plancia", "Interni", "Porte" e "Cellula" accese |
| Pezzi nuovi della chat 1 | Vestiti tutti quelli arrivati: `mostrina_tunnel` e le 16 schede dei rivestimenti |

**Per la chat che tocca gli attrezzi**: un attrezzo nuovo usa i colori gia' presenti in `attrezzi.glb`; poi `strumenti/campi.py attrezzi`.

**Per le altre chat**: chi cambia la forma di un pezzo gia' vestito rilancia `strumenti/campi.py <id>`. **Ora tutti i gruppi sono fatti e tutte le viste sono accese: un pezzo nuovo va vestito da chi lo crea**, altrimenti `test_materiali.py` e `solo_materiali.gd` non passano. Bastano una riga in `PEZZI` di `libreria_materiali.gd` con le ricette pronte (`PLASTICA_ANTRACITE`, `ZINCO`, `DENTRO_ZINCO`, `STOFFA`, `FELTRO`, `NASTRO_CINTURA`, `SCOCCA`, `NASTRO`...) e `strumenti/campi.py <id>`; lamiere e plastiche sottili vanno prima in `GUSCI`.

## Modelli da rivedere (non toccati qui)

- `passaruota_post`: e' una calotta aperta, senza raccordo col pianale e con la fiancata.
- `longherone_ant`: due scatole appoggiate su un trave, senza flange ne' punti di saldatura.
- `ossatura_parafango` e `longherone_ant`: scatole chiuse senza flange, si vede con la luce vera.
- `specchio_est`: un parallelepipedo, l'auto vera ha il guscio tondo.
- `scheggia` del parabrezza: 4 mm, nella vista del pezzo non si nota.
- `pannello_forato` del carrello: e' una lastra senza fori.
