# Alimentazione benzina

Gruppo **Benzina**; vista **Insieme > Benzina**: 18 schede, 23 pezzi montati, 36 passi tra prove, smontaggio e rimontaggio, piu' un cursore che sono i litri nel serbatoio.

![Tutto insieme](../img/benzina_insieme.png)
![20 litri, in trasparenza](../img/benzina_dentro.png)
![Motore caldo: mandata e lavaggio del filtro](../img/benzina_moto.png)
![Motore spento al sole: i vapori vanno nei carboni](../img/benzina_vapori.png)
![Bocchettone, sfiato e pompa](../img/benzina_canister.png)
![Serbatoio calato](../img/benzina_calato.png)

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Serbatoio benzina | capacita 35, riserva 5 | 9 su 11 |
| Pompa benzina con indicatore | diametro flangia 135.2, altezza 245, pressione 3.5, portata 105, corrente 5.5 | 3 su 8 |
| Guarnizione della pompa | diametro interno 125, altezza 6 | 1 su 3 |
| Ghiera della pompa | diametro esterno 155, diametro interno 136 | 1 su 3 |
| Vite del serbatoio | nessuna | 6 su 6 |
| Bocchettone di rifornimento | nessuna | 6 su 6 |
| Tappo del serbatoio | diametro 70 | 1 su 2 |
| Manicotto del bocchettone | nessuna | 2 su 2 |
| Fascetta del manicotto | nessuna | 2 su 2 |
| Tubo di mandata | nessuna | 3 su 3 |
| Tubo di sfiato | nessuna | 3 su 3 |
| Filtro a carboni attivi | nessuna | 5 su 5 |
| Vite del filtro a carboni | nessuna | 6 su 6 |
| Tubo vapori dal serbatoio | nessuna | 3 su 3 |
| Tubo vapori verso il motore | nessuna | 3 su 3 |
| Elettrovalvola dei vapori | lunghezza 80, larghezza 50, altezza 50 | 1 su 4 |
| Tubetto della valvola vapori | nessuna | 3 su 3 |
| Interruttore inerziale | nessuna | 3 su 3 |

In tutto 61 quote da verificare.

## Versione scelta

1.2 60 CV a benzina, trazione anteriore, con impianto antievaporazione. Metano, GPL e 4x4 hanno serbatoio o bocchettone diversi.

## Come funziona nel modello

- **I litri sono veri**: il serbatoio e' una pila di contorni, il livello esce dal volume. 35 litri arrivano a 137 mm, 5 litri a 21 mm. Il volume occupato dalla pompa non e' tolto.
- Il galleggiante sta mezzo immerso e muove la lancetta. Sotto circa 4 litri e' gia' appoggiato: lo strumento non scende piu'.
- **Senza ritorno**: pompa, filtro e regolatore sono un pezzo solo nel serbatoio. Un tubo a 3,5 bar va alla rampa. La pressione resta a chiave tolta finche' non la si scarica.
- **Vapori, due momenti**: a motore spento vanno dal serbatoio ai carboni; a motore caldo l'elettrovalvola apre e l'aria li porta all'aspirazione.
- L'urto alza il pulsante dell'interruttore inerziale e ferma la pompa.
- Durante il pieno la benzina scende dal tubo grosso e l'aria risale da quello piccolo.

## Dalle fonti

- Libretto Fiat: 35 litri, spia a circa 5; interruttore inerziale sotto il sedile di guida; il soffio aprendo il tappo e' normale.
- Manuale Fiat (eLearn 169): sistema senza ritorno a 3,5 bar; per togliere il serbatoio si smontano prima ruota posteriore destra e filtro a carboni, poi manicotto e sfiato, chiusi da fascette. Ghiera con la chiave 1.870.736.000. **Letto dai brani della ricerca web: la pagina non si apre da qui.**
- Pompa: flangia 135,2, altezza 245, 3,5 bar, 105 l/h, 5,5 A massimi. Le misure vengono da piu' ricambi per la 169, non da uno solo.
- Guarnizione: 125 mm di interno, alta 6, OE 46523406. Ghiera: 155 di esterno, OE 46523405.
- Filtro a carboni: OE 46801183. Nessuna misura trovata.
- Elettrovalvola: 80 x 50 x 50, da un catalogo che dice "Panda" senza la serie.
- Sotto il sedile posteriore si arriva alla pompa senza togliere il serbatoio (forum inglese).
- 5-7 litri d'aria sopra il pieno e guai coi rabbocchi: un utente di forum.

## Coppie

| Vite | Valore | Da dove |
|---|---|---|
| Serbatoio | 35 Nm | 32-39 Nm sulla **500L**, da confermare |
| Ghiera della pompa | 60 Nm | 54-66 Nm sulla **500L**, da confermare |
| Filtro a carboni | 8 Nm | usuale per M6 |

## Scelte di modellazione

