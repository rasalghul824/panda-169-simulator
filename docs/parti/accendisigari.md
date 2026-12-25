# Presa accendisigari (P50)

Gruppo **Interni**; viste **Insieme > Interni**, **Elettrico** (circuito 18), **Schema** (tavola "Accendisigari"), **Diagnosi**. 3 schede nuove: `mostrina_tunnel`, `presa_accendisigari`, `accendisigari`.

![Presa](../img/presa_accendisigari.png)
![Sul mobiletto](../img/interni_presa.png)
![Cavi](../img/elettrico_accendisigari.png)
![Schema](../img/schema_accendisigari.png)
![Diagnosi](../img/diagnosi_accendisigari.png)

## Dalle fonti

- **Circuito** (disegno Fiat E3070): batteria, relè **T08**, fusibile **F44 da 20 A** (piedini 5 e 15 della centralina), piedino 2 della presa. Massa **C20** al piedino 3. Luce al piedino 1 dall'uscita **E7** del body computer, con le posizioni.
- **Ventola interna** (disegno Fiat E6010): T08 sta **prima** di F08, e dallo stesso nodo parte la presa. Nello schema del gioco erano invertiti: corretto. Ora T08 rotto ferma ventola e presa insieme, F08 o F44 bruciato una sola delle due.
- **Smontaggio** (7040L20): la mostrina viene su con la presa, poi si stacca la spina. Senza viti.
- **Codici** (guida di fiatforum.com): presa 735383175, mostrina 735441990. La stessa guida chiama **F85** il fusibile: numerazione dal 2007.
- **Diametri**: norma SAE J563, misura A.

## Guasti

| Guasto | Come si riconosce |
|---|---|
| Moneta nella presa | F44 salta girando la chiave, la ventola va |
| Spirale dell'accendisigari | C'è tensione, il pomello resta freddo |
| Lampadina dell'anello | Tutto va, anello spento con le posizioni |

Prova nuova: "Prova la presa accendisigari". La usano anche T08 e la massa C20.

## Ipotesi, da verificare sull'auto

- Se l'auto ha l'accendisigari o solo la presa col tappo: secondo un utente di fiatforum.com nel catalogo 2010 l'accendisigari vero era solo sulla 100 HP.
- Tutte le misure tranne i due diametri; potenza della spirale (120 W) e della luce (1,2 W).
- Nel disegno Fiat il rivestimento del tunnel è un pezzo lungo, col freno a mano in mezzo e i portabicchieri dietro, fermato da tre dadi. Nel modello la torretta della leva arriva fino al freno a mano: vaschetta e presa stanno davanti alla torretta, sotto la consolle.

## Come è fatto

- `P50` in `blender/elettrico.py` parte dalle misure in `blender/mobiletto_comune.py`: **spostando il mobiletto la presa lo segue**. Poi rilanciare `elettrico.py`, `interni.py`, i tre pezzi e `percorsi_elettrici.py cablaggio_porte`.
- Il filo sta in `cablaggio_porte`, che ha già la massa C20.
- Presa e accendisigari hanno i materiali realistici, perché si vedono in "Elettrico". La mostrina no: è del gruppo 11.

## Fonti

- https://4cardata.info/elearn/169/2/2009000/2000901/2001393/2751499 (schema E3070), 2753525 (funzionamento), 2751595 (schema E6010)
- https://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753217 (smontaggio)
- https://www.fiatforum.com/guides/how-to-install-an-original-12v-power-socket-in-a-fiat-panda.822/?full=1
- https://wikipedia.com/wiki/Car_lighter
