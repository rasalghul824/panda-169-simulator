# Freno anteriore

Vista `freno_anteriore`, 18 passi, due lati. Posti e strade di uscita: `game/dati/freno_ant.json`, letto da Blender, prove e gioco. Sagome comuni: `blender/freno_ant.py`.

## Da catalogo

- **Pastiglie** WVA 22988/22989: 134 x 72 e 134 x 63, spesse 19. Il modello del set pesa 2,10 kg, Ferodo dice 2,1.
- **Pinza**: un pistoncino da 60, ghisa, disco 305 x 28, davanti all'asse.
- **Mozzo**: flangia 148, corpo 95, larghezza 74, fori M14x1,5 su 112, scanalato 32, quattro viti. Modello 3,76 kg, ContiTech 3,53.

## Le fonti non concordano

- **Marca dell'impianto**: TRW, Budweg, NTY e Brembo dicono CBI (Chassis Brakes); Ferodo dice TRW; NTY per il disco da 28 dice Bosch. Aperto.
- **Viti**: il forum da' due misure per tutte. Scelte M12 (120 Nm) per il supporto e M8 (30 Nm) per la pinza; se sono M14 e M10 le coppie cambiano: 80 Nm + 45 gradi e 65 Nm. Nel gioco sono "da confermare".
- **Pastiglie**: quale delle due sia l'interna non e' scritto. Qui la piu' alta e' interna, perche' fuori toccherebbe la campana.
- **Peso della pinza**: FTE dice 4,25 kg senza dire se col supporto. Modello: pinza 2,7, supporto 1,8.

## Stimato

Forma di pinza, supporto, perni, cuffie e ali delle pastiglie: nessun disegno quotato trovato. Teste delle viti (13, 18, T30): potrebbero essere Torx. Minimo dell'attrito, 3 mm: numero di gioco.

## Semplificato o mancante

Tubo, sensore giri, parapolvere, spia delle pastiglie: passo 1c. Nel cuscinetto non si vedono le sfere. `montante_ant` e' **provvisorio e inventato**, `cavalletto_freno` non e' dell'auto: via al passo 2. I pezzi "usurati" sono tutti vecchi insieme; nei clienti e' rotto solo quello giusto.

## Guasti

Disco consumato, pastiglie finite, perno piantato.

![Nuovo](../img/freno_nuovo.jpg)
![Usato](../img/freno_usato.jpg)
![Pinza appesa](../img/freno_pinza_appesa.jpg)
![Con gli attrezzi](../img/lavora.jpg)
