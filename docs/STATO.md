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
| Tubo flessibile e raccordo | **Prossimo** |
| Mozzo e viti di fissaggio disco | Da fare |
| Bulloni ruota | Da fare |
| Cerchio e pneumatico | Da fare |
| Smontaggio completo del gruppo | Da fare |

## Gruppi successivi

Motore, trasmissione, sospensioni e sterzo, impianti, carrozzeria e interni, diagnosi completa.

## Questioni aperte

- Verificare sul pezzo reale: flangia, campana, piste e fori di fissaggio del disco.
- Coppia dei bulloni ruota: 98 Nm (cataloghi e guida attuale) o 120 Nm (vecchio PDF Autodoc). Da confermare sul manuale.
- Coppia delle viti del supporto: 55 Nm (guida Autodoc attuale), 60 Nm (forum Fiat), 70 Nm (vecchio PDF Autodoc). Da confermare sul manuale.
- Forma del supporto ricavata dai pezzi vicini e da foto: servono misure o foto del pezzo vero.
- Impianto scelto: Bendix (pastiglie WVA 21436). Alcuni cataloghi elencano per la 169 anche pastiglie Bosch diverse (123 x 51,7 mm): sull'auto vera controllare la pinza.
- Guarnizione minima 2 mm: dato di un rivenditore, da confermare sul manuale.
- Raggi di montaggio di pastiglie (101,5 mm) e pistoncino (98 mm) stimati: rivederli con il supporto.
- Peso della pinza: 2,25 kg calcolati, 1,5-2,14 kg secondo i rivenditori. Pesarne una vera.
- Manca la pinza destra: e' speculare, si genera quando il gruppo sinistro e' completo.
- Non modellati: condotti interni dell'olio, cuffia del pistoncino che si allunga, cappuccio dello spurgo.

## Appunti per il tubo flessibile

- Si avvita nel foro M10x1 della pinza, sul lato -X (vedi `pinza_freno_ant`). Il tubo deve seguire la pinza quando si apre a 75 gradi e quando esce con il supporto.
- Nelle foto della guida si vede un tratto metallico curvo tra pinza e tubo di gomma.
- Procedura completa: https://club.autodoc.co.uk/manuals/how-to-change-front-brake-discs-on-fiat-panda-169-replacement-guide-10108

## Appunti per mozzo e viti disco

- Viti di fissaggio del disco: chiave 12; coppie discordanti (8, 9 o 12 Nm).

## Repo GitHub

Non ancora creata: l'utente deve aprirla da github.com/new (`panda-169-simulator`, privata, vuota). Poi collegarla e fare push.
- Alcuni cataloghi elencano per la 169 anche un disco ventilato 240x20: dipende dalla versione, controllare dal telaio.
