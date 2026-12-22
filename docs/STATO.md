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
| Pinza e pistoncino | **Prossimo** |
| Supporto pinza e viti | Da fare |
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
- Raggio di montaggio delle pastiglie (101,5 mm) stimato: rivederlo con la pinza.

## Appunti per la pinza

- Brembo elenca per la 1.2 una pinza Bendix a un pistoncino da 48 mm:
  https://www.bremboparts.com/europe/en/catalogue/fiat-panda-169-1-2-169-axb11-169-axb1a/000017628-1
- Fori delle pastiglie: 5 mm a 101,2 mm di interasse. Capire dalle foto che cosa ci passa.
- Il gioco ha gia' `FrenoAnteriore` (disco e pastiglie a contatto): la pinza va aggiunta li'.

## Repo GitHub

Non ancora creata: l'utente deve aprirla da github.com/new (`panda-169-simulator`, privata, vuota). Poi collegarla e fare push.
- Alcuni cataloghi elencano per la 169 anche un disco ventilato 240x20: dipende dalla versione, controllare dal telaio.
