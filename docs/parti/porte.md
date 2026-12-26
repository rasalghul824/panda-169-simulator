# Porte, serrature, alzacristalli, vetri, portellone, paraurti posteriore

Gruppo **Porte**; vista **Insieme > Porte**: 41 schede, 214 pezzi montati, 60 passi col portellone.

![Tirante](../img/porte_tiranti.png)
![Cilindretto](../img/porte_cilindretti.png)
![Guarnizioni](../img/porte_guarnizioni.png)

![Dentro le porte, in trasparenza](../img/porte_dentro.png)
![Scontrino e soffietto dei fili](../img/porte_scontrino.png)

![L'auto chiusa](../img/porte_chiuse.png)
![Porte aperte](../img/porte_aperte.png)
![Portellone aperto](../img/porte_portellone.png)
![Smontata](../img/porte_smontate.png)

## Dalle fonti

- **Cerniere** (manuale Fiat 7005A24): M8 a **32 Nm** sulla scocca, una vite dal lato interno e una dall'esterno; una vite tra cerniera e porta, senza coppia. Nel manuale si smonta anche la plancia per arrivarci: qui no, le due viti stanno sullo stesso lato.
- **Paraurti posteriore** (7210E66): **tre viti per lato**, sotto, di lato, sopra. Tipo e coppia non indicati: M6 e' un'ipotesi.
- **Portellone** (7015A04): pannello con viti e fermi. Numero non indicato: vedi `portellone.md`.
- **Telo della porta** (7005A04): si taglia per toglierlo e va rimesso nuovo.
- **Scontrino** (7005B14): due **M8** a **24 Nm** in fori larghi, regolabile nei quattro versi, con spessori se serve. Un braccio piatto con la finestra. Il valore è della porta anteriore; dietro si usa lo stesso, da confermare.
- **Serratura davanti** (7005N20): tre viti sul bordo della porta, motorino e serratura in un pezzo solo; asta della maniglia esterna, asta del cilindretto, cavo della maniglia interna. Vetro tutto alzato. Coppia non indicata.
- **Guarnizioni dei vani** (7005A34, 7010A34): anello unico a incastro; prima si toglie la soglia; si rimonta dall'angolo in alto, col segno al centro dell'angolo.
- **Tiranti** (7005A28, 7010A28): **M6 sulla porta 12 Nm, M8 sulla scocca 25 Nm**; escono dal foro dell'altoparlante.
- **Cilindretto** (7005C14): solo davanti; chiave infilata, si toglie la molletta e si sfila verso l'esterno.
- **Alzacristallo davanti** (7005M26): **una** guida, cavo con due guaine, dal disegno due dadi alla guida e due al motorino. Prima si toglie il vetro.
- **Dietro** (7010D38): il manuale elenca solo la manovella.
- **Interruttori dei vetri** (7005M10): sulla plancia, accanto ai comandi dell'aria, non sulle porte.
- **Codici**: serrature N50 e N51 davanti, N55 e N56 dietro; motorini N60 (guida) e N61; innesti ai piedi dei montanti D30, D31, D35, D36.
- **Misure dell'auto**: 3538 x 1578 x 1540 mm, passo 2299.

Tutto il resto e' **ipotizzato**: contorni, vetri, cerniere, specchi. Non e' una copia della carrozzeria vera.

## Come si muove

| Pezzo | Moto |
|---|---|
| Porte | 60 gradi attorno alle cerniere. I bordi interni sono rientrati di 11 mm, altrimenti uscendo toccano la fiancata |
| Tirante | Il braccio gira sul perno del montante e punta sempre alla bocca nella porta; il fermo arriva alla scatolina a porta tutta aperta |
| Forchetta | Segue la barra dello scontrino e si gira di 45 gradi nei primi 15 mm; chiusa, trattiene la porta |
| Corsoio | Gira attorno allo stesso centro del vetro e resta nella guida |
| Manovella | Quattro giri per tutta la corsa (ipotesi) |
| Soffietto dei fili | Lo disegna il gioco tra montante e porta: da 17 a 42 mm aprendo |
| Vetri | Arco di raggio 1970 mm: scendono girando di 9 gradi, 310 mm |
| Portellone | 78 gradi attorno a un asse sul filo del tetto |

## Pezzi di altri gruppi cambiati

| Pezzo | Ora | Perche' |
|---|---|---|
| `ossatura_parafango` | Quattro dadi M8 per lato | Ci si avvitano le cerniere davanti |
| `montante_plancia` | Profondo 14 mm invece di 30, alto 290 invece di 320 | Sporgeva nella porta |
| `fiancata` | Le mensole delle cerniere dietro sono meno profonde e hanno un gradino; mensolina del tirante | Lasciano passare la guarnizione della porta davanti |
| `bocchettone_benzina`, tappo, sfiato | Bocca 20 mm piu' in dentro | Il tappo usciva dalla fiancata |
| `maniglia_porta` dietro | 201 mm piu' avanti | **Errore vecchio**: stava sulla fiancata, sopra lo sportello benzina, invece che sulla porta. Ora ha anche il dente che muove l'asta |
| `porta_ant`, `porta_post` | Il foro di lavoro e' diviso da una striscia; bocca della serratura, fori di viti, prigionieri e fili | Ci si avvita l'alzacristallo |
| `fiancata`, `ossatura_parafango` | Mensola dello scontrino sul montante centrale, dadi M8, fori dei fili | Scontrini e soffietti |
| `pannello_porta_*` | Staccato di 6 mm dalla lamiera, con un bordo tutto intorno | Li' stanno i dadi |
| Vista Carrozz. | Ruote 40 mm piu' in fuori | Erano disegnate senza lo spessore del disco |

## Non modellati

Dente d'arresto e leveraggi dentro la serratura, guida posteriore del vetro, altoparlanti, telo. La guarnizione davanti ha solo il bulbo dove la plancia arriva al bordo; lo scatto a meta' corsa del tirante non si vede.

Portellone completo (serratura, molle, tergi, pannello, cerniere, guarnizione, maniglione, luci) e frecce laterali: `portellone.md`.

## Circuiti

Tavole **Alzacristalli** e **Serrature** della vista Schema: vedi `elettrico.md`.

## Da verificare sull'auto

- **I vetri dietro sono a manovella?** Il manuale letto dice di sì; se la tua li ha elettrici va aggiunto un circuito.
- Altezza della serratura e della maniglia interna, viti: misura e impronta.
- Dadi dell'alzacristallo: quattro come nel disegno? Chiave?
- Innesti D35 e D36: dove sono sul montante centrale (qui sul suo bordo posteriore, in basso).

- Cerniere: dove sono le due viti sulla scocca e se serve davvero togliere la plancia.
- Paraurti: misura delle viti e dove si avvitano.
- Vite della cerniera sulla porta: chiave e coppia.

## Fonti

- http://4cardata.info/elearn/169/2/2009000/2000901/2001394/2753031 (porta anteriore), 2753027 (telo), 2753118 (portellone), 2753364 (paraurti posteriore), 2753352 (indice delle parti esterne), 2753035 (scontrino), 2753072 e 2753073 (serratura), 2753069 (alzacristallo), 2753068 (interruttore), 2753101 (vetri dietro)
- http://4cardata.info/elearn/169/2/2009000/2000901/2001393/2751488 (dove stanno serrature e innesti)
- https://cararac.com/spec/fiat/panda/hatchback-2004/
