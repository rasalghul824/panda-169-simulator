# Chat 2: grafica realistica

| Gruppo | Stato |
|---|---|
| 9, scocca e cellula | Fatto: 18 pezzi. Le viste "Scocca" e "Cellula" si accendono quando sono vestiti anche i vicini (gruppi 7, 10, 11) |
| 10, carrozzeria, porte e vetri | In corso |
| 12, attrezzi | Da fare |
| 7, benzina e scarico | Aspetta la flangia di scarico della chat 4 |
| 11, plancia e interni | Aspetta "PLANCIA PRONTA" della chat 4 |
| Pezzi nuovi della chat 1 | Alla fine |

**Per le altre chat**: chi cambia la forma di un pezzo gia' vestito rilancia `strumenti/campi.py <id>`. Un pezzo nuovo va lasciato coi materiali vecchi: lo veste questa chat.

## Modelli da rivedere (non toccati qui)

- `passaruota_post`: e' una calotta aperta, senza raccordo col pianale e con la fiancata.
- `longherone_ant`: due scatole appoggiate su un trave, senza flange ne' punti di saldatura.
