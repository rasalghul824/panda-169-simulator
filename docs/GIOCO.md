# Il gioco: officina coi clienti

Arriva un cliente con un sintomo. Si fa la diagnosi, si ordina il pezzo, si smonta e si rimonta con gli attrezzi, si prova l'auto, si incassa.

![Il menu](img/gioco_menu.jpg)
![L'officina](img/gioco_officina.jpg)
![Ordinare un pezzo](img/gioco_ordina.jpg)
![Al lavoro](img/gioco_lavora.jpg)
![Il conto](img/gioco_conto.jpg)

## Come si gioca

1. **Nuova partita**: tre clienti alla porta. Le stelle dicono quanto e' lungo il lavoro. Al massimo tre auto insieme.
2. **Diagnosi**: le stesse prove di sempre, ma sull'auto del cliente. Il tempo passa davvero.
3. **Ordina**: il pezzo si paga subito e arriva dopo un'ora e mezza, quattro ore o il giorno dopo. Mai montato, si rende al 60%.
4. **Lavora**: solo i passi che servono a quel pezzo. A meta' strada, "Monta il pezzo nuovo". Le auto oltre 150.000 km hanno le viti arrugginite.
5. **Collaudo**: dice se il difetto e' sparito e quali viti non sono a posto. Pezzo sbagliato: si torna alla diagnosi e lo si e' pagato.
6. **Consegna**: conto, reputazione, spiegazione del guasto.

**Impara** insegna le procedure passo per passo: `docs/IMPARA.md`.

**Officina libera** e' il gioco di prima, senza soldi. Anche li' un lavoro cominciato con "Lavora" si riprende dal menu.
Si salva da solo a ogni passo.

## Le regole

| Cosa | Quanto | Da dove |
|---|---|---|
| Tariffa oraria | 40,96 €, da -15% a +15% con la reputazione | media delle officine AsConAuto 2026 |
| Prezzo dei pezzi | `game/dati/listino.json` | 18 con fonte, gli altri stimati e segnati cosi' nel gioco |
| Sconto del ricambista 20%, reso 60%, spese 45 € al giorno, interessi 1% al giorno sotto zero, 1500 € per cominciare | | stimati |
| Ore pagate dal cliente | prove che bastano + smontaggio, a sei minuti per volta | stimate: 2 minuti a passo, 1,5 a vite, all'andata e al ritorno |
| Pezzo sbagliato | lo paghi tu, reputazione -3 | |
| Vite non a posto | 15 € l'una (massimo 90), reputazione -2 | stimato |
| Ritardo | -10% al giorno (massimo 30), reputazione -2 al giorno | stimato |
| Lavoro perfetto | reputazione +6 | |

Il cliente paga il lavoro giusto, non le ore perse: andare piano o sbagliare consuma la giornata.

## Come e' fatto

Tutto in `game/script/gioco/`. Prima scena: `scene/gioco.tscn`, cioe' il Visore piu' `Gioco`. Con argomenti dalla riga di comando (`foto.sh`) resta il Visore da solo.

- `Salvataggio`: `user://officina.json` con versione e impronta. Si scrive un file nuovo, lo si rilegge, poi prende il posto del vecchio, che resta come `.copia`. Rovinato: si riparte dalla copia e il guasto resta da parte come `.rovinato`. File di un gioco piu' nuovo: non si tocca. **Cambiando la forma dei dati** alzare `VERSIONE` e aggiungere un gradino in `_porta_avanti`.
- `Carriera`: soldi, orologio, clienti, lavori. Solo regole.
- `Listino`: prezzo con fonte, oppure stimato dall'inizio del nome, oppure dal gruppo.
- `Smontaggi`: come si arriva a un pezzo. Nessun elenco: fa scorrere ogni vista e guarda chi sparisce a ogni passo, poi torna indietro e tiene solo i passi che toccano o coprono qualcosa che si deve muovere. Risultato in `game/dati/smontaggi.json`.
- `Gioco`: apre la vista giusta coi soli passi del lavoro, mette il pezzo rovinato e poi quello nuovo, mette da parte e riprende lo smontaggio vite per vite.
- `DiagnosiCliente`: `DiagnosiAuto` sull'auto del cliente. `PagineGioco`: le pagine. `Prestazioni`: vedi sotto. Testi della guida: `game/dati/guida.json`.

Agganci: cinque in `visore.gd` (cercare `gioco`), uno in `lavoro.gd` (`_del_lavoro`).

## Aggiungere cose

- **Un guasto** in `diagnosi.json`: e' gia' un lavoro, col suo tempo e il suo prezzo.
- **Un pezzo**: ha gia' un prezzo stimato. Trovata una fonte, metterlo in `prezzi` con la voce in `fonti`.
- **Passi nuovi in una vista**: lanciare `solo_gioco.gd`, rifa' `smontaggi.json` da solo; metterlo nel commit.

## Prestazioni

- I pezzi divisi per materiale (`Parte.separa`) tengono le forme semplificate per quando sono lontani. Triangoli disegnati a 1200x540: Porte da 4,17 a 0,70 milioni, Elettrico da 1,43 a 0,59, Cambio da 2,02 a 1,31, Motore da 1,50 a 0,98.
- Cambiando vista si liberano le mesh usate da `Accesso`: prima restavano per sempre, 100 MB a vista.
- `Prestazioni`, solo su telefono e browser: finezza del 3D da 50 a 100% secondo la velocita', forme semplici, fermo quando non cambia niente (batteria), materiali vecchi liberati oltre 400 MB.
- **Non misurate su un telefono vero**: i fotogrammi al secondo si leggono nel pannello.

## APK di prova per Android

`GODOT=... strumenti/apk.sh /cartella`: spiega in testa che cosa serve. 64 bit (arm64), Android 7 o piu' nuovo, circa 340 MB.
La chiave di firma nasce in `~/.officina_panda`, fuori dalla repo. Con la stessa chiave un APK nuovo si installa sopra e la partita resta; con un'altra bisogna prima disinstallare.

## Prove

- `solo_gioco.gd` (circa un minuto e mezzo): salvataggi rovinati in sei modi, regole, e un cliente per ogni vista servito da un giocatore automatico, uno su due chiudendo il gioco a meta'. `-- tutti` serve ogni guasto (otto minuti), `-- nome` uno solo.
- `foto_gioco.gd`: foto delle pagine a misura di telefono.

## Non fatto

- **Tredici guasti su 120 senza smontaggio**, perche' nessuna vista toglie quel pezzo: cavo di massa, masse dei fendinebbia e del fanale, interruttore dello stop, filo del clacson, motorino del tergicristallo, rete delle centraline, interruttore inerziale, termostato, sensore ABS dietro, boccola dell'assale, lampada del retronebbia, pianale. Li' la riparazione e' un pulsante e 60 minuti stimati. Lo stesso vale se si ordinano per sbaglio motorino d'avviamento, clacson, centralina motore, gruppo ABS, freccia laterale o scontrino del portellone. Appena una vista avra' il passo, funzionera' da sola. L'elenco aggiornato lo stampa `solo_gioco.gd`.
- Si lavora sempre sul lato destro, anche quando il guasto e' a sinistra.
- Un guasto per auto, come nella diagnosi.
- Niente suoni nei menu, niente attrezzi da comprare.
