# Cavi: caduta di tensione, taglio e giunta

Pagina **Cavi** della Diagnosi, anche in carriera.

![La giunta](img/cavi_giunta.jpg)
![Il collaudo](img/cavi_collaudo.jpg)

## Che cosa si fa

1. **Misurare la caduta.** I fili hanno una resistenza vera (lunghezza x ohm al metro). Col circuito in funzione e i puntali ai due capi si legge quanto si mangiano. "Misura la caduta" apre il multimetro sul circuito giusto e segna i due punti.
2. **Tagliare e giuntare.** Dieci fasi: batteria, taglio, filo nuovo, guaina, spelatura, giunto, trazione, calore, fissaggio, collaudo. Ogni scorciatoia ha il suo effetto: rame verde, sezione sbagliata, sede della pinza sbagliata, guaina dimenticata, stagno in un soffietto.
3. **Filo nuovo da capo a capo**, al posto del solo tratto.
4. **Ponte 10 A** nel multimetro: un filo volante col suo fusibile tra i due puntali. Prova se un pezzo lavora scavalcando un filo o un comando.

In carriera un filo rifatto bene va dritto al collaudo: niente cablaggio da ordinare, sul conto solo il materiale.

## Come e' fatto

- `game/dati/cavi.json`: dieci fili, limiti, sezioni, giunti, fonti. I fili `W..` sono elementi dello schema: il loro `r` deve essere lunghezza x `mohm_m` (lo controlla `solo_cavi.gd`).
- `game/script/cavi/ripara_filo.gd`: i conti. `banco_cavi.gd`: la pagina. `scena_cavo.gd`: il filo in 3D.
- `DiagnosiAuto.riparati`: ohm dei fili tagliati o rifatti, li legge anche il multimetro.
- Attrezzi: `blender/attrezzi_cavi.py`.
- Un filo nuovo: elemento `filo` nello schema, voce in `cavi.json`, e se si guasta anche in `diagnosi.json`.

## Da dove vengono i numeri

- **Con fonte**: ohm al metro (ISO 6722), limiti di caduta (ALLDATA, indicativi), colori dei giunti e spelatura minima 7,5 mm (DSG-Canusa), ordine delle operazioni (manuali Tesla di riparazione cablaggi).
- **Dal modello 3D**: lunghezze.
- **Stimati**: sezioni, colori (tranne quello della pompa, schema Fiat), ohm delle giunte sbagliate, quanto corre l'ossido, secondi di aria calda, minuti, euro.

## Non simulato

Fili dell'airbag (non si giuntano), cavi grossi della batteria (si cambiano interi), spine e terminali da rifare.
