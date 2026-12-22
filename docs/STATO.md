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
| Smontaggio completo del gruppo | Fatto: 28 passi tra smontaggio e rimontaggio, piu' 12 al banco per la molla |
| Altro lato, speculare | Da fare dopo aver deciso il lato (vedi sotto) |

## Gruppo 2: sospensione anteriore

| Componente | Stato |
|---|---|
| Montante e anello elastico | Fatto (destro), 23 quote da verificare |
| Ammortizzatore, bulloni e dadi | Fatto (destro), 27 quote da verificare |
| Molla, piattello, cuscinetto e supporto superiore, tampone, cuffia, dadi, scodellino, duomo | Fatto, 34 quote da verificare |
| Semiasse con dado da 32 | **Prossimo** |
| Testa sferica e braccio, testina dello sterzo, sensore ABS, barra stabilizzatrice, parapolvere | Da fare: servono per togliere davvero il montante |

## Lato: da decidere

**Il gruppo modellato e' geometricamente quello DESTRO, ma le schede dei pezzi del freno dicono "sinistro".**
Nelle foto Autodoc (ruota destra: il paraurti e' a destra della ruota) la pinza sta davanti all'asse, il perno di guida in alto, la testina dietro. Anche Budweg scrive "davanti all'asse".
Nel modello, con la guida in alto e la ruota verso chi guarda, la pinza sta a destra: e' la ruota destra. Montante e ammortizzatore sono stati fatti cosi' per combaciare.
Restano da correggere `lato` e codici OEM di pinza, supporto, pistoncino e perno di guida: quelli scritti ora (77364841, Budweg 382446-1) sono del ricambio sinistro. In alternativa si specchia tutto.

## Gruppi successivi

Motore, trasmissione, resto di sospensioni e sterzo, impianti, carrozzeria e interni, diagnosi completa.

## Questioni aperte

- Verificare sul pezzo reale: flangia, campana, piste e fori di fissaggio del disco.
- Coppia dei bulloni ruota: 98 Nm (cataloghi e guida attuale), 86 Nm per i cerchi in acciaio (articolo Autodoc) o 120 Nm (vecchio PDF). Il libretto Fiat non la riporta nelle parti lette. Da confermare sul manuale.
- Viti del supporto: corrette da M12 (stima) a M10x1,25, da confermare. Coppia 55, 57, 60, 70 o 75 Nm secondo la fonte.
- Forma del supporto ricavata dai pezzi vicini e da foto: servono misure o foto del pezzo vero.
- Impianto scelto: Bendix (pastiglie WVA 21436). Alcuni cataloghi elencano per la 169 anche pastiglie Bosch diverse (123 x 51,7 mm): sull'auto vera controllare la pinza.
- Guarnizione minima 2 mm: dato di un rivenditore, da confermare sul manuale.
- Raggi di montaggio di pastiglie (101,5 mm) e pistoncino (98 mm) stimati: rivederli con il supporto.
- Peso della pinza: 2,25 kg calcolati, 1,5-2,14 kg secondo i rivenditori. Pesarne una vera.
- Manca il lato opposto: e' speculare, si genera quando il gruppo e' completo.
- Non modellati: condotti interni dell'olio, cuffia del pistoncino che si allunga, cappuccio dello spurgo.

- Alcuni cataloghi elencano per la 169 anche un disco ventilato 240x20: dipende dalla versione, controllare dal telaio.

## Fonte ufficiale

Libretto Fiat 603.81.222 (luglio 2007): https://aftersales.fiat.com/eLumData/IT/00/169_PANDA/00_169_PANDA_603.81.222_IT_01_07.07_L_LG/00_169_PANDA_603.81.222_IT_01_07.07_L_LG.pdf
Usato per cerchi, gomme, pressioni, usura e cambio ruota (pp. 126-131, 170-171, 184-186). Contiene anche fluidi, motore, sospensioni e freni: consultarlo per ogni nuovo gruppo.
Il freno posteriore e' a tamburo.

## Come e' fatta la gamba nel gioco

- `GambaMolleggiata` (game/script) contiene ammortizzatore, molla e testa: la usano sia `montati` sia `banco`.
- I pezzi alti hanno l'origine sullo spallamento dello stelo, dove comincia il filetto.
- La molla ha una forma chiave `compressa`: 0 = libera (357 mm), 1 = al banco (225). Montata a ruota sollevata: 264,5 mm.
- **Lo stelo e' sempre tutto esteso**: vale per l'auto sui cavalletti. Per l'auto a terra (stelo dentro di circa 60 mm) serve ancora farlo scorrere, con cuffia e tubo freno che seguono.
- I pulsanti sono divisi in `GRUPPI` (game/script/visore.gd): ogni nuovo pezzo va aggiunto sia a `PEZZI` sia a un gruppo.

## Appunti per la semiasse e lo sterzo

- **SKF VKBA 3540 e' il gruppo mozzo POSTERIORE**, non usarlo davanti. Anteriore con ABS: SKF VKBA 3577 (66x35x33), senza ABS VKBA 1401.
- Dado semiasse: chiave 32, 185 Nm, ribadito. Sensore ABS: esagono incassato 5, 4 o 7 Nm. Testa sferica 32 Nm, testina 40 Nm. Tutte dalle guide Autodoc, da confermare.
- Fori gia' pronti sul montante: testina (conico, 125 mm dietro l'asse), testa sferica (morsetto, 82 mm sotto l'asse), sensore ABS.
- Il perno di guida nel supporto ha ancora un filetto solo estetico (foro largo).
- Staffa del tubo sulla scocca: posizione provvisoria, `SCOCCA` in `freno_anteriore.gd`.

## Repo GitHub

https://github.com/rasalghul824/panda-169-simulator, ramo `main`. Dopo ogni pezzo finito: test, commit e push.
