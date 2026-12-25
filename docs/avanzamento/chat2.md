# Chat 2: grafica realistica

| Gruppo | Stato |
|---|---|
| 9, scocca e cellula | Fatto: 18 pezzi. Le viste "Scocca" e "Cellula" si accendono quando sono vestiti anche i vicini (gruppi 7, 10, 11) |
| 10, carrozzeria, porte e vetri | Fatto: 68 pezzi, vista "Carrozz." accesa. "Porte" aspetta i vicini dei gruppi 7 e 11 |
| 12, attrezzi | Fatto: 151 oggetti, anche in mano nella modalita' Lavora. Pulsanti "Nuovi" e "Usati" nella cassetta |
| 7, benzina e scarico | Pronto sul ramo `chat2-grafica`: va su main quando la chat 4 ha messo la flangia di scarico |
| 11, plancia e interni | Aspetta "PLANCIA PRONTA" della chat 4 |
| Pezzi nuovi della chat 1 | Alla fine |

**Per la chat che tocca gli attrezzi**: un attrezzo nuovo usa i colori gia' presenti in `attrezzi.glb`; poi `strumenti/campi.py attrezzi`.

**Per le altre chat**: chi cambia la forma di un pezzo gia' vestito rilancia `strumenti/campi.py <id>`. Un pezzo nuovo va lasciato coi materiali vecchi: lo veste questa chat.

## Modelli da rivedere (non toccati qui)

- `passaruota_post`: e' una calotta aperta, senza raccordo col pianale e con la fiancata.
- `longherone_ant`: due scatole appoggiate su un trave, senza flange ne' punti di saldatura.
- `ossatura_parafango` e `longherone_ant`: scatole chiuse senza flange, si vede con la luce vera.
- `specchio_est`: un parallelepipedo, l'auto vera ha il guscio tondo.
- `scheggia` del parabrezza: 4 mm, nella vista del pezzo non si nota.
- `pannello_forato` del carrello: e' una lastra senza fori.
