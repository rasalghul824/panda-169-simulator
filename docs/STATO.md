# Stato del progetto

Aggiornato: 27 dicembre 2026

## Climatizzatore

Fatto il 27 dicembre: 43 pezzi, compresi i fili in 3D, vista "Clima", stazione di ricarica usabile (Diagnosi, scheda "Gas clima"), 21 guasti e 16 prove, tavola dello schema, 14 lezioni. Guida: `docs/parti/clima.md`. Prove: `solo_clima.gd`, `tests/test_clima.py`, `tests/test_clima_gas.py`. E' la versione col clima: il resto del gioco resta quella senza. La convergenza non si fa: l'utente non la vuole.

## Impara: le procedure passo per passo

Fatto: 44 lezioni in tre modi (guarda, fallo tu, mettiti alla prova). Guida: `docs/IMPARA.md`. Prove: `solo_scuola.gd`. Nella vista Motore ora si scola l'olio e si cambia il filtro senza togliere la coppa.

Corretto il 26 dicembre: l'albero dello sterzo attraversava il servofreno. Il giunto alto del piantone sta 16 mm piu' in basso e l'albero passa a 5 mm dal guscio (quota stimata, `piantone_basso` in `game/dati/impianto.json`).

## Impara: come funziona, e diagnosi meccanica

Fatto il 26 dicembre: 14 temi di teoria con disegni che si muovono (`solo_teoria.gd`) e 12 lezioni di diagnosi meccanica (`solo_elettrica.gd`). Guida: `docs/IMPARA.md`.

## Casi difficili ed esame finale

Fatto il 27 dicembre: 7 coppie di guasti insieme, 7 guasti che vanno e vengono, due lezioni, esame finale con competenze. Guida: `docs/CASI.md`. Prove: `solo_casi.gd`, `solo_esame.gd`, `tests/test_casi.py`. Dal 27 dicembre arrivano anche coi clienti della carriera, che tornano se si e' riparato solo meta': `docs/GIOCO.md`, prove in `solo_gioco.gd`.

## Suoni dell'auto

Fatto il 26 dicembre: pagina "Ascolta" nella Diagnosi, 27 regole tra guasto e rumore, due lezioni e "Allena l'orecchio". Guida: `docs/SUONI.md`. Prove: `solo_suoni.gd`, `tests/test_suoni.py`. Il timbro e' ricostruito: da confrontare con l'auto vera.

## Freni davanti: ordine del manuale

Fatto il 26 dicembre: la pinza si stacca da sola col suo perno di guida e si appende alla molla, poi pastiglie, supporto, disco (manuale Fiat 2752712 e 2752713). La vista Davanti ha 52 passi. Per le sole pastiglie la pinza si puo' lasciare aperta sul perno. Attrezzo nuovo: inserto esagonale da 8 con attacco da 1/2, perche' il perno vuole 55 Nm. Corretto anche un difetto: nelle lezioni dell'avantreno la ruota tolta ricompariva davanti al freno.

![La pinza appesa](img/freno_pinza_appesa.jpg)

Da guardare sull'auto: testa del perno di guida (il manuale disegna un esagono esterno, il ricambio in foto ha quello incassato) e il suo filetto, M10 nella tabella e circa 12 mm nella foto.

## Cavi

Fatto: caduta di tensione su fili con resistenza vera, taglio e giunta in 3D, ponte volante, tre guasti sui fili, sei attrezzi da cavi. Guida: `docs/CAVI.md`. Prove: `solo_cavi.gd`. Da verificare sull'auto: sezioni e colori dei fili.

## Impara: diagnosi elettronica

Fatto: 23 lezioni guidate dallo schema, con multimetro e oscilloscopio, e per ognuna un guasto da trovare da soli. Guida: `docs/IMPARA.md`. Prove: `solo_elettrica.gd`. Le spine dei sensori sono disegnate coi piedini e i colori dello schema Fiat E5030. Guasto nuovo: la massa comune dei sensori (A54). Corretta la rete del motore: e' la B-CAN lenta.

Da verificare sull'auto: volt di alimentazione dei sensori (5 stimati), resistenza interna del circuito acqua (2200 ohm stimati), velocita' della rete, quale bobina e' la 1-4.

## Strumenti elettronici

Fatto: scanner, multimetro e oscilloscopio a due canali nella Diagnosi e nella carriera, con segnali calcolati dal guasto. Guida: `docs/STRUMENTI.md`. Prove: `solo_strumenti.gd`. Sei guasti elettronici nuovi e sette prove nuove: in tutto 162 guasti e 95 prove. Il calcolo del circuito e' 13 volte piu' veloce.

Attrezzi: rifatte tutte le forme che erano semplici. Quelli grossi (cric, cavalletti, gru, cric da cambi, estrattori, compressori, avvitatore, dime, cacciaspine, chiave per ghiera, vaschetta) stanno in `blender/attrezzi_grandi.py`; misure stimate.

## Grafica realistica: tutti i gruppi fatti

Dodici gruppi, uno per chat: tabella in `docs/GRAFICA.md`, regole in `CLAUDE.md`. **Fatti i gruppi da 1 a 12**: avantreno, freno e assale posteriori, sterzo e impianto freni, motore, frizione con cambio e comandi, raffreddamento con aria e riscaldamento, impianto elettrico, scocca e cellula, carrozzeria con porte e vetri, attrezzi, benzina e scarico, plancia e interni (viste "Davanti", "Al banco", "Freno dietro", "Assale dietro", "Sterzo", "Freni", "Motore", "Cambio", "Comandi", "Raffredd.", "Aria", "Elettrico", "Carrozz.", "Attrezzi", "Benzina", "Scarico", "Scocca", "Cellula", "Porte", "Plancia", "Interni"). Restano i pezzi nuovi, da vestire man mano (`docs/avanzamento/chat2.md`), e il colore vero dell'auto dalle foto. Ordine e pezzi mancanti: `python3 strumenti/grafica_mancante.py`.

## Decisioni prese

- Auto: Fiat Panda (169) 1.2 8v. Gioco autonomo in Godot, non una mod di Wrench o CMS.
- Si completa un gruppo alla volta, sempre giocabile.
- Primo gruppo: ruota e freno anteriore.

## Gruppo 1: ruota e freno anteriore

| Componente | Stato |
|---|---|
| Disco freno | Fatto, 6 quote da verificare |
| Pastiglie | Fatto, 9 quote da verificare |
| Pinza, pistoncino e perno di guida | Fatto (destra e sinistra), 23 quote da verificare |
| Supporto pinza, viti, perno inferiore e coppiglia | Fatto (destra e sinistra), 18 quote da verificare |
| Tubo flessibile e raccordo | Fatto, 9 quote da verificare |
| Mozzo, cuscinetto (ABS) e viti disco | Fatto, 13 quote da verificare |
| Bulloni ruota | Fatto, 1 quota da verificare |
| Cerchio e pneumatico | Fatto, 11 quote da verificare |
| Smontaggio completo del gruppo | Fatto: 52 passi tra smontaggio e rimontaggio, da auto a terra ad auto a terra, piu' 12 al banco per la molla |
| Lato sinistro | Fatto: pulsante "Lato sinistro" nel gioco |

