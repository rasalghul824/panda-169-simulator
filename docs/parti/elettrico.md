# Impianto elettrico

Gruppi **Batteria**, **Elettrico**, **Sensori**; viste **Insieme > Elettrico** (tutta l'auto, 34 passi) e **Insieme > Schema** (schema calcolato, tester, 18 tavole, 56 guasti da trovare). In tutto 46 schede, 32 metri di fasci e cavi, 68 connettori, piu' i fili dentro le porte.

Pompa benzina (N40), elettrovalvola dei vapori (L10) e interruttore inerziale (I50) sono nel gruppo Benzina; le sonde lambda (K17, K18) nel gruppo Motore.

![Tutti i cavi](../img/elettrico_auto.png)
![Il circuito dell'iniezione](../img/elettrico_iniezione.png)
![I fari](../img/elettrico_fari.png)
![Batteria staccata](../img/elettrico_batteria.png)
![Fusibili](../img/elettrico_fusibili.png)
![Fendinebbia](../img/elettrico_fendinebbia.png)
![Serrature](../img/elettrico_porte.png)
![Schema: fendinebbia](../img/schema_fendinebbia.png)
![Schema: alzacristalli](../img/schema_alzacristalli.png)
![Schema: serrature](../img/schema_serrature.png)
![Schema: avviamento](../img/schema_avviamento.png)
![Schema: iniezione](../img/schema_iniezione.png)
![Schema: un guasto da trovare](../img/schema_guasto.png)

**Batteria**

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Batteria | lunghezza 207, larghezza 175, altezza 190, tensione 12 | 3 su 7 |
| Vaschetta della batteria | nessuna | 2 su 2 |
| Morsetto positivo | nessuna | 4 su 4 |
| Morsetto negativo | nessuna | 4 su 4 |
| Cavo positivo | nessuna | 2 su 2 |
| Cavo di massa | nessuna | 2 su 2 |
| Cavo dell'alternatore | nessuna | 2 su 2 |
| Centralina fusibili nel vano motore | nessuna | 3 su 3 |
| Fusibile a lama mini | nessuna | 3 su 3 |
| Fusibile maxi | nessuna | 3 su 3 |
| Relè | nessuna | 3 su 3 |
| Cablaggio motore | nessuna | 2 su 2 |
| Cablaggio anteriore | nessuna | 2 su 2 |
| Cablaggio plancia | nessuna | 2 su 2 |
| Cablaggio posteriore | nessuna | 2 su 2 |
| Cablaggio dei fendinebbia | nessuna | 2 su 2 |
| Cablaggio delle porte | nessuna | 2 su 2 |
| Cablaggio di frecce laterali e portellone | nessuna | 2 su 2 |

**Elettrico**

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Centralina motore | nessuna | 4 su 4 |
| Body computer con fusibili | nessuna | 3 su 3 |
| Quadro strumenti | nessuna | 3 su 3 |
| Blocchetto di accensione | nessuna | 2 su 2 |
| Devioguida | nessuna | 2 su 2 |
| Faro anteriore | nessuna | 3 su 3 |
| Lampada H4 | potenza anabbagliante 55, potenza abbagliante 60 | 2 su 4 |
| Fanale posteriore | potenza stop 21, potenza posizione 5 | 3 su 5 |
| Clacson | nessuna | 2 su 2 |
| Motorino del tergicristallo | nessuna | 2 su 2 |
| Pompa lavavetri | nessuna | 2 su 2 |
| Interruttore dell'alzacristallo | nessuna | 2 su 2 |
| Pulsantiera della plancia | nessuna | 3 su 3 |
| Freccia laterale | larghezza 65, altezza 28, profondità 18 | 0 su 3 |
| Lampada WY5W | diametro 10,3, altezza 26,8, potenza 5 | 0 su 3 |
| Lampada PY21W | potenza 21 | 2 su 3 |
| Lampada P21W (retronebbia a sinistra, retromarcia a destra) | potenza 21 | 2 su 3 |

**Sensori**

| Pezzo | Quote da catalogo | Da verificare |
|---|---|---|
| Sensore di temperatura motore | filetto M12x1,5 | 3 su 5 |
| Sensore di pressione e temperatura aria | nessuna | 5 su 5 |
| Interruttore di pressione olio | nessuna | 4 su 4 |
| Sensore di detonazione | nessuna | 5 su 5 |
| Sensore posizione farfalla | nessuna | 2 su 2 |
| Motorino del minimo | nessuna | 2 su 2 |
| Interruttore della retromarcia | nessuna | 4 su 4 |
| Interruttore delle luci di stop | nessuna | 2 su 2 |
| Interruttore del freno a mano | nessuna | 2 su 2 |
| Sensore ABS posteriore | nessuna | 2 su 2 |

## Dalle fonti

- **Codici, fusibili e relè**: manuale Fiat eLearn della 169 (copia su 4cardata.info, leggibile). La pagina letta è quella della 1.1: per la 1.2 benzina ci si aspetta la stessa centralina, da confermare. Nella centralina vano motore: F01 plancia 70 A, F04 ABS 60, F05 servosterzo 60, F06 e F07 ventola 30 e 40, F10 clacson 15, F11 lambda 15, F14 abbaglianti 15, F16 iniezione 7,5, F17 iniezione 10, F18 centralina motore 7,5, F22 pompa 20, F23 blocchetto 20.
- **Avviamento e ricarica (169)**: F23 alimenta il blocchetto H1; in AVV il pin 3 comanda il motorino; l'alternatore ricarica passando dal motorino; il morsetto D+ dà massa al body computer quando non carica.
- **Iniezione**: elenco dei componenti dal manuale della 169; alimentazioni F16, F18, T09 con F17, F11 e F22, pompa a massa attraverso l'inerziale: dal manuale della Lancia Ypsilon 1.2 8v, simile ma da confermare sulla Panda.
- **Presa accendisigari** (E3070): T08, F44, P50, C20. `accendisigari.md`.
- **Ventola dell'abitacolo**: T08, F08, N85, O30, H80, C16. Fonti e ipotesi in `plancia.md`.
- **Fendinebbia** (E2030): il pulsante sulla mostrina H90 manda una massa (C20) al piedino O11 del body computer; con le posizioni accese questo chiude T14 (bobina da F31, sotto chiave). La corrente arriva ai faretti **F15 (sinistro) e F16 (destro)**, massa C11. **F15 e F16 sono sigle dei faretti, non fusibili**: il fusibile e' F30 da 15 A. Nello schema il destro si chiama F16d, perche' F16 e' gia' il fusibile dell'iniezione.
- **Alzacristalli** (E3050): H42 e H43 mandano solo segnali di massa; i rele' sono dentro il body computer, che inverte i due fili del motorino. F47 e F48 da 20 A: quale sia il lato guida il manuale non lo dice, qui F47.
- **Chiusura centralizzata** (E3040): comandano i contatti nella serratura di chi guida (N50) o il telecomando; F38. Con una porta aperta non chiude.
- **Frecce, portellone, tergilunotto, retronebbia, targa e terzo stop** (E2020, E3040, E3021, E2031, E2010, E2021): `portellone.md`.
- **Codici corretti**: il motorino del tergicristallo e' **N15** e la pompa lavavetri **N22** (E3020). Prima qui si chiamavano N50 e N52, ma N50 e' la serratura.
- **Lampade**: H4 60/55 W, P21/5W, P21W, W5W, dal libretto.
- **Batteria a sinistra**, lato guidatore: visto sull'auto. Il libretto la mette a destra coi fusibili accanto: qui i fusibili l'hanno seguita, davanti alla batteria: visto anche questo sull'auto.
- **Sonda a valle**: il manuale elenca K17 "sul catalizzatore" e K18 "sul catalizzatore - 2", senza dire quale sia a monte. Qui K17 e' a monte. Nello schema il suo riscaldatore sta sotto F11 come l'altra: da confermare.
- Le fonti non concordano su: F12 e F13 (10 A nel manuale, 7,5 nel libretto 2007), F23 (blocchetto nel manuale, ABS nel libretto), F42 e F44 (F87 e F85 nel libretto). **I numeri sono cambiati negli anni: vale la legenda sul coperchio della tua auto.**

## Come funziona lo schema

- `game/dati/schema_elettrico.json`: ogni ramo è una fila *nodo, elemento, nodo...*. Si scrive a mano: aggiungere un circuito vuol dire aggiungere una riga.
- `Circuito` (circuito.gd) e `tests/circuito.py` calcolano tensioni e correnti col metodo dei nodi: **stessi conti, cambiarli insieme**. Circa 20 ms per comando.
- Relè, comandi delle centraline, alternatore e fusibili si aggiornano finché nulla cambia più: un corto fa davvero bruciare il fusibile, e quello nuovo brucia di nuovo.
- `richiami` in una tavola: rami di un'altra tavola ridisegnati li' per non perdere il filo (per esempio F31). Il conto li ha una volta sola.
- "Trova il guasto": sintomo raccontato dal cliente, comandi, tester e pinza amperometrica. I colori dei fili spariscono: si trova solo misurando.
- Limiti: corrente continua e sole resistenze; la pompa resta accesa in MAR (sull'auto si ferma dopo due secondi); le frecce restano accese invece di lampeggiare; telecomando, airbag, radio e rete CAN non ci sono; masse di fari e fanali e comandi del body computer semplificati.

## Come sono stesi i cavi

- `blender/elettrico.py`: posizioni dei pezzi e dei connettori (`PORTE`), scrive `game/dati/elettrico.json`.
- `strumenti/percorsi_elettrici.py` legge **tutta l'auto** e trova da solo i percorsi: ogni ramo parte dalla spina e raggiunge il fascio, sta accosto ai pezzi, lontano da scarico, cinghie e ruote, passa la paratia nei fori. Conta i fili e da lì ricava la grossezza. Coi nomi di uno o più cablaggi stende solo quelli e lascia fermi gli altri. Ora gira anche attorno a cellula, porte e interni. Scrive `percorsi_elettrici.json`. Un minuto e mezzo.
- Raffreddamento e scarico sono già compresi: i cavi girano attorno a radiatore e manicotti, stanno a 60 mm dallo scarico, e la spina `N12` è sull'elettroventola. **Spostando un pezzo vicino**: rilanciarlo, poi rigenerare `cablaggio_*` e `cavo_*`.
- La spina `K18` sta in fondo al cavo della sonda a valle, lungo 210 mm come il ricambio.
- I colori dei cavi nel gioco servono a seguirli: sull'auto sono neri, e i colori dei singoli fili non sono stati trovati.

## Fori dei sensori nei getti

| Sensore | Getto | Foro |
|---|---|---|
| Temperatura (K36) | termostato | borchia, M12x1,5 passante: il bulbo sta nell'acqua |
| Pressione aria (K43) | collettore di aspirazione | piano d'appoggio, foro liscio per il becco, M5 cieco per la vite |
| Pressione olio (K30) | basamento | borchia da 8 mm, M14x1,5 cieco |
| Detonazione (K50) | basamento | borchia da 8 mm, M8 cieco |
| Retromarcia (I20) | scatola del cambio | borchia, M14x1,5 passante: la pallina sporge dentro |
| Minimo (N74) | corpo farfallato | camera e due canali che girano attorno alla farfalla |

Le borchie servono: il muro del basamento e' 11 mm, poi c'e' la camicia d'acqua. Misure stimate, salvo l'M12. Il foro dell'olio e' cieco perche' i condotti dell'olio non sono modellati.

## Cosa provano i test

Solidi chiusi, quote, quantità; **nessun contatto tra cavi, pezzi nuovi e tutto il resto**, anche con pedali a fondo, sei marce, freno a mano tirato e sterzo ai due lati; ogni spina al suo posto; ogni sensore avvitato si aggancia al suo foro; aria del minimo che passa a farfalla chiusa; ogni cavo continuo fino alla sorgente; fusibili uguali in schema e centralina; leggi di Kirchhoff; ogni comando accende il suo; tutto acceso non brucia niente; ogni guasto dà il suo sintomo e le misure giuste.

## Da verificare sull'auto

- Da che parte guardano i poli.
- Legenda dei fusibili sul coperchio.
- Posizione di centralina motore, body computer, inerziale, clacson, motorino tergi, fari e fanali: tutte stimate, manca la carrozzeria.
- Dove sono avvitati pressione olio, detonazione, temperatura e retromarcia.
- Capacità e misure della batteria (etichetta), sezione dei cavi grossi (scritta sulla guaina).
- Resistenze tipiche dei sensori e assorbimenti: solo quelle delle lampade vengono dal libretto.

## Non modellati

Radio, airbag, fermagli dei cavi, molletta e cappuccio della H4.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001393/2753536
- https://4cardata.info/elearn/169/2/2009000/2000900/2001390/2750957
- http://4cardata.info/elearn/169/2/2009000/2000901/2001393/2753511 (fendinebbia), 2753523 (alzacristalli), 2753522 (chiusura), 2751467 (tergi)
- https://4cardata.info/elearn/169/2/2009000/2000901/2001393/169002432
- https://aftersales.fiat.com/eLumData/IT/00/169_PANDA/00_169_PANDA_603.81.222_IT_01_07.07_L_LG/00_169_PANDA_603.81.222_IT_01_07.07_L_LG.pdf
- https://cararac.com/batteries/fiat/panda.html
- https://portal-diagnostov.com/en/2022/01/13/7507059-lancia-ypsilon-1-2-8v-petrol-engine-electronic-management-wiring-diagr/
- https://www.auto-doc.it/pezzi-di-ricambio/sensore-temperatura-motore-10653/fiat/panda/panda-169/33070-1-2-lpg-169-axb1a
- http://4cardata.info/elearn/169/2/2009000/2000901/2001393 (tutti gli schemi della 169 1.2 8v)
