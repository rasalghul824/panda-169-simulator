# Braccio, sfera, barra, biellette e telaietto

Passo 2b. Vista `braccio_anteriore` (18 passi). Posti: `game/dati/sospensione_ant.json`. Movimenti: `game/script/avantreno.gd`, rifatti in `tests/braccio.py`: **cambiarli insieme**.

## Da catalogo (nomi in `FONTI.md`)

- **Braccio** A 247 330 76 02 (sinistro 75 02): 386,4 mm, 476 x 433, M14x1,5, 3,625 kg, alluminio, con sfera e silent block. Il modello pesa 3,11 e misura 478 x 416.
- **Silent block davanti**: 57 x 68, foro 14. **Dietro**: foro 14, spessore 58, con staffa.
- **Bielletta** A 247 320 42 00: 339 mm, asta 10, M12x1,5, 0,503 kg. Uguale ai due lati. Il modello pesa 0,41.
- **Barra** A 247 320 05 11: 1080 x 320 x 60, 3,398 kg, un tubo. Gommini e staffe gia' sopra.
- **Telaietto** A 177 620 44 00: 16 kg, forma da due foto. Che sia quello della 177.010 e' da confermare.

## Le fonti non concordano, o non dicono

- "386,4" e "366,6": nessuno scrive che cosa misurano. Preso il primo come sfera - silent block davanti: cosi' torna l'ingombro.
- Cono della sfera: 13,7 / 15,2 / 21,7 / 26,4 secondo la marca. Presi 15,2 e 21,7 come capi del cono, 26,4 come esterno della bussola.
- Bielletta: 335, 339, 340 e 380. Sei marche dicono 339, tre 340.
- Diametro della barra: 22 misurato in scala su una foto. Il gommino da 22 di Delphi non elenca la W177: scartato.

## Stimato

Altezza e posto di sfera, silent block, telaietto e barra; passo tra i silent block (310, da foto); numero e posto delle viti della staffa (tre, da foto); teste e lunghezze delle viti; da che parte guardano i perni della bielletta; che la barra stia dietro coi bracci in avanti.

**Coppie: nessuna trovata per questa auto.** Il gioco usa 70 (sfera), 60 (bielletta), 120 e 80 (braccio) Nm, ordini di grandezza da altre Mercedes, e lo dice. Quasi sempre la casa vuole coppia piu' angolo: qui l'angolo non c'e'.

## Come si muove

- Il montante sta fermo, si muove l'auto. La sfera e' un punto fermo; il silent block davanti resta sempre a 386,4 mm.
- Da ruota appesa a terra il braccio gira di 9,9 gradi, la barra di 14,4 nei suoi gommini, e l'auto si inclina di 1,9 gradi rispetto al montante: **e' la variazione di campanatura che mancava**.
- Il `duomo_ant` non si inclina: quell'angolo lo prende la gomma del supporto, che nel modello e' rigida. Per questo tra longherone e duomo c'e' una fessura di 4 mm.
- La barra gira come se le due ruote salissero insieme: il rollio non c'e'.

## Perche' si stacca la sfera

Per sfilare la gamba il montante scende di 130 mm lungo lo stelo. Col braccio attaccato servirebbe un braccio di 456 mm invece di 386. Quindi si staccano bielletta e sfera, poi il braccio si spinge giu'. Viene dai conti del modello, non dal manuale: **da confermare**.

## Controllato sul modello

- Nessun contatto a ruota appesa, a terra e a 110 mm di corsa, da nuovo e da usato (a 110 solo da nuovo).
- Bielletta, braccio e gamba escono senza toccare niente. I perni escono dritti dai fori.
- Ruota sterzata di 36 gradi (stimato) e corsa 0-110: almeno 17 mm di aria. La bielletta e' provata solo a ruote dritte.
- Cono, bussola, dadi e viti: ognuno preme sul suo vicino.

## Semplificato o mancante

- `longherone_ant` e' inventato: collega telaietto e duomo fino al passo 15. Le viti tra telaietto e longherone non ci sono.
- Il telaietto nel modello e' pieno; quello vero e' di due lamiere. Mancano staffe del motore e scatola dello sterzo.
- La staffa del silent block dietro ha, nelle foto, anche una linguetta con un'asola: non fatta.
- L'altro lato dell'auto e' vuoto. Barra e telaietto non si smontano.
- Semiasse e mozzo: `mozzo_semiasse_ant.md`. Tirante dello sterzo: passo 5.
- Da quando c'e' la semiasse, al dado della sfera arriva solo la chiave combinata da 21, non la bussola.
- La cuffia della sfera gira a meta' strada tra braccio e perno: non si deforma. `soffietto.gd` non e' servito.

## Guasti

Sfera col gioco, silent block crepato, bielletta che batte. Esiti e sintomi sono casi tipici, non misure.

![Nuovo](../img/braccio_nuovo.jpg)
![Usato](../img/braccio_usato.jpg)
![Sfera staccata](../img/sfera_staccata.jpg)
![Il braccio](../img/braccio_pezzo.jpg)
![Silent block crepato](../img/silent_crepato.jpg)
![Telaietto](../img/telaietto.jpg)
