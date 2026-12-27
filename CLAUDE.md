# Istruzioni di progetto

> **In questa repo ci sono due giochi separati.** Questo file parla della Panda. La cartella `classe-a-180d/` contiene un altro simulatore (Mercedes Classe A 180 d), completo e autonomo: se il lavoro riguarda quello valgono solo `classe-a-180d/CLAUDE.md` e `classe-a-180d/docs/STATO.md`. Lavorando sulla Panda quella cartella non si tocca, e viceversa.

Simulatore didattico di una sola auto: Fiat Panda (169) 1.2 8v. L'utente impara a fare il meccanico. Rispondere in italiano.

## Che cosa conta (deciso dall'utente il 26 dicembre 2026)

- Il gioco e' **per Windows** (portatile Victus 16 con scheda NVIDIA), non per Android: `strumenti/windows.sh`.
- Contano i **componenti meccanici**, il piu' realistici possibile. La carrozzeria non interessa: niente lavoro nuovo li'.
- I **passi** devono seguire il manuale di riparazione Fiat: `docs/MANUALE.md`.

**All'inizio di ogni chat leggere `docs/STATO.md`.** Una chat = un componente.

## Estetica: tutti i pezzi hanno i materiali realistici

L'utente ha approvato lo stile realistico e il 25 dicembre 2026 ha chiesto di estenderlo a tutto il gioco, a gruppi, un passo alla volta.

- Elenco e stato dei gruppi: `python3 strumenti/grafica_mancante.py` (col numero mostra i pezzi che mancano). Metodo e ordine: `docs/GRAFICA.md`.
- **Un pezzo nuovo si veste subito**: riga in `PEZZI` di `libreria_materiali.gd`, `strumenti/campi.py <id>` (lamiere e plastiche sottili prima in `GUSCI`), foto da nuovo e da usato. Altrimenti `test_materiali.py` non passa.
- Non cambiare quote, nomi dei materiali nei GLB o movimenti.

## Procedura per ogni componente

1. Cercare quote e foto su cataloghi ricambi. Mai inventare: ogni quota ha uno stato.
2. Scrivere la scheda `game/dati/parti/<id>.json`.
3. Scrivere `blender/parti/<id>.py`, che legge le quote dalla scheda.
4. Scrivere `tests/test_<id>.py`, che misura il GLB esportato. Confrontare la massa col catalogo quando c'è.
5. Integrare nel gioco e aggiungere prove in `game/test/esegui_test.gd`.
6. Lanciare `strumenti/test.sh`: deve passare tutto.
7. Fare render (`strumenti/render.py <id>`) e screenshot del gioco, e guardarli davvero.
8. Aggiornare `docs/STATO.md` e creare `docs/parti/<id>.md`.
9. Commit e push. Chiudere con riepilogo, screenshot e messaggio pronto per la chat successiva.

## Convenzioni

