# Scocca dell'abitacolo

Gruppo **Cellula**; vista **Insieme > Cellula**: 7 schede, 10 pezzi montati, 14 passi.

![Scocca](../img/cellula_auto.png)
![Aperta come un disegno esploso](../img/cellula_esplosa.png)

| Pezzo | Quantita' | Note |
|---|---|---|
| Paratia | 1 | Tredici passaggi e la presa d'aria, nei punti dei pezzi gia' montati |
| Dorso del pianale | 1 | Sotto la leva del cambio |
| Sottoporta | 2 | Scatolati, con fori di scolo |
| Fiancata | 2 | Montanti, giro porte, parafango dietro. Destra e sinistra diverse: vano della benzina |
| Tetto | 1 | Pelle e tre centine |
| Passaruota posteriore | 2 | Calotta con il foro per i fili del fanale |
| Coda | 1 | Piano del bagagliaio, parete, dadi del paraurti |

**E' tutto saldato**: i passi la aprono solo per vederla.

Di catalogo c'e' solo l'altezza dell'auto. Spessori, sagome e centine sono **ipotesi**: 8 quote su 9 da verificare.

## Come e' fatta

- `blender/superfici.py`: fiancata (`pelle`), tetto, parabrezza, portellone e contorni delle aperture. Lo usano anche porte e interni: cambiando un numero vanno rigenerati **tutti e tre i gruppi**.
- `scatolato(superficie, contorno, profondita', spessore, gradini, fori, stretto)`: lamiera chiusa e vuota. Le profondita' sono di lato, non perpendicolari: cosi' le facce non si incrociano mai.
- La paratia sta tra z 310,1 e 311,7: servofreno e pedaliera lasciano 2 mm.
- Il foro nel passaruota segue `percorsi_elettrici.json` (`blender/cablaggi.py`): se si ristendono i cavi rigenerare `passaruota_post`. Oggi il fascio gli passa dietro e il foro non serve.

## Non modellati

Gommini e antirumore della paratia, traverse sotto i sedili, rinforzi interni dei montanti, guarnizioni, sigillanti, rivestimento del bagagliaio.

## Da verificare sull'auto

- Dorso del pianale: c'e', e quanto e' alto?
- Vetrino dietro la porta posteriore: forma e versioni.
- Foto di fianco e di dietro, per rifare le superfici.
- `strumenti/percorsi_elettrici.py` non conosce ancora questo gruppo: i cavi di oggi non toccano niente, ma prima di ristenderli va aggiunto.
