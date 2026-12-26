# Rivestimenti, cinture dietro, soglie, alette, maniglie, specchietto

Gruppi **Interni** e **Rivestim.**; vista **Insieme > Interni**, 58 passi. 16 schede nuove, 53 pezzi montati.

![Tutto montato](../img/interni_rivestimenti.png)
![Fianco del bagagliaio e cintura](../img/interni_quarto.png)
![Soglia](../img/interni_soglie.png)
![Tetto](../img/interni_tetto.png)

## Dalle fonti (manuale Fiat, coi disegni)

| Pezzo | Cosa dice |
|---|---|
| Cintura dietro (7065B10) | arrotolatore **M10x1,25 a 40 Nm** dietro il rivestimento del finestrino; attacco basso **M8 a 20 Nm** sotto un tappo |
| Fibbie dietro (7065B14) | **M10x1,25 a 40 Nm**, sotto la seduta |
| Soglia (7040L40) e raccordo (7040L42) | prima il raccordo ai piedi (una vite, un bottone), poi la soglia (una vite, un perno, agganci) |
| Montante centrale (7040H36, H38) | in basso una vite e due bottoni, poi si toglie la parte alta |
| Montante davanti (7040H30) | a clip, con le precauzioni dell'airbag |
| Pannello di fianco (7040H50), finestrino (7040H66), bagagliaio (7040B06) | in quest'ordine, dopo mensola, tappeto e seduta |
| Aletta (7065C34) | una vite nel perno, una nel gancio |
| Maniglia (7065C30) | due viti sotto i tappi |
| Specchietto (7065C68, C69) | si sfila in SU dalla piastrina; piastrina incollata a 40-50 gradi, 24 ore di attesa |

La cintura centrale (7065B18) ha un arrotolatore suo: dipende dall'omologazione a 4 o 5 posti, non modellata.

## Ipotesi, da verificare sull'auto

- Tutte le misure e i posti: online c'è solo la forma nei disegni. Viti dei rivestimenti: M5 per ipotesi.
- Quante maniglie (qui tre: passeggero e due dietro).
- Il pannello di fianco vero arriva fino al sottoporta della porta dietro: qui si ferma accanto allo schienale.
- La cornice del finestrino vero è chiusa anche in alto: qui è aperta, per far passare il cielo.
- L'attacco basso della cintura vera passa DENTRO il pannello, col tappo: qui sta subito sotto.
- Bottoni, clip e tappo: solo nei testi.

## Guasti

Prove nuove: "Prova le quattro cinture" e "Premi le plastiche in marcia". Quattro guasti: nastro dietro tagliato, fibbia che non tiene, appoggio della mensola rotto (sembra una sospensione), clip del montante.

## Come è fatto

- Contorni, viti e profondità in `blender/rivestimenti.py`; `conchiglia` fa il guscio di plastica che segue la fiancata, `pozzetto` l'incavo della vite.
- Dadi nuovi in `fiancata`, `tetto`, `sottoporta`, `pianale`; fori nel `cielo_tetto`.
- **Cavi ristesi**: i fili delle porte dietro passano sotto le soglie, quello del portellone scende dietro i rivestimenti (`GUIDE` in `percorsi_elettrici.py`). I tre cablaggi dell'abitacolo vanno stesi in quest'ordine: `cablaggio_frecce`, `cablaggio_posteriore`, `cablaggio_porte`. Il foro nella paratia di `cablaggio_frecce` si è spostato (`FORI_PARATIA`).
- Nelle prove di smontaggio il nastro delle cinture non conta: è morbido, si scosta con la mano.

## Fonti

https://4cardata.info/elearn/169/2/2009000/2000901/2001394/ più il numero: 2753207-2753212, 2753195, 2753196, 2753218, 2753219, 2753317, 2753318, 169001918, 2753321, 2753323, 2753324, 2753325