- Quote in mm nelle schede, mesh in metri.
- Blender: Z = asse del pezzo, +Z = lato ruota/esterno. In Godot diventa +Y.
- Stati delle quote: `misurato`, `catalogo`, `da_foto`, `stimato`, `da_confermare`.
- Coppie di serraggio: `da_confermare` finché non verificate sul manuale d'officina.
- Nomi in italiano. Niente loghi o marchi sui modelli; non salvare foto dei cataloghi nella repo.
- Bulloni, dadi e teste sferiche: usare `blender/minuteria.py`.
- Si modella il lato destro; il sinistro lo specchia il gioco. Se il ricambio sinistro e' diverso: `modello_sx` e `codici_sinistro` nella scheda.
- Pezzi centrali (sterzo, impianto freni): nascono in sede con `blender/auto.py`; punti comuni in `game/dati/impianto.json`.
- Pezzi del motore: posizioni e moti in `blender/motore.py`, che scrive `game/dati/motore.json` (non modificarlo a mano).
- Pezzi di frizione e cambio: come sopra, con `blender/cambio.py` e `game/dati/cambio.json`.
- Pedale, leva e cavi: come sopra, con `blender/comandi.py` e `game/dati/comandi.json`. Un cavo non si allunga: la lunghezza e' di catalogo.
- Impianto elettrico: posizioni e connettori in `blender/elettrico.py`, percorsi trovati da `strumenti/percorsi_elettrici.py`, schema in `game/dati/schema_elettrico.json`. Se si aggiunge un pezzo vicino ai cavi rilanciare i percorsi (coi nomi dei cablaggi stende solo quelli). Dopo i percorsi rigenerare anche `tappeto_pavimento` e `passaruota_post`, che ne seguono il tragitto. I sensori avvitati nei getti hanno la posizione in `motore.py` o `cambio.py`: il foro e il sensore usano gli stessi numeri.
- Radiatore, manicotti e vaschetta: come sopra, con `blender/raffreddamento.py` e `game/dati/raffreddamento.json`. Anche i manicotti hanno lunghezza di catalogo.
- Serbatoio, pompa e tubi della benzina: come sopra, con `blender/alimentazione.py` e `game/dati/alimentazione.json`.
- Impianto di scarico: come sopra, con `blender/scarico.py` e `game/dati/scarico.json`.
- Traverse, staffe, supporto batteria e pianale: come sopra, con `blender/scocca.py` e `game/dati/scocca.json`. Dopo ogni modifica ristendere i cavi elettrici.
- Parafanghi, cofano, griglia e paraurti: come sopra, con `blender/carrozzeria.py` e `game/dati/carrozzeria.json`. Lamiere curve con `guscio`.
- Filtro aria e riscaldamento: come sopra, con `blender/aria.py` e `game/dati/aria.json`.
- Climatizzatore: come sopra, con `blender/clima.py`, `clima_forme.py` e `game/dati/clima.json`. Fisica del gas in `clima_gas.gd` e `tests/clima_gas.py` (cambiarle insieme). In `lavori.json` `servono` dice a mano quali passi vengono prima. E' la versione col clima: i pezzi che sostituisce sono in `AL_POSTO_DI`. Fili: `blender/clima_fili.py`, poi `strumenti/percorsi_clima.py`, poi `cablaggio_clima`; si ristendono se si sposta qualcosa li' vicino.
- Plancia, condotti e traversa: come sopra, con `blender/plancia.py` e `game/dati/plancia.json`. Il pezzo si chiama `rivestimento_plancia`.
- Scocca dell'abitacolo, porte e interni: come sopra, con `blender/cellula.py`, `porte.py`, `interni.py` e i loro json; superfici comuni in `blender/superfici.py`. Pannelli di lamiera con `scatolato`.
- Tergicristallo e lavavetri davanti: come sopra, con `blender/tergi.py` e `game/dati/tergi.json`. I bracci seguono il parabrezza: se cambia, rifarli.
- Portellone (serratura, molle a gas, tergilunotto, fili): posizioni in `blender/portellone_comune.py`, montate da `porte.py`.
- Schema elettrico: i nomi dei nodi valgono per tutte le tavole, mai riusarne uno per sbaglio.
- Diagnosi: guasti e prove in `game/dati/diagnosi.json`, conti in `paziente.gd` e `tests/paziente.py` (cambiarli insieme). Ogni pezzo o circuito nuovo che si guasta va aggiunto anche li'. Dopo, cancellare `game/test/attesi_diagnosi.json` e rilanciare `tests/test_diagnosi.py`.
- Strumenti elettronici: `docs/STRUMENTI.md`. Un parametro nuovo di `Paziente` che si vedrebbe in un'onda va aggiunto in `segnali.gd`; ogni codice nuovo vuole il suo consiglio in `game/dati/strumenti.json`. Poi `solo_strumenti.gd`.
- Attrezzi e modalita' Lavora: `docs/parti/attrezzi.md`. Le viti di un passo le trova da solo `Bulloneria`; un passo nuovo che vuole un attrezzo speciale va in `game/dati/lavori.json`. Ogni vite nuova ha `chiave` (o `impronta`) e `serraggi` nella scheda. Dopo, lanciare `solo_lavoro.gd`. Prove rapide per gruppo: `game/test/solo_*.gd` (`solo_schede` modelli e testi, `solo_viste` tutti i pulsanti).
- Cavi, caduta di tensione e giunte: `docs/CAVI.md`, dati in `game/dati/cavi.json`, prova `solo_cavi.gd`.
- Lezioni di diagnosi elettronica: `game/dati/scuola_elettrica.json`, prova `solo_elettrica.gd`. Cambiando un circuito o un'onda rilanciarla: i testi dicono i valori che si leggono.
- Lezioni di Impara: `docs/IMPARA.md`. Un passo nuovo o cambiato in una vista usata da una lezione vuole il suo testo in `game/dati/scuola.json`; poi lanciare `solo_scuola.gd`. Teoria: `game/dati/teoria.json` e `disegno_teoria.gd`, prova `solo_teoria.gd`; i conti dei disegni prendono le quote dalle schede. Diagnosi meccanica: `scuola_meccanica.json`; se cambia l'esito di una prova in `diagnosi.json` rilanciare `solo_elettrica.gd`.
- Suoni: `docs/SUONI.md`. Un guasto nuovo che fa rumore vuole la sua regola in `game/dati/suoni.json`.
- Casi difficili ed esame: `docs/CASI.md`. Cambiato un guasto di `diagnosi.json` usato in `casi.json`, rilanciare `tests/test_casi.py` e `solo_casi.gd`.
- `Smontaggi` e' prudente: se un passo si puo' saltare, dirlo in `non_serve` di `game/dati/lavori.json`.
- Materiali realistici: `game/script/libreria_materiali.gd` sceglie texture e usura dal nome del materiale nel GLB. Mai mettere texture nuove nei GLB. Cambiata la forma di un pezzo gia' rifatto, rilanciare `strumenti/campi.py <id>`. Regole in `docs/GRAFICA.md`.
- Importare `bpy` prima di `bmesh`.
- Assegnare i materiali con `comune.vesti` dopo le booleane, che lasciano slot vuoti.
- `tests/misure.py` separa i solidi per materiale. Ogni nuovo pezzo ha anche test di accoppiamento coi vicini.
- Se un test di accoppiamento fallisce, correggere la quota stimata, non la tolleranza.
- Pezzi fusi: `come_fusione` per il grezzo, poi le lavorazioni con `sottrai`, infine `chiudi`. Mai utensili con facce sullo stesso piano: prolungarli oltre.
- `controllo` per i pezzi da misurare, `ispezione` per quelli da valutare a vista.
- La scheda contiene anche `controllo` (misura e diagnosi) e `mostra` (quote nel pannello).

## Screenshot del gioco senza schermo

`GODOT=... strumenti/foto.sh nome_file --vista=pinza_freno_ant --variante=usata --azione`

Le viste sono in `PEZZI` (`game/script/visore.gd`). In `montati`, ogni `--azione` avanza di un passo dello smontaggio; `--passi=N` ne fa N, `--sinistra` mostra l'altro lato. Nelle viste di tutta l'auto `--salta=N` fa N passi senza animazioni: molto piu' veloce. `--angolo=giro,inclinazione` e `--mira=x,y,z,distanza` (metri, coordinate della scena) spostano la camera.
Lanciare prima `strumenti/test.sh`, che importa i modelli nuovi.
Senza scheda grafica serve `mesa-vulkan-drivers`. Opzioni utili: `--mira=x,y,z,distanza`, `--scatta=/percorso.png` (piu' foto in un lancio), `--fotogrammi=5` (prove veloci), `--grafica=leggera`, `--solo_pezzo`.
