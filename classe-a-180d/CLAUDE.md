# Classe A 180 d: istruzioni

Simulatore didattico 3D di una sola auto: Mercedes-Benz Classe A 180 d del 2025 (W177 restyling, tipo 177.010, motore OM 654.920, cambio 8G-DCT). L'utente impara il mestiere di meccanico e la meccatronica. Rispondere in italiano, frasi brevi, parole semplici.

**Vale questo file, non il CLAUDE.md della cartella sopra**: quello parla di un'altra auto.

## Ogni chat

1. Partire da `origin/main` aggiornato.
2. Leggere `docs/STATO.md` e `docs/PIANO.md`. Fare SOLO il primo passo non finito, completo. Troppo grande: dividerlo nel piano (1a, 1b, 1c) e fare il primo.
3. Provarlo, guardarne le foto, aggiornare i documenti, caricare su main, fermarsi.
4. Niente domande durante il lavoro: scegliere, e dirlo alla fine. Se l'utente scrive "FAI: ...", si fa quello.

La convergenza non interessa: non farla e non proporla.

## Regole fisse

- Tutto sta in `classe-a-180d/`. Il resto della repo si legge e si copia, non si modifica. Il gioco non legge file fuori da qui.
- **Mai inventare.** Ogni numero ha uno stato: `misurato`, `catalogo`, `da_foto`, `stimato`, `da_confermare`. `catalogo` solo con la fonte annotata.
- Coppie, pressioni, quantita' di olio e gas senza fonte: `da_confermare`, e nel gioco si vede.
- Altre versioni (W176, A 180 d 1.5 OM 608 fino al 2020, 200 d, 220 d): un loro dato vale solo se una fonte lo da' anche per questa.
- Fonti che si contraddicono: scriverlo, non scegliere in silenzio.
- Solo fonti lecite. Niente manuali piratati, niente testi, disegni o foto altrui nella repo.
- Niente loghi, stelle o marchi sui modelli 3D.
- Avvisi di sicurezza dove servono: gasolio ad altissima pressione, airbag, molle, cavalletti, gas del clima, batteria.
- Pezzo mancante o semplificato: scriverlo nei documenti.
- Prova che fallisce: correggere la causa, non la tolleranza. Non dire provato quello che non si e' provato.
- Mai force push. Prima di caricare: fetch, unire `origin/main`, rifare le prove toccate, controllare che fuori da `classe-a-180d/` non sia cambiato niente (`git diff --stat origin/main -- . ':!classe-a-180d'`).

## Un passo di modellazione

1. Cercare quote, codici e foto: cataloghi ricambi, documenti ufficiali pubblici, schede dei produttori. Aggiungerli a `docs/FONTI.md`.
2. Scheda `game/dati/parti/<id>.json`, poi `blender/parti/<id>.py` che legge le quote dalla scheda.
3. Variante nuova e variante usurata o rotta.
4. Vestirlo: ricetta in `PEZZI` di `libreria_materiali.gd` per ogni materiale del GLB, poi `strumenti/campi.py <id>`. Regole in `docs/GRAFICA.md`.
5. Aggiungerlo a `game/script/catalogo.gd` (`PEZZI` e `GRUPPI`). Il visore non va toccato.
6. Smontaggio e rimontaggio passo per passo, con attrezzi e coppie: una vista, vedi sotto.
7. Prove in `tests/`: solidi chiusi, misure, peso contro catalogo se c'e', nessun contatto coi vicini.
8. Foto dal gioco, da nuovo e da usato. Guardarle davvero e correggere quello che sembra finto.
9. `docs/parti/<id>.md` o una scheda di gruppo, `docs/STATO.md`, `docs/PIANO.md`.

## Una vista nuova

Una classe in `game/script/` che eredita da `Montaggio` (o da `GruppoAuto` per tutta l'auto) e si registra in `Catalogo.VISTE` e `Catalogo.classe`. Esempio: `freno_anteriore.gd`, coi posti in `dati/freno_ant.json`. Tutto cio' che sta davanti (ruota, freno, gamba, braccio, barra, semiasse, mozzo) si monta e si muove in `avantreno.gd`: le viste che ne ereditano hanno solo passi e sguardi. Dietro lo stesso lo fa `retrotreno.gd` (`dati/freno_post.json`, `blender/freno_post.py`), con **assi diversi: x = alto, y = indietro**. Conti della gamba: `gamba_molleggiata.gd` e `tests/gamba.py`; di braccio, barra e bielletta: `avantreno.gd` e `tests/braccio.py`; della semiasse: `semiasse.gd` e `tests/semiasse.py`. Da cambiare insieme.

- `const PASSI`: `[pulsante, proprieta', valore, spiegazione]`. Ogni proprieta' va da 0 a 1 e alla fine del giro torna a 0.
- `const SGUARDI`: dove guarda la camera, `{proprieta': [punto, distanza, giro]}`.
- `var centro`, `func monta(usato, sinistra)`. Se servono: `suolo()`, `impronta()`, `cursore(v)`, `valori(proprieta')`, `const DURATE`.
- Le viti le trova da sole `Bulloneria`: vanno tolte con `_svita` e hanno `chiave` (o `impronta`) nella scheda. Attrezzi speciali, ordine e viti da buttare: `game/dati/lavori.json`. Viti che si allentano o si stringono in un altro passo: `allenta`, `accosta`, `riprendi`; coppia in due giri: `primo_giro`. Vista al banco: `prima` dice quale vista porta li' il gruppo.

## Convenzioni

- Quote in mm nelle schede, mesh in metri. Blender: Z = asse del pezzo, +Z = lato ruota. In Godot diventa +Y.
- Coordinate dell'auto (`game/dati/impianto.json`): x = basso, y = verso la ruota destra, z = indietro. Origine: centro della ruota anteriore destra, sul piano di mezzo della gomma.
- Si modella il lato destro; il sinistro lo specchia il gioco. Ricambio sinistro diverso: `modello_sx` e `codici_sinistro`.
- Nomi in italiano. Viti e dadi con `blender/minuteria.py`. Lavorazioni con `sottrai`, poi `chiudi`, poi `rifinisci`; mai utensili con facce sullo stesso piano.
- Un guasto: `game/dati/diagnosi.json` (`sospetti`, `prove` con `sano`, `guasti` con `esiti`). Diventa da solo un lavoro per i clienti.
- Un getto con la sede prima e i tagli dopo: lasciare sempre un po' di sovrametallo, o la booleana lascia buchi. `freno_ant.py` (posti e sagome) lo leggono anche le prove: una quota si cambia in un posto solo.

## Comandi

- Tutto: `GODOT=/percorso/godot strumenti/test.sh` (coi nomi rigenera solo quei pezzi). Serve Godot 4.6.3, Python 3.13 e `requirements.txt`.
- Prove del gioco: `godot --headless --path game -s res://test/<nome>.gd` con `esegui_test`, `prova_lavoro`, `prova_gioco`, `prova_tocco`. `prova_gioco` rifa' `smontaggi.json` e `scuola_viti.json`: metterli nel commit.
- Foto: `strumenti/foto.sh nome --vista=freno_anteriore --variante=usurati`. Piu' foto in un lancio con `--scatta=/percorso.png`; `--fotogrammi=6` fa prima. Senza scheda grafica serve un Vulkan software (`mesa-vulkan-drivers`, o `VK_ICD_FILENAMES` verso un lavapipe). `--valore=proprieta,0.5` ferma un movimento a meta'. Pagine: `test/foto_gioco.gd`.