- `blender/alimentazione.py`: posizioni, contorni, percorsi. Scrive `game/dati/alimentazione.json`: **non modificarlo a mano**. Coordinate dell'auto.
- `tests/alimentazione.py` e `game/script/alimentazione.gd` fanno gli stessi conti: cambiarli insieme.
- L'altezza del corpo la decide la capacita' di catalogo; la cupola la decide la pompa, che e' alta 245 mm.
- **Incavo dietro per lo scarico** (`_incavo`): il tubo di `blender/scarico.py` passa sotto a y = -600 e risale sopra l'assale proprio li'. Restano almeno 12 mm: sull'auto vera c'e' anche un paracalore, qui non disegnato. Spostando lo scarico va spostato `INCAVO_Y`.
- Il gioco ridisegna la benzina a ogni livello, 0,3 mm staccata dalle pareti.
- `tubo_rapido` fa un tubo cavo coi due raccordi; la gola del raccordo prende il bordino dell'attacco.

## Pezzi di altri gruppi cambiati

| Pezzo | Prima | Ora | Perche' |
|---|---|---|---|
| Tubo freno posteriore destro | attraversava a z = 1770, dove c'e' il serbatoio | passa davanti al serbatoio (z = 1572) e poi di fianco | Il percorso era stimato |
| Rampa iniettori | piena, tubo senza bordino | cava, con attacco rapido | Per il tubo di mandata |
| Collettore di aspirazione | senza attacco | attacco da 8 mm sul polmone | Per i vapori |
| Tratto di scocca posteriore | liscio | due fori M6 | Reggono il filtro a carboni; a sinistra restano vuoti |

## Cosa provano i test

Solidi chiusi, 5, 20 e 35 litri misurati sul vuoto del modello, spazio per l'aria, spessore della parete, pompa che passa dal collo, galleggiante libero e mezzo immerso, filetto della ghiera in presa, bocchettone sempre in discesa, foro che lascia passare la pistola della benzina e non quella del gasolio, attacchi trattenuti e forati, **nessun contatto con tutta l'auto**, scarico compreso anche col motore che dondola (assale abbassato, sollevato e a terra), ruota libera, serbatoio che si cala dritto.

## Da verificare sull'auto

- **Forma e misure del serbatoio**: qui nascono da capacita', altezza della pompa e spazio libero. E' la prima cosa da guardare da sotto.
- Quante viti lo tengono, o se ha delle fasce.
- Percorso dei cavi del freno a mano: qui passano sotto il serbatoio e vanno spostati per calarlo, insieme allo scarico.
- Posizione dello sportello e percorso del bocchettone.
- Posizione del filtro a carboni e da che lato ha gli attacchi. Il forum lo mette nel passaruota posteriore su una Panda piu' recente, il manuale 169 lo fa togliere dopo la ruota destra.
- Se lo scarico passa davvero sotto il serbatoio o di fianco.
- Percorso dei tubi sotto il pianale; posizione dell'elettrovalvola e del suo attacco.
- Diametri degli attacchi: 8 mm e' la misura usuale.

## Non modellati

Coperchio sotto il sedile, paracalore tra scarico e serbatoio, riparo del passaruota, sportello, viti della bocca, pianale e dadi delle viti del serbatoio, mollette dei tubi, connettori elettrici, laccio del tappo, valvole dentro il tappo.

## Fonti

- https://aftersales.fiat.com/eLumData/IT/00/169_PANDA/00_169_PANDA_603.81.222_IT_01_07.07_L_LG/00_169_PANDA_603.81.222_IT_01_07.07_L_LG.pdf
- https://autopulsanti.com/prodotto/anello-e-guarnizione-pompa-serbatoio-carburante-con-codici-46523406-1531-38-per-alfa-romeo-fiat-citroen-e-peugeot/
- https://drricambi.it/shop/46523405-ghiera-serbatoio-carburante-fiat-500-mito-panda-punto-lancia-y-fiat-46523405-8597
- https://it.scribd.com/document/406201544/00-169-PANDA-603-81-058-IT-01-03-06-L-LG-pdf
- https://it.scribd.com/document/759061647/Fiat-500L
- https://www.auto-doc.it/pezzi-di-ricambio/tappo-serbatoio-74803/fiat/panda/panda-169/17628-1-2-169-axb11-169-axb1a
- https://www.auto-doc.it/pezzi-di-ricambio/valvola-ventilazione-sfiato-serbatoio-carburante-15015/fiat/panda
- https://www.autoparti.it/fiat/panda-169/18093/10817/pompa-carburante
- https://www.autoparti.it/fiat/panda-169/26621/10817/pompa-carburante
- https://www.fiatforum.com/threads/fuel-leak-from-rear-arch-from-this-black-box.497361/
- https://www.topautoricambi.it/pezzi-di-ricambio/pompa-carburante/10817/fiat-panda-169/17628-1-2-169-axb11-169-axb1a
- https://www.fiatforum.com/threads/fuel-filter.441770/