## Gruppo 2: sospensione anteriore

| Componente | Stato |
|---|---|
| Montante e anello elastico | Fatto, 20 quote da verificare |
| Ammortizzatore, bulloni e dadi | Fatto, 21 quote da verificare |
| Molla, piattello, cuscinetto e supporto superiore, tampone, cuffia, dadi, scodellino, duomo | Fatto, 32 quote da verificare |
| Semiasse (destra 827 mm, sinistra 596) e dado da 32 | Fatto, 5 quote da verificare |
| Braccio con testa sferica, bulloni, tratto di culla | Fatto, 19 quote da verificare |
| Testina, dado e tirante dello sterzo | Fatto, 9 quote da verificare (il resto dello sterzo e' il gruppo 5) |
| Bielletta, dado e barra stabilizzatrice (meta') | Fatto, 3 quote da verificare |
| Sensore ABS e vite | Fatto, 9 quote da verificare |
| Auto a terra | Fatto: stelo, molla, cuffia, tubo freno e cavo seguono |
| Smontaggio del braccio dalla culla | Fatto: ultimi due passi della vista "Davanti" |
| Parapolvere del disco | **Non fatto di proposito**: vedi Questioni aperte |

L'avantreno e' completo.

## Gruppo 3: ruota e freno posteriore

| Componente | Stato |
|---|---|
| Tamburo e ganasce | Fatto, 11 quote da verificare |
| Cilindretto e viti | Fatto, 9 quote da verificare |
| Puntone, leva e cavo del freno a mano (estremita') | Fatto, 10 quote da verificare |
| Molle, fermi, piatto | Fatto, 17 quote da verificare |
| Mozzo, dado da 32, coperchietto, fuso | Fatto, 11 quote da verificare |
| Smontaggio completo | Fatto: 28 passi, destra e sinistra (vista "Freno dietro") |

Scheda unica: `docs/parti/tamburo_post.md`.

## Gruppo 4: sospensione posteriore

| Componente | Stato |
|---|---|
| Assale (meta'), boccola, staffa, scocca | Fatto, 24 quote da verificare |
| Molla, anello di gomma, tampone | Fatto, 7 quote da verificare |
| Ammortizzatore | Fatto, 6 quote da verificare |
| Viti, bulloni e dado | Fatto, 16 quote da verificare |
| Smontaggio completo | Fatto: 24 passi, destra e sinistra (vista "Assale dietro") |

Scheda unica: `docs/parti/assale_post.md`. Le quattro ruote sono complete.

## Gruppo 5: sterzo

| Componente | Stato |
|---|---|
| Scatola, viti, cuffie, traversa | Fatto, 15 quote da verificare |
| Albero con due cardani e bullone | Fatto, 10 quote da verificare |
| Piantone elettrico, volante e vite | Fatto, 15 quote da verificare |
| Vista "Sterzo" | Fatto: cursore del volante, 3 manovre e 20 passi |

Scheda unica: `docs/parti/sterzo.md`.

## Gruppo 6: impianto freni e freno a mano

| Componente | Stato |
|---|---|
| Pedale, servofreno con l'interno, tubo di depressione, pompa, serbatoio e dadi | Fatto, 30 quote da verificare |
| Gruppo ABS, tubi rigidi, flessibili posteriori | Fatto, 6 quote da verificare |
| Leva e cavi del freno a mano | Fatto, 8 quote da verificare |
| Spurgo | Fatto: una ruota alla volta, con bottiglia |
| Vista "Freni" | Fatto: tutta l'auto, anche il gruppo ABS, 31 passi |

Scheda unica: `docs/parti/impianto_freni.md`. Freni, sospensioni e sterzo sono completi, salvo i pezzi elencati in Questioni aperte.

## Gruppo 7: motore 1.2 8v

| Componente | Stato |
|---|---|
| Basamento e manovellismo | Fatto: 21 schede, 54 quote da verificare |
| Testata | Fatto: 14 schede, 44 quote da verificare |
| Distribuzione | Fatto: 13 schede, 33 quote da verificare |
| Accessori | Fatto: 17 schede, 28 quote da verificare. Due sonde lambda; fori filettati per i sensori |
| Passaggi dell'olio | Fatto: fori veri dalla pompa alle camme, percorso ipotizzato; passo "Segui l'olio" |
| Vista "Motore" | Fatto: gira davvero (cursore), trasparenza, 49 passi |

Scheda unica: `docs/parti/motore.md`. Versione: 188A4.000 dal motore 2533529 (valvole con gambo da 5, cinghia larga 22), senza clima.

## Gruppo 8: frizione e cambio

| Componente | Stato |
|---|---|
| Frizione: disco, spingidisco, reggispinta, leva | Fatto: 5 schede, 18 quote da verificare |
| Involucro, forcelle e comando | Fatto: 17 schede, 52 quote da verificare |
| Scatti (sfere, molle, tappi), sede del sensore di velocita', anelli delle semiassi | Fatto: 5 schede, 17 quote da verificare |
| Alberi, cinque marce, retro, sincronizzatori | Fatto: 20 schede, 59 quote da verificare |
| Rulli, molle e cursori dei sincronizzatori | Fatto: 3 schede, 2 guasti, si muovono innestando |
| Differenziale | Fatto: 8 schede, 20 quote da verificare |
| Vista "Cambio" | Fatto: frizione, marce e differenziale funzionano; 51 passi |

Scheda unica: `docs/parti/cambio.md`. Cambio C514, rapporti della 1.2 8v (finale 3,438), frizione da 180 mm a cavo.

## Gruppo 9: comandi del cambio

| Componente | Stato |
|---|---|
| Pedale, cavo e registro della frizione | Fatto: 3 schede |
| Leva, cavi e mollette delle marce | Fatto: 4 schede |
| Staffa, rinvio e viti sul cambio | Fatto: 3 schede (gruppo Cambio) |
| Vista "Comandi" | Fatto: pedale e leva muovono il cambio attraverso i cavi, registro; 29 passi |

Scheda unica: `docs/parti/comandi.md`. In tutto 43 quote da verificare.

## Gruppo 10: raffreddamento

| Componente | Stato |
|---|---|
| Radiatore, vite di spurgo, gommini | Fatto: 3 schede |
| Elettroventola e viti | Fatto: 2 schede |
| Manicotti, tubo di ferro, fascette | Fatto: 7 schede |
| Vaschetta attaccata al radiatore, tappo | Fatto: 2 schede |
| Vista "Raffredd." | Fatto: il cursore e' la temperatura e comanda termostato, ventola e livello; 28 passi |

Scheda unica: `docs/parti/raffreddamento.md`. In tutto 46 quote da verificare. Versione senza clima, vaschetta attaccata al radiatore.

## Gruppo 11: scarico

| Componente | Stato |
|---|---|
| Tubo centrale con flessibile, silenziatore | Fatto: 2 schede |
| Due collari, anello di tenuta, gommini, ganci, dadi | Fatto: 6 schede |
| Paracalore del catalizzatore e del pavimento, staffa, viti | Fatto: 5 schede |
| Vista "Scarico" | Fatto: gas in trasparenza, flessibile che si piega; 25 passi |

Scheda unica: `docs/parti/scarico.md`. In tutto 44 quote da verificare.

## Gruppo 12: alimentazione benzina

| Componente | Stato |
|---|---|
| Serbatoio e viti | Fatto: 2 schede |
| Pompa con indicatore, guarnizione, ghiera | Fatto: 3 schede |
| Bocchettone, tappo, manicotto, fascette, sfiato | Fatto: 5 schede |
| Tubo di mandata, interruttore inerziale | Fatto: 2 schede |
| Recupero vapori: filtro a carboni e vite, elettrovalvola, tre tubi | Fatto: 6 schede |
| Vista "Benzina" | Fatto: il cursore sono i litri e muove livello, galleggiante e spia; 36 passi |

Scheda unica: `docs/parti/alimentazione.md`. In tutto 58 quote da verificare.

## Gruppo 13: impianto elettrico

| Componente | Stato |
|---|---|
| Batteria, morsetti, cavi grossi, centralina fusibili, 35 fusibili e 8 relè | Fatto: 11 schede |
| Centraline, presa di diagnosi, quadro, chiave, devioguida, luci, clacson, tergi, lavavetri, interruttori dei vetri, pulsantiera | Fatto: 14 schede |
| Sensori e interruttori | Fatto: 10 schede, avvitati in fori veri |
| Nove cablaggi con 81 connettori | Fatto: 9 schede, percorsi calcolati senza contatti |
| Vista "Elettrico" | Fatto: venti circuiti da seguire, smontaggio anche di cavi, fanali, interruttori e centralina, 52 passi |
| Vista "Schema" | Fatto: schema calcolato, tester, venti tavole (anche presa di diagnosi, fendinebbia, retronebbia, alzacristalli, serrature, frecce, portellone, tergilunotto, targa e terzo stop, luci interne, accendisigari, airbag, radio), 64 guasti da trovare |

Scheda unica: `docs/parti/elettrico.md`. In tutto 116 quote da verificare. Pompa, valvola dei vapori e interruttore inerziale sono quelli del gruppo Benzina: i cavi arrivano li'.

## Gruppo 14: scocca anteriore e pianale

| Componente | Stato |
|---|---|
| Puntoni, traversa superiore e di rinforzo | Fatto: 3 schede |
| Staffe del radiatore | Fatto |
| Supporto e fascia della batteria | Fatto: 2 schede |
| Pianale con dadi del serbatoio e appoggi dei ganci | Fatto: 1 scheda |
| Viti M6, M8, M10 | Fatto: 3 schede |
| Vista "Scocca" | Fatto: pianale in trasparenza, 24 passi |

Scheda unica: `docs/parti/scocca.md`. In tutto 27 quote da verificare, e tutte le sagome sono ipotesi.

## Gruppo 15: carrozzeria anteriore

| Componente | Stato |
|---|---|
| Cofano, cerniere, asta, tamponi | Fatto: 4 schede |
| Serratura con sicura, cavo di apertura | Fatto: 2 schede |
| Parafanghi, longherine saldate, passaruota | Fatto: 3 schede |
| Paraurti e griglia | Fatto: 2 schede |
| Fari curvi, a filo di cofano e parafango | Fatto: scheda nel gruppo elettrico |
| Viti dei fari | Fatto: tre M6 per lato, dal disegno Fiat |
| Fendinebbia con cornice, portatarga e targa | Fatto: 4 schede; cavi e circuito nel gruppo elettrico |
| Viti M6, M8, T30, autofilettanti | Fatto: 4 schede |
| Vista "Carrozz." | Fatto: serratura, sicura e asta funzionano; 26 passi |

Scheda unica: `docs/parti/carrozzeria.md`. In tutto 57 quote da verificare. Numero e posto delle viti dai disegni Fiat, pesi dai cataloghi, superfici ipotizzate.

## Tergicristallo e lavavetri davanti

| Componente | Stato |
|---|---|
| Tiranteria, bracci, spazzole, dadi, viti | Fatto: 7 schede |
| Serbatoio, viti, tubo, ugelli | Fatto: 4 schede |
| Vista "Tergi e lavavetri" | Fatto: si aziona, segue il vetro, 24 passi |

Scheda unica: `docs/parti/tergi.md`. 36 quote da verificare.

## Gruppo 16: aria

| Componente | Stato |
|---|---|
| Filtro, scatola, coperchio, ganci, anello, soffietto, presa, tubo vapori | Fatto: 9 schede |
| Radiatore del riscaldamento, tubi, riparo, spugna, due manicotti, fascette, spurgo | Fatto: 8 schede |
| Scatola in due meta', sportelli, ventola, resistenza, comandi, cavi, viti | Fatto: 9 schede |
| Vista "Aria" | Fatto: il cursore e' la manopola della temperatura; ventola, sportelli, ricircolo; 32 passi |

Scheda unica: `docs/parti/aria.md`. In tutto 57 quote da verificare. Filtro e radiatore di catalogo, disposizione dai disegni Fiat, sagome ipotizzate.
**Corpo farfallato raddrizzato**: ora sta in piedi sul polmone, sotto la scatola del filtro. Cavi elettrici ristesi.

## Gruppo 17: plancia

| Componente | Stato |
|---|---|
| Rivestimento, cornice del quadro, cassetto, vano centrale | Fatto: 4 schede |
| Quattro bocchette, condotti di parabrezza, centro, lati e piedi | Fatto: 5 schede |
| Traversa con le staffe di piantone, riscaldatore e body computer; attacchi ai montanti | Fatto: 2 schede |
| Viti e dadi | Fatto: 3 schede |
| Circuito della ventola nella vista "Schema" | Fatto: F08, T08, ventola, resistenza, selettore, massa; 4 guasti |
| Vista "Plancia" | Fatto: aria in trasparenza, cassetto, bocchette; 41 passi |
| Radio, quattro altoparlanti, antenna | Fatto: 6 schede, tavola nello schema, 5 guasti, vestiti. `docs/parti/radio.md` |
| Airbag di guida e passeggero, centralina, interruttore, cavi | Fatto: 8 schede, tavola nello schema, 5 guasti, vestiti. Misure stimate, laterali non modellati. `docs/parti/airbag.md` |

Scheda unica: `docs/parti/plancia.md`. In tutto 46 quote, 40 da verificare; profondita', consolle, radio e bocchette da foto misurate.

## Gruppo 18: scocca dell'abitacolo

| Componente | Stato |
|---|---|
| Paratia, dorso del pianale, sottoporta, coda, passaruota posteriori | Fatto: 5 schede |
| Fiancate coi montanti, tetto | Fatto: 2 schede |
| Vista "Cellula" | Fatto: trasparenza e disegno esploso, 14 passi |

Scheda unica: `docs/parti/cellula.md`. 8 quote da verificare, tutte le sagome sono ipotesi.

## Gruppo 19: porte e carrozzeria posteriore

| Componente | Stato |
|---|---|
| Quattro porte con vetri, cerniere, maniglie, specchi | Fatto: 7 schede |
| Serrature, scontrini, maniglie interne, fili delle porte | Fatto: 7 schede |
| Alzacristalli: elettrici davanti, a manovella dietro | Fatto: 4 schede |
| Serratura del portellone (N57, I33), scontrino, molle a gas, tergilunotto, fili | Fatto: 10 schede, 31 quote da verificare. Scheda: `docs/parti/portellone.md` |
| Pannello, bottoni, cerniere con viti e dadi, guarnizione, maniglione col pulsante I33 | Fatto: 7 schede, nel portellone e nel tetto borchie, prigionieri e dadi saldati |
| Luci targa, terzo stop, targa, lampade C5W e W5W | Fatto: 5 schede. Retronebbia: lampada P21W nel gruppo elettrico |
| Portellone, lunotto, parabrezza, vetrini, coperchio alla base del vetro | Fatto: 5 schede |
| Paraurti posteriore, sportello benzina, viti | Fatto: 4 schede |
| Vista "Porte" | Fatto: auto intera, porte in trasparenza, vetri, serrature, portellone, molle a gas e spazzola si muovono, il portellone si smonta fino alle cerniere; 68 passi |

Schede: `docs/parti/porte.md` e `portellone.md`. 113 quote da verificare. Cerniere, scontrini, paraurti, numero di viti e dadi dal manuale Fiat.

## Gruppo 20: interni

| Componente | Stato |
|---|---|
| Sedili, guide, poggiatesta, schienale ribaltabile | Fatto: 5 schede |
| Cinture davanti, pannelli porta, mobiletto, cielo, mensola | Fatto: 6 schede |
| Viti di sedili e cinture | Fatto: 2 schede |
| Plafoniera, luce del bagagliaio, tappeto | Fatto: 3 schede. Scheda: `docs/parti/luci_interne.md` |
| Presa accendisigari P50, mostrina, accendisigari | Fatto: 3 schede, con circuito (E3070) e guasti. Scheda: `docs/parti/accendisigari.md` |
| Rivestimenti, cinture e fibbie dietro, soglie, alette, maniglie, specchietto, tappeto del bagagliaio | Fatto: 16 schede. Scheda: `docs/parti/rivestimenti.md` |
| Guarnizioni delle porte, cilindretti, tiranti | Fatto: 4 schede, 3 guasti, vestiti. In `docs/parti/porte.md` |
| Tamponi del portellone, ugello e tubo del lavalunotto | Fatto: 3 schede, 3 guasti, vestiti. In `docs/parti/portellone.md` |
| Ruotino di scorta, fermo, attrezzi, cric | Fatto: 4 schede, 2 guasti, vestiti. Non tutte le Panda ce l'hanno: da guardare. `docs/parti/ruota_scorta.md` |
| Valvola di pressione dell'olio, fascette dei tubi freno | Fatto: 2 schede, 2 guasti, vestiti |
| Vista "Interni" | Fatto: 64 passi, si arriva alla pompa della benzina e al pianale |

Scheda unica: `docs/parti/interni.md`. 42 quote da verificare. Coppie dal manuale Fiat.

## Gruppo 21: diagnosi completa

| Componente | Stato |
|---|---|
| Presa di diagnosi e tavola "Presa" nello schema | Fatto: 1 scheda, 4 guasti elettrici nuovi |
| Vista "Diagnosi" | Fatto: 152 guasti su tutta l'auto, 84 prove, strumento con valori ed errori, giro guidato |

Scheda unica: `docs/parti/diagnosi.md`. Compressione, codici P e posto della presa da confermare.

## Gruppo 22: frecce

| Componente | Stato |
|---|---|
| Frecce laterali F20 e F21, lampade PY21W (4) e WY5W (2) | Fatto: 3 schede |
| Cablaggio di frecce laterali e portellone | Fatto: 1 scheda, foro nuovo nella paratia |
| Tavola "Frecce" nello schema | Fatto: leva, emergenza, sei lampade; 4 guasti, anche in Diagnosi |

Scheda: `docs/parti/portellone.md` (insieme al portellone).

## Gruppo 23: attrezzi e modalita' Lavora

| Componente | Stato |
|---|---|
| Cassetta: 145 voci (bussole, cricchetti, avvitatore, dinamometriche, chiavi, inserti, speciali) | Fatto: `attrezzi.json`, un GLB, vista "Attrezzi" |
| Modalita' "Lavora" in tutte le viste con passi | Fatto: viti una per una, coppia e gradi, errori, collaudo |
| Prova automatica | Fatto: ogni vista smontata e rimontata con gli attrezzi, `solo_lavoro.gd` |

Scheda: `docs/parti/attrezzi.md`. Forza delle leve, rottura e coppie usuali sono stimate. Da fare: lavori su commissione (cliente, soldi, tempo) che uniscono Diagnosi e Lavora, salvataggio, zampa di gallina, morsetti e raccordi della pompa freni come viti vere.

**Prossimo**: pezzi mancanti, in ordine e con lo stato in `docs/avanzamento/chat1.md`.

## Gioco

Versione Windows: `strumenti/windows.sh`. Officina coi clienti: salvataggio con recupero, lavori su commissione, soldi, tempo e reputazione, menu, guida, APK di prova. Ogni guasto di `diagnosi.json` e' gia' un lavoro, senza elenchi. Regole, struttura e cosa manca: `docs/GIOCO.md`. Dopo aver cambiato i passi di una vista lanciare `solo_gioco.gd` e mettere nel commit `game/dati/smontaggi.json`. Da provare su un telefono vero: fluidita' e dimensione dei testi.

## Lato

Il gruppo modellato e' il DESTRO: pinza davanti all'asse, guida in alto, testina dietro. Le schede ora lo dicono, con i codici OEM giusti.
Il sinistro e' lo stesso gruppo specchiato dal gioco. Fanno eccezione, con `modello_sx` nella scheda: la semiasse (piu' corta) e l'ammortizzatore (il fermo della molla cambia posto, perche' la molla e' lo stesso ricambio sui due lati).
I codici del sinistro stanno in `codici_sinistro`. Le viti usano `mano`: svitare resta antiorario anche a sinistra.
Codice pinza: Febi, Brembo e quasi tutti i rivenditori danno 77364842 a destra; un negozio online li inverte.

## Gruppi successivi

Ogni circuito o pezzo nuovo porta anche i suoi guasti in `game/dati/diagnosi.json`.

## Questioni aperte

- **Le cinque domande sull'auto**: il 24 dicembre l'utente ha chiesto di cercare online invece di chiedere a lui. Non chiederle piu'; ecco cosa si e' trovato. Nessun modello e' stato cambiato.
  - **Poli della batteria**: le batterie in vendita per la 1.2 60 CV hanno tutte il piu' a destra guardandola coi poli verso di se' (baterias.com). Il modello e' cosi'. Verso che lato dell'auto guardino i poli: non trovato.
  - **Vaschetta: risolta**. Senza clima e' attaccata al fianco destro del radiatore (manuale Fiat 1088B20, disegni 2046255 e 2045476); col clima e' separata (1088B24). Rifatta cosi': `docs/parti/raffreddamento.md`.
  - **Flangia di scarico: risolta**. Non e' una flangia: e' un collare con un dado solo, M10x1,25 a 40 Nm, e ce n'e' un altro uguale al silenziatore. Procedure Fiat 1076B40 e 1076B20 coi loro disegni, tabelle delle coppie, cataloghi: `docs/parti/scarico.md`.
  - **Viti del paraurti in alto: risolto**, 3 (disegno Fiat 2046253): due ai lati e una accanto alla serratura. Sotto 6, dal disegno Fiat; la guida remont-bampera.com ne conta 4.
  - **Secondo tubo della paratia**: va a un tubo di ferro che passa dietro il collettore di scarico e si infila accanto alla pompa dell'acqua (fiatforum.com, discussioni 441740 e 511132). **Una** vite da 10, non due: "10" era la chiave. Modellato cosi'.
- **Ritorno del riscaldamento: rifatto a meta'**. Il tubo di ferro ha la forma vista in foto (pompa, ramo del radiatore, ramo sottile dietro lo scarico fino al cambio) e pesa 359 g contro 360. La gomma e' scesa da 1036 a 735 mm: e' la piu' corta possibile con paratia e tubi dove sono ora. Il ricambio 46806285 e' lungo 265 mm (catalogo): nello schema Fiat 2045476 i due manicotti hanno una giunta a meta' strada, quindi e' quasi di sicuro un tratto solo. Da guardare: se la giunta c'e', e quanto sono lunghi i tratti. Elenco in `docs/parti/aria.md`.
- **Profondita' della plancia: risolta con foto misurate** (`docs/parti/plancia.md`). La radio sta in cima alla consolle, non dietro i comandi; dietro la sua faccia ora ci sono 190 mm liberi. Da confermare sull'auto: dalle feritoie del parabrezza alla faccia della radio (qui 308, foto 325) e larghezza tra gli spigoli (qui 1360, foto 1235). Il riscaldatore vero e' profondo circa 450 mm, qui 215.
- **Serbatoio**: forma e misure ricavate da capacita', altezza della pompa e spazio libero, nessuna misura di catalogo. Fotografarlo da sotto. Percorsi, bocchettone e filtro a carboni stimati: elenco in `docs/parti/alimentazione.md`.
- **Tubo freno posteriore destro**: spostato davanti al serbatoio, prima lo attraversava. Percorso da controllare.
- **Scarico e serbatoio**: lo scarico passa sotto e risale in un incavo del serbatoio, a 12 mm. Spostando uno va controllato l'altro (`test_scarico` in `tests/test_alimentazione.py`).
- **Cavi del freno a mano**: passano sotto il serbatoio, a 4 mm. Se sull'auto passano di lato, rifare `cavo` in `blender/freni.py`.
- **Coppie: 109 su 122 con una fonte, quasi tutte dal manuale Fiat** (`docs/parti/coppie.md`). Senza fonte: ghiera della pompa benzina (60, della 500L), corona del differenziale (88), snodo della cremagliera (70), sensore ABS (4 o 7), staffa batteria, staffa radiatore, canister, ventola.
- **Batteria: risolto**, sta a sinistra, lato guidatore (visto sull'auto). E' modellata sopra il cambio. Il libretto la dava a destra. **Fusibili davanti alla batteria: visto sull'auto**, come nel modello. **Da guardare ancora** (vedi 'Le cinque domande'; online nessuna foto che lo dica per la 1.2): da che parte sono i poli (nel modello guardano avanti, col piu' verso il lato guida), dove passano i due tubi freno tra pompa e ABS (ora le girano attorno). Indizio nel disegno Fiat 1048A10: un morsetto coi cavi nell'angolo verso motore e paratia; non si legge quale.
- **Sonda lambda a valle**: messa sul tubo d'uscita del catalizzatore, prima della flangia. Il manuale Fiat la chiama "sul catalizzatore - 2" e non la nomina smontando il tubo centrale. Punto, inclinazione e posto della spina sono stimati. Cavo di catalogo da 210 mm, ma altri ricambi vanno da 200 a 480.
- **Collari dello scarico**: da guardare solo la chiave dei due dadi (qui 17) e se tra catalizzatore e tubo c'e' un anello di tenuta.
- **Raffreddamento**: forma della vaschetta presa in proporzione da un disegno Fiat, attacchi al radiatore ipotizzati. Posizioni e soglie della ventola sono stimate, il tubo di ferro viene da una foto: elenco in `docs/parti/raffreddamento.md`.
- **Carrozzeria**: superfici ipotizzate; servono foto di fronte e di fianco. Viti e dadi del passaruota, lato dell'asta. Sbalzi dal disegno quotato Fiat: 713 davanti, 526 dietro. Fari, fendinebbia e portatarga sono presi da due foto, in proporzione. Elenco in `docs/parti/carrozzeria.md`.
- **Porte**: vetri dietro a manovella secondo il manuale, da guardare sull'auto. Posizione di serratura, maniglia interna, pulsantiera e innesti ipotizzata. F47 lato guida e F48 passeggero: ipotesi, controllare sulla legenda. Elenco in `docs/parti/porte.md`.
- **Portellone e frecce**: il manuale non nomina il fusibile delle frecce; massa di F21, verso della pompa lavavetri, lato del soffietto e massa unica del portellone sono ipotesi. Da guardare: dove sta il terzo stop, forma di cerniere e maniglione, quante viti e bottoni ha il pannello, dove si agganciano le molle a gas e da che parte riposa la spazzola. Elenco in `docs/parti/portellone.md`.
- **Luci interne e tappeto**: guardare se la luce del bagagliaio c'e' e dove, quanto e' grande la plafoniera, se il tappeto e' un pezzo solo. Elenco in `docs/parti/luci_interne.md`.
- **Scocca**: sagome di traverse, puntoni, supporto batteria e pianale tutte ipotizzate. Coppia delle M8 della traversa superiore: 24 o 40 Nm secondo la pagina del manuale Fiat. Elenco in `docs/parti/scocca.md`.
- **Scarico**: percorso, forma del silenziatore, lato e posizione dei gommini sono ipotesi. La traversa ha ora un arco per farlo passare. Forma e viti della staffa del catalizzatore e del paracalore sotto il pavimento sono ipotesi. Elenco in `docs/parti/scarico.md`.
- **Comandi**: la leva della frizione sul cambio ora guarda a sinistra (in avanti il cavo di catalogo non arrivava): controllare sull'auto. Quale dei due cavi marce sia il lungo e' un'ipotesi. Corsa del pedale 140 o 115 mm. Elenco in `docs/parti/comandi.md`.
- **Paratia**: sta a z = 310 per ipotesi. Il pedale della frizione a fondo corsa ci arriva vicino.
- **Cambio**: denti dedotti dai rapporti, disposizione interna, interassi e forma dei getti stimati. Elenco in `docs/parti/cambio.md`.
- **Passaggi dell'olio**: percorso tipico, non Fiat (camme cave, salita attorno a una vite della testata). Serve un disegno o un basamento smontato.
- **Scatti del cambio**: tre sfere sulle aste, ipotesi; potrebbero stare sull'albero di comando.
- **Sensore di velocita'**: con ABS sul cambio c'e' un tappo (forum). Controllare vicino alla semiasse.
- **Viti del volano: risolto**, M8x1,25 a 44 Nm (manuale Fiat 2751297).
- **Volante**: il manuale da' 50 Nm per un dado M16x1,5; nel modello c'e' una vite M12. Da guardare togliendo l'airbag.
- **Valvole**: il manuale da' lo stelo da 7 mm per la 1.2 8v, i ricambi da 5 dal motore 2533529 in poi (cosi' nel modello). Guardare il numero del motore.
- **Alzata delle camme**: il manuale non concorda con se stesso (9,5, oppure 8 e 8,8); qui 8,2 stimata.
- **Molle**: il manuale (2751209 e 2751213) da' filo 11,6, 4,09 spire e 338,5 mm davanti, 4,5 spire e 295,5 mm dietro; il modello segue i ricambi (357 e 305 mm, 5,8 spire).
- **Sterzo spostato per far posto al differenziale**: fissaggi della scatola dietro la cremagliera (prima davanti), traversa piu' stretta, pignone 60 mm piu' verso il centro. Controllare sull'auto da che parte sono i fissaggi.

- **Motore**: forma dei getti, denti delle pulegge, alzata, fasatura e disposizione degli accessori sono stimati. Contare i denti e fare foto del motore vero da davanti, dietro e lato distribuzione. Elenco completo in `docs/parti/motore.md`.
- **Motore libero**: nel modello le valvole non toccano i pistoni a cinghia rotta, ma dipende da quote stimate. Confermare.
- **Posizione del motore** (`motore` in `impianto.json`): scelta perche' non tocca nulla. L'albero sta 108 mm sopra il centro ruota: misurarlo.
- **Diametro di sterzata**: 7,2 m nel modello contro 9,1 del libretto. Dipende dal braccio di sterzo (125 mm da foto, +-15). Provato 140: la testina tocca il cerchio. Misurare braccio e corsa.
- **Posizioni di sterzo e freni** (`game/dati/impianto.json`): volante, piantone, pedale, servofreno, ABS, leva, percorsi dei tubi. Tutte stimate finche' non ci sono motore e scocca.
- Coppie senza fonte: viti della scatola, snodi interni, giunto, volante, dadi della pompa.
- Ordine di spurgo da confermare.
- **Tubo di depressione**: percorso, lunghezza e punto sul collettore stimati.
- Non modellati: sensore ABS posteriore, riparo dei tubi sotto il pianale. Fascette: quattro, posizioni stimate (manuale Fiat 3330E51).

- **Assale posteriore**: sagoma da foto, in proporzione al tamburo.
- Corsa posteriore a terra (molla 267 mm) calcolata da rigidita' e peso: misurarla.
- **Freno posteriore**: scelto l'impianto Bosch; il Lockheed ha pezzi diversi. Guardare quale monta l'auto.
- Non modellato dietro: interno del cuscinetto.
- Registro "bloccato" e ganasce usurate: nel gioco la leva del freno a mano si muove come da nuova, la corsa piu' lunga non e' simulata.
- **Parapolvere del disco**: nelle foto della guida Autodoc del braccio (passo 7) il lato interno del disco e' scoperto, la guida del cuscinetto non lo nomina e nei cataloghi non c'e' un ricambio per la 169. Guardare sull'auto vera: se c'e', va modellato.
- **Braccio**: i 316 mm di catalogo sono attribuiti alla distanza sfera-boccole. Verso della boccola posteriore, sagoma e altezza degli attacchi sono ipotesi: da qui dipende l'inclinazione della scocca (0,8 gradi tra ruota sollevata e a terra).
- **Culla, passacavo ABS e staffa del tubo freno**: posizioni provvisorie, non misurate.
- Corsa a terra 39 mm: calcolata da molla e peso (la vecchia stima di 60 non toglieva ruota e freno). Misurarla sull'auto: distanza tra mozzo e parafango, sollevata e a terra.
- Barra stabilizzatrice: 19, 20, 21 o 22 mm secondo la versione; alcuni allestimenti non la hanno.
- Interno dei giunti omocinetici non modellato.
- Verificare sul pezzo reale: flangia, campana, piste e fori di fissaggio del disco.
- Forma del supporto ricavata dai pezzi vicini e da foto: servono misure o foto del pezzo vero.
- Impianto scelto: Bendix (pastiglie WVA 21436). Alcuni cataloghi elencano per la 169 anche pastiglie Bosch diverse (123 x 51,7 mm): sull'auto vera controllare la pinza.
- Guarnizione minima 2 mm: dato di un rivenditore, da confermare sul manuale.
- Raggi di montaggio di pastiglie (101,5 mm) e pistoncino (98 mm) stimati: rivederli con il supporto.
- Peso della pinza: 2,25 kg calcolati, 1,5-2,14 kg secondo i rivenditori. Pesarne una vera.
- Non modellati (pinza): condotti interni, cuffia del pistoncino che si allunga, cappuccio dello spurgo.

- Alcuni cataloghi elencano per la 169 anche un disco ventilato 240x20: dipende dalla versione, controllare dal telaio.

## Fonte ufficiale

Libretto Fiat 603.81.222 (luglio 2007): https://aftersales.fiat.com/eLumData/IT/00/169_PANDA/00_169_PANDA_603.81.222_IT_01_07.07_L_LG/00_169_PANDA_603.81.222_IT_01_07.07_L_LG.pdf
Usato per cerchi, gomme, pressioni, usura e cambio ruota (pp. 126-131, 170-171, 184-186). Contiene anche fluidi, motore, sospensioni e freni: consultarlo per ogni nuovo gruppo.
Il freno posteriore e' a tamburo.

## Manuale elettronico Fiat (eLearn)

`aftersales.fiat.com/elearnsections/...`: contiene procedure e coppie della 169. Le pagine non si aprono da qui (errore del server), ma la ricerca web ne mostra dei brani: cosi' sono stati trovati circuito incrociato, servofreno da 9 pollici, ABS Bosch 8, raccordi 16 Nm e dadi del servofreno 22 Nm. Cercare "aftersales.fiat.com elearn 169 Panda" piu' il nome del pezzo; se si aprono dal browser, usarle per confermare tutte le coppie.

**Copia leggibile**: `http://4cardata.info/elearn/169/2/2009000/2000901/2001394` (1.2 8V, procedure, in inglese). Da qui le pagine si aprono con WebFetch: indice, ordine dei lavori e, in alcune, coppie. Provare prima questa. Letta 2752513 (tubo centrale). Non ancora letta: 2752512 (silenziatore), stesso indirizzo piu' il numero.

## Come sono fatti sterzo e impianto freni

- I pezzi nascono in sede, in coordinate dell'auto: `blender/auto.py` (origine sulla ruota anteriore destra). I punti comuni sono in `game/dati/impianto.json`, unica copia per Blender, test e gioco.
- Il lato sinistro e' lo specchio rispetto alla mezzeria (`Montaggio.specchio`).
- `Sterzo` e `tests/sterzo.py`, `ImpiantoFreni` e `tests/freni.py`: stessi conti, cambiarli insieme.
- `SGUARDI` dice dove guarda la camera a ogni passo. Le viste senza lato sono in `AUTO` (visore.gd).
- `foto.sh` in queste viste e' lento: circa 10 secondi per passo.

## Come e' fatto il motore

- Sistema proprio: origine sull'albero motore al supporto centrale, stessi assi dell'auto. `blender/motore.py` scrive `game/dati/motore.json` con posizioni e moti (lo lancia anche `test.sh`).
- `Motore` (motore.gd) e `tests/motore.py`: stessi conti, cambiarli insieme.
- I condotti dell'olio (`condotti_olio`) toccano molti pezzi: cambiandoli rigenerare basamento, testata, guarnizione, pompa olio, albero motore, albero a camme e semicuscinetti.
- `test.sh` ora dura circa mezz'ora (un processo per file di test, altrimenti la memoria non basta); il solo motore: `pytest tests/test_motore.py`, 3 minuti.
- `foto.sh` accetta `--cursore=N` (giri, da 0 a 2) nella vista Motore. E' lento: da 1 a 5 minuti dopo molti passi.

## Come e' fatto il cambio

- Stesso sistema del motore. `blender/cambio.py` scrive `game/dati/cambio.json`; `Cambio` (cambio.gd) e `tests/cambio.py`: stessi conti, cambiarli insieme.
- Le marce sono proprieta' `marcia_1`..`marcia_5`, `marcia_R` (0-1); `pedale` 1 = premuto; `giri` fa girare il motore.
- La vista contiene un `Motore` intero, che contiene uno `Sterzo`: e' la piu' pesante.
- `foto.sh` accetta `--salta=N` nelle viste di tutta l'auto: fa N passi senza animazioni, circa 15 secondi. Per il motore e il cambio usare questo, non `--passi`.
- Solo il cambio: `pytest tests/test_cambio.py`, circa un minuto e mezzo.

## Come e' fatta la scocca

- Coordinate dell'auto. `blender/scocca.py` scrive `game/dati/scocca.json`; `Scocca` (scocca.gd) e `tests/scocca.py` leggono solo posizioni.
- La vista mostra anche radiatore, vaschetta, batteria, serbatoio e scarico, presi dai loro json.
- Fa parte di `vicini()` in `tests/elettrico.py`: i cavi le girano attorno. Cambiando la scocca rilanciare `strumenti/percorsi_elettrici.py` e rigenerare `cablaggio_*` e `cavo_*`.
- Prove veloci: `pytest tests/test_scocca.py` (15 secondi) e `solo_scocca.gd` (mezzo minuto).
- `foto.sh`: `--vista` va messa prima di `--salta`, altrimenti i passi non vengono fatti.
- Pagine 7210A18 e 7210A02 del manuale su `4cardata.info`: indirizzi in fondo a `docs/parti/scocca.md`.

## Come e' fatta la carrozzeria

- Coordinate dell'auto. `blender/carrozzeria.py` scrive `game/dati/carrozzeria.json` (sedi e moti); `Carrozzeria` (carrozzeria.gd) e `tests/carrozzeria.py`: stessi conti, cambiarli insieme.
- `traversa_superiore_ant` e `traversa_rinforzo_ant` usano posizioni di `carrozzeria.py`: rigenerarle se cambiano serratura, griglia o viti del paraurti.
- Fa parte di `vicini()` in `tests/elettrico.py`, a cofano chiuso.
- Il faro (`griglia_faro`) nasce dai bordi di cofano, parafango e paraurti: cambiando il muso rigenerare `faro_ant` e ristendere i cavi.
- `piastra(contorno, p, x, y, sp)` estrude lungo x per y: con destra e su va all'INDIETRO.
- Prove di alcune viste sole: `godot --headless --path game -s res://test/solo_gruppi.gd -- motore scarico cambio impianto_freni carrozzeria`.
- Il manuale su `4cardata.info` ha dati anche nei disegni, che WebFetch non legge: aprire la pagina nel browser e guardarla.
- Prove veloci: `pytest tests/test_carrozzeria.py` (mezzo minuto) e `solo_carrozzeria.gd` (20 secondi).

## Come e' fatta l'aria

- Coordinate dell'auto. `blender/aria.py` scrive `game/dati/aria.json`; `Aria` (aria.gd) e `tests/aria.py`: stessi conti, cambiarli insieme.
- `traversa_superiore_ant` usa posizioni di `aria.py`; il capo del ritorno (`RITORNO`) sta invece in `raffreddamento.py`, insieme al tubo di ferro. Piedi della scatola e attacco dei vapori stanno in `motore.py` (`PIEDI_FILTRO`, `VAPORI_OLIO`), la farfalla in `FARFALLA` e `raddrizza`.
- Proprieta': `miscela` 0-1, `direzione` 0 bocchette, 1 piedi, 2 parabrezza, `velocita` 0-4, `ricircolo` 0-1.
- Fa parte di `vicini()` in `tests/elettrico.py`. Dopo aver cambiato `motore.py` rigenerare ANCHE `corpo_farfallato`, i sensori e `elettrico.json`.
- Prove veloci: `pytest tests/test_aria.py` (20 secondi) e `solo_aria.gd` (un minuto).

## Come e' fatta la plancia

- Coordinate dell'auto. `blender/plancia.py` scrive `game/dati/plancia.json`; `Plancia` (plancia.gd) e `tests/plancia.py`: stessi conti, cambiarli insieme.
- Dipende da `aria.py` (bocche della scatola, `ATTACCHI`), dal piantone e dal body computer: spostandoli rigenerare anche `traversa_plancia` e i condotti.
- Proprieta': `velocita` 0-4, `direzione` 0 bocchette, 1 piedi, 2 parabrezza, `cassetto_aperto`, `bocchette_girate`.
- Fa parte di `vicini()` in `tests/elettrico.py`.
- Prove veloci: `pytest tests/test_plancia.py` (15 secondi) e `solo_plancia.gd` (40 secondi).

## Come sono fatti cellula, porte e interni

- Superfici comuni in `blender/superfici.py`; `cellula.py`, `porte.py` e `interni.py` scrivono i loro json. Cambiando una superficie rigenerare i pezzi di tutti e tre.
- Nel gioco ereditano da `GruppoAuto` (gruppo_auto.gd); i conti in Python sono in `tests/abitacolo.py`: cambiarli insieme.
- Non fanno parte di `vicini()` in `tests/elettrico.py`: e' `test_abitacolo.py` che li prova contro tutta l'auto. `strumenti/percorsi_elettrici.py` ora ne tiene conto, ma solo i due cablaggi nuovi sono stati stesi cosi': rilanciandolo per tutti, i cavi vecchi potrebbero passare altrove e i fori della paratia (`FORI_PARATIA` in `cellula.py`) vanno ricontrollati.
- Alzacristalli: forma comune in `blender/alzacristallo.py`, fili in `blender/fili_porta.py`, posizioni in `porte.py`. La porta e' spessa 50 mm: tra vetro abbassato e lamiera interna ce ne sono 15.
- La serratura dietro e' quella davanti spostata di `DZ_SERRATURA`, l'alzacristallo di `DZ_ALZA`; il soffietto dei fili lo disegna `porte.gd`.
- Il parabrezza parte da z 222: piu' avanti lo tocca il cofano che si apre. Verso l'abitacolo ci sono pochi millimetri dalla plancia: e' lo stesso dubbio della profondita' della plancia.
- `sinistra` conta solo per la fiancata: a destra c'e' il vano della benzina (`modello_sx`).
- Prove veloci: `pytest tests/test_abitacolo.py` (due minuti) e `solo_abitacolo.gd` (un minuto).

## Come e' fatto il portellone

- Posizioni e conti in `blender/portellone_comune.py`; `porte.py` monta i pezzi e scrive i moti. Molle, forchetta e spazzola: stessi conti in `tests/abitacolo.py` e `porte.gd`.
- Si muove col portellone cio' che comincia con un nome di `COL_PORTELLONE`, tranne l'innesto dei fili.
- Nello schema i nomi dei nodi valgono per TUTTE le tavole: prima di aggiungerne uno controllare che non esista gia' (`t2` era dei fari, e i due circuiti si univano).
- Il cablaggio nuovo e' `cablaggio_frecce`; rilanciando i percorsi degli altri cablaggi ricontrollare i fori della paratia.

## Come sono fatti i comandi

- Coordinate dell'auto. `blender/comandi.py` scrive `game/dati/comandi.json`; `Comandi` (comandi.gd) e `tests/comandi.py`: stessi conti, cambiarli insieme.
- `Comandi` contiene un `Cambio` senza motore. Pedale e marce si comandano come in `Cambio`; gli angoli di pedale e leva si ricavano dalla lunghezza dei cavi.
- Spostando un pezzo vicino alle guaine rilanciare `pytest tests/test_comandi.py` (12 secondi).
- `GODOT` va passato a ogni comando, oppure mettere `godot` nel PATH: se manca, `foto.sh` non avverte e restano le foto vecchie.

## Come e' fatto l'impianto elettrico

- Coordinate dell'auto. `blender/elettrico.py` scrive `game/dati/elettrico.json` (sedi e connettori); `strumenti/percorsi_elettrici.py` legge tutta l'auto e scrive `percorsi_elettrici.json`. Spostando un pezzo vicino ai cavi rilanciarlo.
- I sensori avvitati nei getti hanno la posizione in `blender/motore.py` (`K36`, `K43`, `K30`, `K50`, `N74`) e `blender/cambio.py` (`I20`): foro e sensore nascono dagli stessi numeri, con `motore.foro` e `minuteria.gambo`.
- `Circuito` (circuito.gd) e `tests/circuito.py`: stessi conti, cambiarli insieme. Lo schema e' `game/dati/schema_elettrico.json`, scritto a mano.
- Codici del manuale Fiat: tergi N15, lavavetri N22, serrature N50-N56, motorini dei vetri N60 e N61. F15 e F16 sono anche i faretti: nello schema il destro e' `F16d`.
- Due rele' che si scambiano (alza e abbassa) devono avere tutti e due il loro `quando`, altrimenti nel calcolo restano chiusi insieme per un istante e bruciano il fusibile.
- Prove veloci: `pytest tests/test_elettrico.py tests/test_circuito.py` (15 secondi) e `solo_elettrico.gd` (un minuto).
- `foto.sh` nella vista Schema accetta `--guasto=massa_fanale` e `--comando=freno,1`.
- Il manuale eLearn della 169 si legge su `4cardata.info/elearn/169/2/2009000/2000901`: usarlo anche per coppie e altri gruppi.

## Come e' fatto il raffreddamento

- Coordinate dell'auto. `blender/raffreddamento.py` scrive `game/dati/raffreddamento.json`; `Raffreddamento` (raffreddamento.gd) e `tests/raffreddamento.py`: stessi conti, cambiarli insieme.
- Contiene un `Motore`. Tutto dipende da `temperatura` (20-110); la ventola ha l'isteresi, quindi conta anche da dove si arriva.
- Gli attacchi sul motore (`BOCCA_CALDA`, `INGRESSO_POMPA`) stanno in `blender/motore.py`: spostandoli i manicotti si rifanno da soli, ma la lunghezza e' fissa e possono non arrivare.
- Solo il raffreddamento: `pytest tests/test_raffreddamento.py`, 10 secondi.

## Come e' fatta l'alimentazione

- Coordinate dell'auto. `blender/alimentazione.py` scrive `game/dati/alimentazione.json`; `Alimentazione` (alimentazione.gd) e `tests/alimentazione.py`: stessi conti, cambiarli insieme.
- Il serbatoio e' una pila di contorni (`_strati`): cambiando misure o capacita' livello, galleggiante e benzina si rifanno da soli.
- Contiene un `Motore` senza avantreno, piu' assale, scocca, cavi e tubi freno. `litri` da 0 a 35; `quadro` 0 spento, 1 chiave su MAR, 2 in moto.
- Gli attacchi sul motore (`ATTACCO_RAMPA`, `ATTACCO_VAPORI`) stanno in `blender/motore.py`.
- Solo l'alimentazione: `pytest tests/test_alimentazione.py`, 12 secondi.

## Come e' fatto lo scarico

- Coordinate dell'auto. `blender/scarico.py` scrive `game/dati/scarico.json`; `Scarico` (scarico.gd) e `tests/scarico.py`: stessi conti, cambiarli insieme.
- Flangia, prigionieri e borchie del paracalore stanno in `blender/motore.py`, perche' servono anche al collettore.
- `Scarico` prende collettore, sonda, basamento e coppa da `motore.json`, senza montare un `Motore` intero: e' una vista leggera.
- Spostando un pezzo sotto l'auto rilanciare `pytest tests/test_scarico.py` (12 secondi).

## Come e' fatta la gamba nel gioco

- `GambaMolleggiata` (game/script) contiene ammortizzatore, molla e testa: la usano sia `montati` sia `banco`.
- I pezzi alti hanno l'origine sullo spallamento dello stelo, dove comincia il filetto.
- La molla ha una forma chiave `compressa`: 0 = libera (357 mm), 1 = al banco (225). Montata a ruota sollevata: 264,5 mm.
- `corsa` (mm) fa rientrare lo stelo: scendono testa, tampone e molla, la cuffia si schiaccia sul piattello. 0 = ruota sollevata, 39 = a terra.
- I pulsanti sono divisi in `GRUPPI` (game/script/visore.gd): ogni nuovo pezzo va aggiunto sia a `PEZZI` sia a un gruppo.

## Come e' fatto l'avantreno nel gioco

- `Avantreno` (game/script) monta semiasse, braccio, sterzo, barra e sensore. La ruota resta ferma e si muove la scocca (`scocca`), con lunghezze vere per braccio, tirante e bielletta.
- Gli stessi conti, in Python, sono in `tests/avantreno.py`: cambiarli insieme.
- `Parte.separa` divide un modello per materiale: serve per i pezzi snodati (perno della sfera, giunti, stelo).
- `blender/minuteria.py` fa bulloni e dadi con i filetti in fase: usarlo per ogni nuova vite.
- `foto.sh` accetta anche `--passi=N` e `--sinistra` (metterla prima di `--passi`: cambiare lato ricomincia da capo).
- Il pneumatico non si specchia a sinistra, altrimenti le scritte vanno al contrario.

## Appunti

- **SKF VKBA 3540 e' il gruppo mozzo POSTERIORE**, gia' usato in `mozzo_post`. Davanti: VKBA 3577 con ABS, 1401 senza.
- Il perno di guida nel supporto ha ancora un filetto solo estetico (foro largo).

## Repo GitHub

https://github.com/rasalghul824/panda-169-simulator, ramo `main`. Dopo ogni pezzo finito: test, commit e push.
