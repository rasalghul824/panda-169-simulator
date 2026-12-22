# Tubo freno anteriore e raccordo

Tubo flessibile da 465 mm, OEM 51718921 (Ridex 83B0357, A.B.S. SL 5650, Bosch 1 987 476 079). Uguale a destra e a sinistra.
Schede: `tubo_freno_ant`, `raccordo_tubo_freno_ant`.

![Render](../img/tubo_freno_ant_render.png)
![Montato](../img/freno_ant_montato.png)
![Crepato](../img/tubo_freno_ant_gioco_crepato.png)

## Come si piega

`TuboFlessibile` (game/script) mette un osso ogni 5 mm e calcola una curva tra pinza, gommino e scocca. La lunghezza resta costante:
se la pinza si allontana troppo la `tensione` arriva a 1, cioe' il tubo tira.

## Verifica

- Lunghezza, chiavi, diametri e filetti misurati sul GLB. Massa 0,153 kg contro 0,13-0,15 di catalogo.
- Filetto maschio in presa nella pinza, raccordo in presa nella femmina, senza compenetrazioni.
- In tutta la sequenza: lunghezza entro 1 mm, mai teso (massimo 0,93), curva piu' stretta 37 mm, nessun contatto con freno, montante, ammortizzatore e ruota. Prima del montante la prova dei contatti era sempre positiva per un errore: vedi `montante_ant.md`.

## Da verificare

- Lunghezza: 465 mm per alcuni marchi, 440-442 per altri, con lo stesso codice OEM. Forse cambia il modo di misurare.
- Gommino ora sulla linguetta dell'ammortizzatore. **Attacco alla scocca ancora provvisorio**: si rifa' con la staffa.
- Coppia sulla pinza: 15 Nm e' solo un valore tipico dei raccordi M10x1, non un dato di questa auto.

## Lezioni apprese

- Il tubo limita gli spostamenti: pinza e supporto ora si spostano di 8 cm e restano legati, prima di 16 cm nel vuoto.
