# Sospensione posteriore

Tredici pezzi, gruppo **Assale** nel gioco. Vista **Insieme > Assale dietro**: 24 passi, destra e sinistra, da auto a terra ad auto a terra.

![Assale con molla e ammortizzatore](../img/assale_montato.png)
![Assale abbassato: la molla e' libera](../img/assale_abbassato.png)

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Assale posteriore (metà destra) | carreggiata 1357, diametro occhio 53.5 | 15 su 17 |
| Boccola dell'assale | lunghezza 52, diametro esterno 53.5, diametro interno 12.2, diametro collare 59 | 2 su 6 |
| Staffa dell'assale | luce 52 | 4 su 5 |
| Molla posteriore | lunghezza libera 305, diametro filo 12, diametro esterno 120, spire 5.8, diametro esterno alto 120 | 6 su 11 |
| Appoggio in gomma della molla | diametro esterno 135, diametro interno 74 | 1 su 3 |
| Tampone di fine corsa posteriore | lunghezza 106, diametro alto 62, diametro basso 55, diametro foro 13 | 0 su 4 |
| Ammortizzatore posteriore | lunghezza estesa 381, lunghezza compressa 251, diametro corpo 38, diametro stelo 11 | 8 su 12 |
| Vite superiore dell'ammortizzatore | chiave 15 | 5 su 6 |
| Bullone inferiore dell'ammortizzatore | chiave 19 | 5 su 6 |
| Bullone della boccola | nessuna | 6 su 6 |
| Vite della staffa | nessuna | 6 su 6 |
| Dado M12 dell'assale | nessuna | 4 su 4 |
| Longherone (tratto di scocca) | nessuna | 3 su 3 |

## Come funziona

- Un solo assale lega le due ruote. La traversa a U si torce apposta: fa da barra stabilizzatrice.
- L'assale gira sulle due boccole davanti. La molla regge il peso, l'ammortizzatore frena i rimbalzi e limita la discesa.
- La molla non e' attorno all'ammortizzatore: per cambiarla non serve il compressore, basta abbassare l'assale.

## Scelte di modellazione

- La scocca resta ferma; `SospensionePosteriore.mobile` (assale, freno, ruota) gira attorno alle boccole. Stessi conti in `tests/sospensione_post.py`: cambiarli insieme.
- Origine: come il freno posteriore, ad **auto sollevata** (ammortizzatore tutto esteso, 381 mm).
- `FrenoPosteriore` e' montato sull'assale vero. Dal fuso e' sparito il braccio ipotizzato.
- `blender/assale.py` tiene i punti comuni ad assale, staffa e scocca. `Montaggio` (game/script) e' la base dei gruppi posteriori.
- Modellato mezzo assale: la traversa e' tagliata sulla mezzeria.
- L'anello della boccola gira con l'assale, il canotto no.

## Corsa

A terra la molla e' lunga 267 mm e spinge circa 1300 N (130 kg). Viene da rigidita' calcolata e peso stimato: l'assale sale di 4,1 gradi e l'ammortizzatore si accorcia a 352 mm. Da misurare sull'auto.

## Cosa provano i test

Solidi chiusi, quote, masse (molla 1,8 kg; mezzo assale 8,2 contro circa 8,8), nessun contatto col freno e con la ruota ad auto sollevata, a terra e ad assale abbassato, ammortizzatore che rientra fino a 251 mm, filetti in presa, ogni pezzo che esce nell'ordine del gioco.

**Limiti**: a terra molla e appoggi si compenetrano di 1-2 mm, perche' il piatto si inclina e la gomma e' rigida. L'uscita della molla, che va inclinata attorno al tampone, e' solo animata, non provata.

## Da verificare sull'auto

- Sagoma dell'assale, da foto in proporzione al tamburo: posizione di boccole, piatto e attacchi.
- Verso della boccola in pianta (25 gradi) e bullone basso, che qui entra dal lato interno.
- Coppie (manuale Fiat 2751330): ammortizzatore 70 Nm in alto e 65 in basso, assale M10 a 70 Nm, boccole M12 a 115 Nm.
- Lunghezza della molla: 299-308 mm secondo il marchio; 318 con filo da 13 e' la 4x4.
- Longherone arancione: tutto ipotizzato, tranne i punti di attacco.

## Fonti

- https://www.e-momo.it/assale-posteriore/43576-ponte-posteriore-fiat-panda-mk-169-2004-2012-43576.html
- https://club.auto-doc.it/manuals/come-cambiare-ammortizzatori-della-parte-posteriore-su-fiat-panda-169-guida-alla-sostituzione-10129
- https://vehicleaftermarket.skf.com/it/it/products/VKDS472003
- https://damoreautomoto.it/it/sospensioni-e-ruote/119043-BOCCOLA-ELASTICA-ASSALE-PONTE-FIAT-IDEA-350-PANDA-169-PUNTO-188-LANCIA-MUSA-350-YPSILON-843-POSTERIORE-2432.html
- https://www.auto-data.net/en/compare?carId1=6903
- https://www.espertoautoricambi.it/ricambi-online/culla-motore/fiat-panda/panda-169
- https://www.topautoricambi.it/pezzi-di-ricambio/sospensione/10213/fiat-panda-169
- https://www.auto-doc.it/pezzi-di-ricambio/sospensione-10213/fiat/panda/panda-169/504-1-2-169axf2a-169axf1a
- https://www.auto-doc.it/trw/8233405
- https://www.topautoricambi.it/pezzi-di-ricambio/piattello-reggimolla/15143/fiat-panda-169
- https://www.auto-doc.it/pezzi-di-ricambio/kit-parapolvere-ammortizzatore-e-tampone-ammortizzatore-10472/fiat/panda/panda-169/17627-1-1-169-axa1a
- https://www.autoparti.it/kit-parapolvere-ammortizzatore/fiat/panda-169
- https://www.auto-doc.it/pezzi-di-ricambio/ammortizzatore-10221/fiat/panda/panda-169/504-1-2-169axf2a-169axf1a
- https://www.espertoautoricambi.it/fiat-ricambi/panda-169/33070/10221/ammortizzatore
- https://www.auto-doc.it/monroe/7436612
