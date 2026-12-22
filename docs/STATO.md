# Stato del progetto

Aggiornato: 22 dicembre 2026

## Decisioni prese

- Auto: Fiat Panda (169) 1.2 8v. Gioco autonomo in Godot, non una mod di Wrench o CMS.
- Si completa un gruppo alla volta, sempre giocabile.
- Primo gruppo: ruota e freno anteriore.

## Gruppo 1: ruota e freno anteriore

| Componente | Stato |
|---|---|
| Disco freno | Fatto, 7 quote da verificare |
| Pastiglie | Fatto, 9 quote da verificare |
| Pinza, pistoncino e perno di guida | Fatto (sinistra), 23 quote da verificare |
| Supporto pinza, viti, perno inferiore e coppiglia | Fatto (sinistra), 23 quote da verificare |
| Tubo flessibile e raccordo | Fatto, 10 quote da verificare |
| Mozzo, cuscinetto (ABS) e viti disco | Fatto, 17 quote da verificare |
| Bulloni ruota | Fatto, 1 quota da verificare |
| Cerchio e pneumatico | Fatto, 13 quote da verificare |
| Smontaggio completo del gruppo | Fatto (sinistra): 20 passi tra smontaggio e rimontaggio |
| Lato destro speculare | **Prossimo** |

## Gruppi successivi

Motore, trasmissione, sospensioni e sterzo, impianti, carrozzeria e interni, diagnosi completa.

## Questioni aperte

- Verificare sul pezzo reale: flangia, campana, piste e fori di fissaggio del disco.
- Coppia dei bulloni ruota: 98 Nm (cataloghi e guida attuale), 86 Nm per i cerchi in acciaio (articolo Autodoc) o 120 Nm (vecchio PDF). Il libretto Fiat non la riporta nelle parti lette. Da confermare sul manuale.
- Viti del supporto: corrette da M12 (stima) a M10x1,25, da confermare. Coppia 55, 57, 60, 70 o 75 Nm secondo la fonte.
- Forma del supporto ricavata dai pezzi vicini e da foto: servono misure o foto del pezzo vero.
- Impianto scelto: Bendix (pastiglie WVA 21436). Alcuni cataloghi elencano per la 169 anche pastiglie Bosch diverse (123 x 51,7 mm): sull'auto vera controllare la pinza.
- Guarnizione minima 2 mm: dato di un rivenditore, da confermare sul manuale.
- Raggi di montaggio di pastiglie (101,5 mm) e pistoncino (98 mm) stimati: rivederli con il supporto.
- Peso della pinza: 2,25 kg calcolati, 1,5-2,14 kg secondo i rivenditori. Pesarne una vera.
- Manca la pinza destra: e' speculare, si genera quando il gruppo sinistro e' completo.
- Non modellati: condotti interni dell'olio, cuffia del pistoncino che si allunga, cappuccio dello spurgo.

## Fonte ufficiale

Libretto Fiat 603.81.222 (luglio 2007): https://aftersales.fiat.com/eLumData/IT/00/169_PANDA/00_169_PANDA_603.81.222_IT_01_07.07_L_LG/00_169_PANDA_603.81.222_IT_01_07.07_L_LG.pdf
Usato per cerchi, gomme, pressioni, usura e cambio ruota (pp. 126-131, 170-171, 184-186). Contiene anche fluidi, motore, sospensioni e freni: consultarlo per ogni nuovo gruppo.
Il freno posteriore e' a tamburo.

## Appunti per il montante

- **SKF VKBA 3540 e' il gruppo mozzo POSTERIORE**, non usarlo davanti. Anteriore con ABS: SKF VKBA 3577 (66x35x33), senza ABS VKBA 1401.
- Serve l'anello elastico che ferma il cuscinetto. Orecchie del supporto a 100 mm di interasse, 43 mm dall'asse (misurate in foto, +-4 mm).
- Dado semiasse: chiave 32, 185 Nm, ribadito. Sensore ABS: esagono incassato 5, 4 o 7 Nm. Montante-ammortizzatore 75 Nm. Testa sferica 32 Nm. Tutte dalle guide Autodoc, da confermare.
- Il perno di guida nel supporto ha ancora un filetto solo estetico (foro largo).

- Staffa del tubo sull'ammortizzatore e staffa sulla scocca: aggiornare `GOMMINO` e `SCOCCA` in `freno_anteriore.gd`.

## Repo GitHub

Non ancora creata: l'utente deve aprirla da github.com/new (`panda-169-simulator`, privata, vuota). Poi collegarla e fare push.
- Alcuni cataloghi elencano per la 169 anche un disco ventilato 240x20: dipende dalla versione, controllare dal telaio.
