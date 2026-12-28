# Sospensione anteriore: la gamba molleggiata

Passo 2a, completato al 2b: braccio, barra e bielletta stanno in `braccio_ant.md`. Due viste: `sospensione_anteriore` (28 passi, la gamba si toglie dall'auto) e `gamba_ant` (14 passi, si apre al banco). Posti: `game/dati/sospensione_ant.json`. Codice comune col freno: `game/script/avantreno.gd`.

Schema MacPherson. L'ammortizzatore entra in un morsetto del montante, stretto da una vite sola. In alto ci sono molla, cuscinetto, supporto e tre viti nel duomo.

## Da catalogo (nomi in `FONTI.md`)

- **Ammortizzatore**: Monroe G8668 destro, G8669 sinistro, aperto e valido per la 177.010, 4,26 kg. Stelo 22 (Sachs). Morsetto 55 (Bilstein, pagina della Classe B W247).
- **Supporto** A 247 323 00 20: 166 x 145,5 x 56,5, foro 15,5, tazza 63, tre fori M10x1,5 a 105 e 138 mm.
- **Cuscinetto**: 119,5 x 71,5 x 27, circa 100 g. **Tampone** febi 177818: 85 x 62, 65 g. **Cuffia**: 200 mm, 70 e 92, 77 g.
- **Montante** A 247 332 02 00: 2 kg, alluminio, forma da una foto del negozio della casa. L'elenco di quella pagina nomina CLA, GLA e GLB, non la 177.010.

## Le fonti non concordano

- **Lunghezza dell'ammortizzatore**: 548 aperto e 382 chiuso per un Bilstein, senza dire per quale assetto. Il modello ha una lunghezza stimata.
- **Molla**: Sachs 406 x 148 x 12; Ridex 410 x 147 x 12 e altre da 341 e 331. Per la 177.010 Lesjöfors ha codici diversi per cambio automatico e manuale, senza misure. Quella giusta la dice l'etichetta. Tutta la molla e' `da_confermare`.
- **Cuscinetto**: FAG lo dice strisciante, Monroe a rotolamento. Diametro interno 71,5 o 87,8.
- **Tampone**: febi 177818 vale "senza assetto normale"; l'altro, 177822, e' 70 x 60.

## Stimato

Inclinazione della gamba (12 gradi) e suo posto, distanza del piattello, spire, corsa a terra (75 mm), vite del morsetto, dado dello stelo, forma della staffa del tubo e dove si attacca. Rigidezza calcolata: 18 N/mm. La molla spinge circa 3100 N a ruota alzata e 4400 a terra: torna col peso dell'auto, ripartito 61/39 per ipotesi.

**Coppie non trovate**: dado dello stelo, viti del duomo, vite del morsetto. Il gioco usa 60, 25 e 100 Nm, presi da altre Mercedes (W169, GLC), e lo dice. Non usarli sull'auto.

## Controllato sul modello

- Nessun contatto a ruota alzata, a terra e a 100 mm di corsa, da nuovo e da usato. La gomma passa a 12 mm dalla gamba con 110 mm di corsa.
- Ogni pezzo preme sul successivo: piattello, molla, cuscinetto, supporto, duomo. Il gradino appoggia sul morsetto.
- La gamba esce in basso e in fuori senza toccare niente, col montante abbassato di 130 mm, la bielletta girata via, la sfera staccata e la semiasse sfilata.
- **Tubo del freno** su staffa vera: ruote sterzate di 36 gradi per parte (stimato) e corsa da 0 a 110 mm. Teso al massimo al 93 %, curva piu' stretta 30 mm, nessun contatto. Agganciato alla staffa si strapperebbe abbassando il montante (110 %): il passo "Sgancia il tubo" serve davvero.
- Molla: le spire non si toccano nemmeno a terra.
- `tests/gamba.py` rifa' i conti di `gamba_molleggiata.gd`: cambiarli insieme.

## Semplificato o mancante

- Semiasse e mozzo: `mozzo_semiasse_ant.md`. La semiasse si sfila prima di abbassare il montante e resta legata dietro la gamba.
- `duomo_ant` e' un tratto di scocca inventato: serve a reggere supporto e tubo.
- `staffa_tubo_ant` e' inventata nella forma. Il suo fissaggio non si smonta.
- Il compressore per molle non e' disegnato: si vede solo la molla che si accorcia.
- `gancio_pinza` e' un gancio di filo da officina, appeso alla molla.
- Quando la ruota sale, il duomo scende lungo lo stelo e il telaietto si inclina attorno al duomo (`braccio_ant.md`). L'incidenza non e' modellata.
- Mancano i gommini della molla e il cavo del sensore giri.
- Nei lavori dei clienti il tempo per portare la gamba al banco si conta, ma i suoi passi non si rifanno (`prima` in `lavori.json`).

## Guasti

Ammortizzatore che perde, molla spezzata, cuscinetto del duomo che scatta, supporto ceduto. Esiti e sintomi sono casi tipici, non misure.

![Nuova](../img/sosp_nuova.jpg)
![Usata](../img/sosp_usata.jpg)
![Montante abbassato](../img/montante_abbassato.jpg)
![Al banco](../img/gamba_banco.jpg)
![Montante](../img/montante.jpg)
