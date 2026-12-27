# Grafica realistica

Stato: tutti i gruppi fatti il 26 dicembre 2026. I pezzi nuovi si vestono subito, con le stesse regole.

## Gruppi

| N. | Gruppo | Pezzi | Viste da accendere | Che cosa serve di nuovo | Stato |
|---|---|---|---|---|---|
| 1 | Avantreno (ruota, freno, sospensione, semiasse) | 48 | Davanti, Al banco | pezzi che si piegano, scocca grigia | **Fatto** |
| 2 | Freno e assale posteriori | 28 | Freno dietro, Assale dietro | quasi niente: stessi materiali | **Fatto** |
| 3 | Sterzo, impianto freni, freno a mano | 24 | Sterzo, Freni | pelle e gomma del volante, liquido, plastica trasparente | **Fatto** |
| 4 | Motore | 65 | Motore | olio, incrostazioni, ceramica, rame; cilindri in trasparenza | **Fatto** |
| 5 | Frizione, cambio e comandi | 65 | Cambio, Comandi | denti temprati, bronzo, velo d'olio | **Fatto** |
| 6 | Raffreddamento, aria e riscaldamento | 42 | Raffredd., Aria | alette, plastica nera goffrata, carta, liquido | **Fatto** |
| 7 | Benzina e scarico | 30 | Benzina, Scarico | ruggine a caldo, lamiera alluminata, benzina | **Fatto** |
| 8 | Impianto elettrico | 46 | Elettrico | plastica colorata, rame, vetro dei fari, guaine | **Fatto** |
| 9 | Scocca e cellula | 18 | Scocca, Cellula | vernice dell'auto, sigillante, antirombo | **Fatto** |
| 10 | Carrozzeria, porte e vetri | 68 | Carrozz., Porte, Portell. | vernice metallizzata, vetro, specchio | **Fatto**; colore da confermare con le foto |
| 11 | Plancia e interni | 30 | Plancia, Interni | plastica goffrata, tessuto, feltro | **Fatto** |
| 12 | Attrezzi e cassetta (`attrezzi.glb`) | 145 | Attrezzi, Lavora | cromo-vanadio, acciaio brunito, impugnature. Non sono in `dati/parti`: ricette in `ATTREZZI`, per colore | **Fatto** |
| 13 | Climatizzatore | 42 | Clima | alluminio, gomma, anelli verdi, vernice della stazione | **Fatto** |

Alla fine: giro di controllo su tutte le viste e prova di fluidita' sul dispositivo dell'utente. `Schema` e `Diagnosi` sono fogli, non hanno pezzi 3D.
Elenco dei pezzi che mancano: `python3 strumenti/grafica_mancante.py 2`.

