# Radio, altoparlanti e antenna (E3510)

Gruppo **Radio**; viste **Insieme > Plancia** (radio), **Porte** (altoparlanti), **Interni** (antenna), **Elettrico** (circuito 20), **Schema** (tavola "Radio"), **Diagnosi**. 6 schede nuove: `autoradio`, `altoparlante` (4), `vite_altoparlante` (12), `antenna`, `dado_antenna`, `cavo_antenna`.

![Radio](../img/plancia_radio.png)
![Altoparlanti](../img/porte_altoparlanti.png)
![Altoparlante](../img/altoparlante.png)
![Antenna](../img/antenna.png)
![Schema](../img/schema_radio.png)

## Dalle fonti (manuale Fiat)

- **Circuito** E3510: memoria da **F39** (lo stesso della presa di diagnosi), consenso da **F35** sotto chiave, massa **C20**. Altoparlanti **P35**, **P36** davanti e **P40**, **P41** dietro, coi fili che passano dai connettori delle porte.
- **Radio** (5570T80): due chiavi a U, poi le spine e l'antenna. Nessuna vite.
- **Altoparlanti** (5570T91, 5570T93): pannello via, spina, fermaglio del filo, tre viti.
- **Antenna** (5570T26, 5570T20): stelo che si svita a mano; base con dado da sotto il tetto, amplificatore **P25**, solo col cielo abbassato.
- **Misura della radio**: 182 x 53, norma ISO 7736.

## Guasti

| Guasto | Come si riconosce |
|---|---|
| Altoparlante P36 | Uno solo muto, prima gracchiava |
| Filo nel soffietto di guida | Uno solo muto, nato aprendo la porta |
| F35 | Radio spenta, ma lo strumento va: F39 è buono |
| Finale della radio | Si accende, tutti e quattro muti |
| Antenna ossidata | Poche stazioni, i CD vanno bene |

Prove nuove: "Accendi la radio" e "Prova la ricezione".

## Ipotesi, da verificare sull'auto

- **La radio è di tipo universale a un posto**, perché la sede del vano è quella. Quella di serie Fiat è un pezzo unico con la mostrina grande.
- Diametro 165 degli altoparlanti, posizione, viti; nel disegno Fiat sono a croce davanti ed esagonali dietro.
- Se dietro gli altoparlanti ci sono: il manuale parla di porte o fianchetti.
- Lunghezza e inclinazione dell'antenna, percorso del cavo (qui scende nel montante destro).
- Nello schema gli altoparlanti ricevono corrente continua e hanno un filo a massa, solo per poterli misurare.
- **Non modellati**: tweeter, subwoofer, caricatore CD, comandi al volante (impianto Hi-Fi).

## Come è fatto

- Posizioni: `ALTOPARLANTE` in `blender/porte.py`; `Z_AUTORADIO`, `ANTENNA_Z` e porte `M94`, `M94 C`, `P25` in `blender/elettrico.py`.
- I fili della radio sono un ramo di `cablaggio_porte`; quelli nelle porte un ramo di `cablaggio_porta_ant` e `_post`.
- Cambiati per far posto: tre dadi in ogni porta, griglia nei pannelli, foro nel tetto. **La tasca dei pannelli è più corta**, comincia dopo l'altoparlante.

## Fonti

- https://4cardata.info/elearn/169/2/2009000/2000901/2001393/169002545 (schema), 169002534 (funzionamento), 169002523 (descrizione)
- https://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753002, 2753003, 2753004, 2752999, 2752998 (smontaggio)
- https://en.wikipedia.org/wiki/ISO_7736
