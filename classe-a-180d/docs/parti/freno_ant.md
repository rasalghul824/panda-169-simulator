# Freno anteriore

Vista `freno_anteriore`, 40 passi con la ruota (`ruota_ant.md`), due lati. Posti e strade di uscita: `game/dati/freno_ant.json`, letto da Blender, prove e gioco. Sagome comuni: `blender/freno_ant.py`.

## Da catalogo

- **Pastiglie** WVA 22988/22989: 134 x 72 e 134 x 63, spesse 19. Il modello del set pesa 2,10 kg, Ferodo dice 2,1.
- **Pinza**: un pistoncino da 60, ghisa, disco 305 x 28, davanti all'asse.
- **Mozzo**: flangia 148, corpo 95, larghezza 74, fori M14x1,5 su 112, scanalato 32, quattro viti. Modello 3,76 kg, ContiTech 3,53.
- **Tubo** A 247 420 00 48: TRW 575 mm, femmina M10x1 verso la scocca, **occhiello con vite forata M12x1** sulla pinza.
- **Sensore giri** A 247 905 00 00: 75,5 x 28 x 14, due contatti, senza cavo, legge i 96 poli del mozzo.
- **Spia pastiglie**: c'e', solo davanti, 93 mm, una per asse.

## Le fonti non concordano

- **Marca dell'impianto**: TRW, Budweg, NTY e Brembo dicono CBI (Chassis Brakes); Ferodo dice TRW; NTY per il disco da 28 dice Bosch. Aperto.
- **Viti**: il forum da' due misure per tutte. Scelte M12 (120 Nm) per il supporto e M8 (30 Nm) per la pinza; se sono M14 e M10 le coppie cambiano: 80 Nm + 45 gradi e 65 Nm. Nel gioco sono "da confermare".
- **Pastiglie**: quale delle due sia l'interna non e' scritto. Qui la piu' alta e' interna, perche' fuori toccherebbe la campana.
- **Tubo**: stesso codice, lunghezze 575, 595, 610 e 615. Forse misurano punti diversi. Scelta la TRW. Il 550 con due filetti e' scartato: non e' in elenco per questa versione.
- **Spia, quale ruota**: destra per un forum della Classe A e per un ricambio Febi della 177.003; sinistra per un articolo generico. Scelta la destra, `da_confermare`.
- **Peso della pinza**: FTE dice 4,25 kg senza dire se col supporto. Modello: pinza 2,7, supporto 1,8.

## Stimato

Forma di pinza, supporto, perni, cuffie e ali delle pastiglie: nessun disegno quotato trovato. Teste delle viti (13, 18, T30): potrebbero essere Torx. Minimo dell'attrito, 3 mm: numero di gioco.

Del passo 1c sono stimati: dove si attacca il tubo sulla pinza e che strada fa, le due staffe (rifatte al 2a), dove sta il sensore sul montante e la sua aria (1 mm), misura e viti del parapolvere (la forma a C e i tre attacchi vengono da una foto), forma della spia e suo posto nella pastiglia, sfere del cuscinetto (due file da 16, 10 mm).

**Coppie non trovate**: vite forata, raccordo, viti di sensore e parapolvere. Il gioco usa un ordine di grandezza e lo dice.

## Controllato sul modello

- Il tubo segue la pinza dalla sede al gancio, 41 posizioni: teso al massimo al 92 %, curva piu' stretta 47 mm, nessun contatto. Con la ruota montata resta entro raggio 168 (il cerchio ha 188).
- Il gancio e' stato spostato in alto: dov'era prima il tubo non arrivava.
- La punta del sensore sta a 1 mm dall'anello magnetico e lo copre.
- Da nuova l'attrito copre la spia; a pastiglia finita il disco la tocca.
- Il parapolvere piegato sfiora il disco, quello dritto sta a 5 mm.
- `tests/tubo.py` rifa' in Python la curva di `tubo_flessibile.gd`: cambiarli insieme.

## Semplificato o mancante

- Cavi e spine lato auto di sensore e spia: passo 18.
- Tubo rigido: solo uno spezzone. Il resto al passo 6.
- Lo spurgo si legge nella lezione, non si fa: passo 6.
- Il tubo ora e' provato anche con sterzo e molleggio: `sospensione_ant.md`. Il collo dell'occhiello va ricontrollato con la semiasse (2c).
- Lo spaccato del cuscinetto e' una variante del pezzo Mozzo. Il mozzo si smonta al passo 2c.
- `montante_ant` ha la forma presa da una foto; la bugna del sensore e' in un posto stimato. In foto c'e' una finestra in basso e avanti: forse il sensore sta li'. `colonna_montante` non e' dell'auto: via al 2b. I pezzi "usurati" sono tutti vecchi insieme; nei clienti e' rotto solo quello giusto.

## Guasti

Disco consumato, pastiglie finite, perno piantato, tubo gonfio, sensore giri sporco, filo della spia rotto, parapolvere piegato.

![Nuovo](../img/freno_nuovo.jpg)
![Usato](../img/freno_usato.jpg)
![Pinza appesa](../img/freno_pinza_appesa.jpg)
![Tubo e spia](../img/tubo_e_spia.jpg)
![Parapolvere e sensore](../img/parapolvere_montato.jpg)
![Cuscinetto aperto](../img/cuscinetto_spaccato.jpg)
![Sensore giri sporco](../img/sensore_giri.jpg)