![Gruppo 1](img/realistica_gruppo1.jpg)
![Gruppo 2](img/realistica_gruppo2.jpg)
![Gruppo 3](img/realistica_gruppo3.jpg)
![Gruppo 4, a sinistra da nuovo, a destra da usato](img/realistica_gruppo4.jpg)
![Gruppo 5, a sinistra da nuovo, a destra da usato](img/realistica_gruppo5.jpg)
![Gruppo 6: nuovo, usato, in trasparenza](img/realistica_gruppo6.jpg)
![Gruppo 7: scarico nuovo e usato, serbatoio in trasparenza, silenziatore, collare arrugginito](img/realistica_gruppo7.jpg)
![Gruppo 8: vano motore, circuiti, faro nuovo e opaco](img/realistica_gruppo8.jpg)
![Gruppo 9: fiancata nuova e arrugginita, pianale e paratia marci, supporto della batteria](img/realistica_gruppo9.jpg)
![Gruppo 10: muso nuovo, usato e a cofano aperto; porta marcia, tetto, parabrezza](img/realistica_gruppo10.jpg)
![Gruppo 11: plancia nuova, usata e in trasparenza, interni, sedile consumato](img/realistica_gruppo11.jpg)
![L'auto intera nuova e usata, la scocca marcia e aperta](img/realistica_auto.jpg)
![Gruppo 12: carrello, bussole usate, chiavi nuove, cricchetto al lavoro](img/realistica_gruppo12.jpg)

## Come e' fatta

- **Motore**: Forward+ su PC, `mobile` su telefono, `gl_compatibility` nel browser. Se manca Vulkan Godot passa da solo a OpenGL.
- **Officina** (`game/script/officina.gd`): foto HDRI per luce e riflessi, proiettata su una cupola; pavimento di cemento che sfuma nella foto; tre luci da lavoro con ombre morbide. Riflessi (SSR e sonda), occlusione (SSAO), luce indiretta (SSIL), antialiasing (TAA e MSAA 4x).
- **Luce indiretta**: rimbalzi calcolati sullo schermo piu' la foto. Non e' illuminazione globale completa: SDFGI ha celle troppo grandi per pezzi di pochi centimetri.
- **Materiali** (`game/script/libreria_materiali.gd`): `BASI` = materiali puliti, `PEZZI` = quale base usa ogni materiale di ogni GLB e quanto e' vecchio. Le texture sono una volta sola in `game/materiali/texture`, 2K, CC0, fonti in `game/materiali/FONTI.md`. I GLB non contengono nulla di nuovo.
- **Shader** (`game/materiali/shader/superficie.gdshaderinc`): proietta le texture in millimetri dai tre assi del pezzo (niente UV), poi aggiunge tornitura, solchi della pista, ruggine, grasso, polvere.
- **Campi** (`strumenti/campi.py`): un piccolo volume per pezzo dice dove sono angoli interni (sporco, ruggine) e spigoli (smussi). Va rifatto se cambia la forma.
- **Grafica leggera**: pulsante nel pannello, accanto ai fotogrammi al secondo. Una proiezione sola, niente SSAO/SSIL/SSR/TAA, una sola ombra, risoluzione 3D al 77%. La scelta resta salvata.

## Fare un gruppo

1. Mettere i suoi pezzi in `PEZZI` di `libreria_materiali.gd`, una riga per pezzo, con tutti i nomi dei materiali del GLB. Ricette pronte: `ZINCO`, `SCOCCA`, `V_GOMMA`, `V_VERNICE`, `V_FUSIONE`, `V_ACCIAIO`, `V_PLASTICA`. Un quarto elemento cambia una sola variante (`{"trasudante": {"grasso": 0.72}}`).
2. `python3 strumenti/campi.py <id> ...`: la finezza la sceglie da solo. Se avverte che il volume non torna (lamiere sottili) dare un passo piu' fine in `PEZZI` di `campi.py`.
3. Quando tutti i pezzi di una vista sono pronti, metterla in `VISTE`: si accende l'officina e il test controlla che niente resti coi materiali vecchi.
4. `pytest tests/test_materiali.py` e `solo_materiali.gd`.
5. Foto da nuovo e da usato, confrontate con foto vere.

- **Dove sta il pezzo decide come invecchia**: `V_DENTRO` abitacolo (polvere chiara, quasi niente ruggine), `V_VANO` vano motore (polvere e olio), `V_TAMBURO` dentro il tamburo (polvere nera), `V_ZINCO` e `V_VERNICE` sotto l'auto.
- **Plastica trasparente**: basta `"opaco": 0.3` nella ricetta. Usa lo shader `superficie_trasparente`.
- **Luce di spiegazione** (circuiti in pressione, gas, corrente): mai `material_override`, che nasconde il materiale vero. Usare `material_overlay` con un materiale che somma luce, come in `ImpiantoFreni`.
- Viste grandi: `allarga` in `_ambienta` (visore.gd) allontana le luci; `_suolo` mette il pavimento sotto le gomme. Le lastre di terra si chiamano `Terra` e spariscono da sole.
- Lamiere sottili: se compaiono strisce il campo e' troppo grosso, dare un passo a mano (`assale_post`). Tubi lunghissimi: `SENZA`.
- **Alette**: `"lamelle_mm": 1.25` disegna una lama ogni tanti mm lungo Y, buio in mezzo e qualcuna storta. Da lontano diventa grigio, senza sfarfallare.
- **Plastica nera delle scatole**: `GOFFRATA`, `V_GOFFRATA`, `V_GOFFRATA_DENTRO`. Manicotti: `V_MANICOTTO`, piu' `UNTO` se gonfi d'olio. Fascette: `INOX`.
- **Velo che deve dire qualcosa** (manicotto caldo o freddo): alzare `fondo` di `velo.gdshader`. Facce grandi e piane: abbassare `lucido`, o abbagliano.
- **Colori di spiegazione** (sportelli ocra): il pezzo resta del colore vero, il segno e' un `material_overlay` che c'e' solo in trasparenza.
- **Tanti materiali con lo stesso inizio** (`tratto_0`, `tratto_1`...): nella ricetta basta `"tratto"`. Vedi `ricetta`.
- **Ogni `material_overlay` passa da `LibreriaMateriali.strato`**, che lo gonfia di 0,3 mm: senza, in OpenGL il colore esce a macchie.
- **Vetri e lenti**: `VETRO`, `LENTE_ROSSA`, `AMBRA` e le versioni vecchie; parabole `PARABOLA`; ampolle bruciate `V_AMPOLLA`.
- **Colore dell'auto**: `VERNICE_AUTO`, un posto solo. E' da confermare con le foto, la usa gia' la maniglia del portellone.
- **Shader della carrozzeria** (`superficie_carrozzeria`): si sceglie da solo se la ricetta ha una delle voci in `CARROZZERIA`. `lacca` trasparente lucido, `scaglie` metallizzato, `sigillante` mastice negli angoli, `antirombo` sulle facce che guardano la strada, `schizzi` e `ruggine_bassa` fango e ruggine dal basso (`schizzi_da`, `schizzi_a`: mm lungo +X, il basso dell'auto), `uniforme` toglie le nuvole della texture, `ha_figura` usa il disegno del GLB (targhe).
- **Lamiere sottili e grandi**: il campo normale non le vede. Metterle in `GUSCI` di `campi.py`: il campo tiene il verso della piega, e le due facce si leggono dalla normale. Per i pannelli grandi alzare anche `chiazza_mm`.
- **Attrezzi**: ricette in `ATTREZZI` (per colore del GLB) e `ATTREZZI_DIVERSI` (inizio del nome piu' colore). Campi: `strumenti/campi.py attrezzi`, da rilanciare se cambia `attrezzi.glb`.
- **Pareti sottili**: niente `spigoli_lucidi`, il campo le crede tutte spigolo e il pezzo diventa argentato.
- **Vetro colorato nelle viste in trasparenza**: `Montaggio._vetro_colorato(chiave, colore, quanto, fondo)`.
- **Vernice lucida e lampade**: nei gruppi in `VERNICIATE` (visore.gd) le tre lampade non si specchiano, altrimenti lasciano un disco bianco: ci sono neon lunghi disegnati nel cielo (`pannelli` di `cielo.gdshader`) e la sonda si spegne, perche' copre il riflesso del trasparente. I pezzi singoli grandi allontanano le luci da soli.
- **Abitacolo**: `PLASTICA_NERA`, `PLASTICA_GRIGIA`, `PLASTICA_ANTRACITE`, `PLASTICA_CONDOTTO`, `STOFFA`, `ACCIAIO_BRUNO`; moquette e mensola con la base `feltro`, cinture e cielo con `tessuto`.
- **Un pezzo nuovo** va vestito subito: riga in `PEZZI`, `strumenti/campi.py <id>`, foto da nuovo e da usato. Il test non passa se resta coi materiali vecchi.
- Le varianti che non cominciano come in `FRESCHE` contano come vecchie.
- `Parte.separa` conserva l'etichetta `pezzo`, quindi anche i pezzi che si muovono a parti si vestono da soli.
- **Pezzi che si piegano** (ossa o forme chiave): `a_riposo` salva punto e normale di partenza in CUSTOM0 e CUSTOM1, cosi' la grana non scivola. E' automatico.

- **Dentro il motore** niente polvere di strada: `olio` (velo ambrato, il metallo resta metallo), `carbone` (incrostazione opaca), `calore` (tinte paglia, viola, blu). Ricette `V_OLIO`, `VITE_OLIO`; fuori `V_BLOCCO`, `V_GETTO`, `VITE_MOTORE`.
- **Pezzi grandi**: alzare `macchia_mm` (47 di base, circa 100), altrimenti le macchie si vedono ripetute.
- I ritocchi da usato NON si sommano a quelli da nuovo: se serve la stessa tinta va ripetuta.
- **Viste in trasparenza**: `velo.gdshader` (vetro che si legge sui bordi). La vista ha una funzione `rivestito()`, chiamata dopo `vesti`, che ricorda i materiali e li rimette quando si richiude: vedi `motore.gd`.
- Velare e ricordare i materiali e' compito di `Montaggio` (`_vela_mesh`, `_ricorda`): la vista dice solo quali mesh, e se contiene un altro gruppo chiama anche il suo `rivestito()`. Esempi: `motore.gd`, `cambio.gd`, `comandi.gd`.
- **Colori per spiegare** su un pezzo intero (guaine dei comandi): copiare il materiale realistico e cambiargli la `tinta`, come in `Comandi.rivestito`.
- **Cambio e frizione**: `V_CAMBIO` (olio chiaro, niente ruggine), `V_FRIZIONE` (polvere nera e asciutta), `DENTI` per gli ingranaggi.
- Nelle ricette un solo pezzo per riga: `campi.py` legge il nome a inizio riga.
- **Mesh rifatte a ogni fotogramma** (cinghia, diaframma): partire da `LibreriaMateriali.a_riposo`, usare `FORMATO_RIPOSO` e mettere il meta `riposo`.

## Banco e primi piani (26 dicembre 2026)

- **Banco** (`game/script/banco.gd`): i pezzi singoli fino a 62 cm stanno appoggiati su un banco di legno con due attrezzi. Il punto di appoggio si calcola dai vertici (`_sotto` in visore.gd). Prova: `solo_banco.gd`.
- **Luce da banco** (`Officina._da_banco`): meno luce diffusa dal cielo, lampade piu' forti e raccolte, quindi ombre vere. Solo in grafica alta.
- **Fuoco** (`Officina.metti_a_fuoco`): nitido il pezzo, morbido lo sfondo. Solo pezzi singoli e grafica alta.
- **Shader**: da vicino una seconda grana piu' fine; la ruggine forte ha scaglie con lo spessore (`_rialzo`); `colature` stira le macchie verso il basso, e se manca nella ricetta viene dalla ruggine.
- Da fare: ditate, segni di chiave sugli spigoli delle viti, forme vere dei getti (servono foto).

![Pinza sul banco](img/banco_pinza.jpg)

## Confronti

`docs/img/realistica_insieme.jpg`, `realistica_disco.jpg`, `realistica_pinza.jpg`, `realistica_schermo.jpg`.

## Che cosa resta poco realistico

- Pinza e supporto hanno spigoli raccordati e grana di fusione, ma la forma resta semplificata: mancano nervature, segni di stampo, molle antirumore. Servono foto del pezzo vero.
- Motore: getti semplificati (mancano nervature, bugne, scritte di fusione). Servono foto del motore vero.
- La ruggine e' solo colore e rilievo finto: non ci sono scaglie che cambiano il profilo.
- Il battistrada ha tasselli semplici, senza lamelle; la gomma non si schiaccia a terra.
- Le macchie sono calcolate, non dipinte: niente colature d'acqua o ditate in punti precisi.
- In OpenGL sfondo e ombre sono piu' duri che in Forward+.

## Foto della Panda che servono per la carrozzeria

Telefono in orizzontale, zoom 2x da 4-5 metri (il grandangolo deforma), luce uniforme, cielo coperto, auto pulita, su terreno piano.

1. Fianco destro intero, telefono all'altezza della maniglia, perpendicolare al centro dell'auto.
2. Fianco sinistro, uguale.
3. Davanti, centrata, all'altezza della targa. Targa coperta.
4. Dietro, uguale.
5. I quattro angoli a tre quarti.
6. Una serie di 40-60 foto girando attorno, un passo per volta, sovrapposte: servono a ricostruire le superfici in 3D.
7. Dall'alto, da un balcone o una scala, se si puo'.
8. Cofano aperto: vano motore intero e bordo del cofano.
9. Primi piani: faro, fanale, griglia, paraurti e viti sotto la griglia, specchio, maniglia, sportello benzina, base del parabrezza, passaruota.
10. Un metro o un foglio A4 appoggiato alla carrozzeria in almeno una foto per lato, per la scala.
11. Tre misure col metro: centro ruota-parafango, larghezza della porta davanti, altezza da terra della maniglia.
12. Con la ruota smontata, quando capita: pinza da davanti, da dietro e di lato.
