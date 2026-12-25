# Luci interne, contatti delle porte, tappeto

Gruppo **Interni**; viste **Insieme > Interni**, **Elettrico** (circuito 17), **Schema** (tavola "Luci interne"), **Diagnosi**. 3 schede nuove: `plafoniera_ant` (G10), `plafoniera_bagagliaio` (G40), `tappeto_pavimento`.

![Plafoniera](../img/plafoniera.png)
![Luce del bagagliaio](../img/luce_bagagliaio.png)
![Tappeto sull'auto](../img/tappeto.png)
![Tappeto](../img/tappeto_pezzo.png)
![Cavi](../img/elettrico_luci_interne.png)
![Schema](../img/schema_luci_interne.png)
![Diagnosi](../img/diagnosi_luci_interne.png)

## Dalle fonti

- **Contatti delle porte** (E2510, versione con chiusura centralizzata): sono dentro le serrature. Davanti a sinistra H23, davanti a destra H21, dietro a sinistra G15, dietro a destra G4. Massa C20, solo quella dietro a sinistra C30.
- **Plafoniera G10**: uscita F10 del body computer. Lente a tre posizioni: automatica, spenta, accesa. Porta aperta: 3 minuti al massimo, ripartono a ogni porta. Chiave tolta: 10 secondi. Si accende anche se scatta l'interruttore inerziale.
- **Bagagliaio G40**: uscita G18, si accende col portellone aperto (G13). Il libretto dice "dove prevista".
- **Lampade** (libretto): plafoniera C5W, bagagliaio W5W. Si tolgono facendo leva con un cacciavite piatto.
- **I33** e' "sulla maniglia esterna del portellone": conferma la correzione fatta sul portellone.
- **Terzo stop** (libretto): due viti, il connettore, una molletta, lampada a pressione. Nel modello mancavano le viti: aggiunte due M6.
- **Dorso** (7040L20): tre dadi sotto due coperchietti, presa accendisigari P50 (ora c'è: `accendisigari.md`). Il mobiletto del modello non ha ancora i dadi.
- **Tappeto**: nessuna procedura letta e nessuna misura.

## Guasti

| Guasto | Come si riconosce |
|---|---|
| Lampada della plafoniera | Non va nemmeno su "sempre accesa", radio buona |
| Lente incollata | Accesa sempre, anche su spenta; spia delle porte spenta |
| Contatto dietro a sinistra incollato | Accesa a porte chiuse, ma su spenta si spegne; spia accesa |
| Contatto dietro a destra che non chiude | Solo quella porta non accende |
| Lampada del bagagliaio | Buio, ma la spia dice portellone aperto |
| Paratia bucata | Tappeto bagnato in alto, acqua pulita |
| Pianale bucato | Tappeto bagnato in basso, lamiera ruggine |

Il radiatore del riscaldamento che perde ora si vede anche dal tappeto: acqua unta e dolce. Due prove nuove: "Apri una porta alla volta" e "Alza il tappeto". F39 bruciato spegne anche "sempre accesa".

## Ipotesi, da verificare sull'auto

- Misure e posto delle due luci (bagagliaio: fianco sinistro), massa della plafoniera (qui C20), alimentazione di "sempre accesa" da F39 (e' cosi' nella versione senza chiusura centralizzata).
- Percorso del filo della plafoniera: tra cielo e tetto, sopra la porta, montante sinistro. La centina del tetto ha un'apertura per farlo passare.
- Forma, spessore e aperture del tappeto; un pezzo solo solo davanti.
- I tempi di spegnimento non sono simulati: nello schema la luce resta accesa per poterla misurare.

## Come e' fatto

- `G10` e `G40` in `blender/elettrico.py`: terne delle due luci, usate da pezzi, lampade e spine.
- `GUIDE` in `strumenti/percorsi_elettrici.py`: primo tratto obbligato di un ramo, dove la griglia da 10 mm non basta. `RISERVATE` ora vieta ai cavi l'aria dell'abitacolo.
- Il tappeto fa un dosso sopra i fasci leggendo `percorsi_elettrici.json`: **ristesi i cavi, rigenerare `tappeto_pavimento`**.
- `uno` in un elemento `pilotato` dello schema: basta una delle condizioni (`se`: servono tutte).
- C5W e W5W stanno in piu' gruppi: nei nomi delle sedi c'e' il posto (`lampada_c5w plafoniera`).

## Non modellati

Soglie, tappeto e rivestimenti del bagagliaio, feltro, alette, maniglie, specchietto interno, luce del cassetto.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001393/2753514 (E2510 con chiusura centralizzata), 2753513 (senza), 2751453 (tempi), 2751455 (posizioni)
- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753217 (dorso)
- Non lette, stesso indirizzo: 2753200 (luci interne), 2753204 (cielo), 2753215 (rivestimento del pavimento), 2753194 (bagagliaio)
- Libretto Fiat 603.81.222 (luglio 2007); plafoniera OEM 735451740: https://www.ebay.it/itm/283146604284
