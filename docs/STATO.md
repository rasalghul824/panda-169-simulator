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
| Supporto pinza, viti, perno inferiore e coppiglia | **Prossimo** |
| Tubo flessibile e raccordo | Da fare |
| Mozzo e viti di fissaggio disco | Da fare |
| Bulloni ruota | Da fare |
| Cerchio e pneumatico | Da fare |
| Smontaggio completo del gruppo | Da fare |

## Gruppi successivi

Motore, trasmissione, sospensioni e sterzo, impianti, carrozzeria e interni, diagnosi completa.

## Questioni aperte

- Verificare sul pezzo reale: flangia, campana, piste e fori di fissaggio del disco.
- Coppia dei bulloni ruota: 98 Nm da catalogo, da confermare sul manuale.
- Impianto scelto: Bendix (pastiglie WVA 21436). Alcuni cataloghi elencano per la 169 anche pastiglie Bosch diverse (123 x 51,7 mm): sull'auto vera controllare la pinza.
- Guarnizione minima 2 mm: dato di un rivenditore, da confermare sul manuale.
- Raggi di montaggio di pastiglie (101,5 mm) e pistoncino (98 mm) stimati: rivederli con il supporto.
- Peso della pinza: 2,25 kg calcolati, 1,5-2,14 kg secondo i rivenditori. Pesarne una vera.
- Manca la pinza destra: e' speculare, si genera quando il gruppo sinistro e' completo.
- Non modellati: condotti interni dell'olio, cuffia del pistoncino che si allunga, cappuccio dello spurgo.

## Appunti per il supporto

- Perno inferiore: lavora nella forcella della pinza (x = +56..65 mm, z = 26..37 mm nel sistema della pinza) ed e' fermato da una coppiglia a R.
- Il perno di guida si avvita nel supporto dal lato interno: la punta filettata sta appena dentro il disco.
- Ridex 1009C0081 e' un "Bremssattelhalter" per la 169, Budweg 382446-1 il supporto per disco 240x11. Interasse fori della pinza indicato: 100 mm.
- Coppia viti del supporto: 55 Nm (guida Autodoc), 60 Nm (forum Fiat). Chiave 17 secondo un proprietario. Da confermare sul manuale.
- Nel gioco `FrenoAnteriore.PUNTA_PERNO` e `PASSI` in `visore.gd` vanno completati: coppiglia, perno, apertura.
- Procedura completa: https://club.autodoc.co.uk/manuals/how-to-change-front-brake-pads-on-fiat-panda-169-replacement-guide-10107 (bulloni ruota 98 Nm, a croce)

## Repo GitHub

Non ancora creata: l'utente deve aprirla da github.com/new (`panda-169-simulator`, privata, vuota). Poi collegarla e fare push.
- Alcuni cataloghi elencano per la 169 anche un disco ventilato 240x20: dipende dalla versione, controllare dal telaio.
