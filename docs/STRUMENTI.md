# Strumenti elettronici

Nella **Diagnosi**, anche su quella dei clienti: Scanner, Multimetro, Oscilloscopio. Leggono la stessa auto delle prove a mano: ogni guasto cambia volt, onde e valori da solo, senza schermate preparate.

![Scanner](img/strumenti_scanner.jpg)
![Multimetro](img/strumenti_multimetro.jpg)
![Oscilloscopio](img/strumenti_oscilloscopio.jpg)

## Che cosa fanno

- **Scanner**: scansione di cinque centraline, errori con quadro del momento e "da dove cominciare", 13 valori, grafici, nove comandi (anche "spegni un iniettore alla volta" per trovare il cilindro morto), monitor antinquinamento.
- **Multimetro**: V, V alternati, Hz, ohm, continuita', 10 A in serie. Sullo schema (21 tavole, coi comandi dell'auto) o sulla spina di un sensore. Sbagliando insegna: niente ohm con la tensione, fusibile interno che salta sopra 10 A, mai l'ohmmetro sugli airbag.
- **Oscilloscopio**: due canali, 28 punti, volt, tempo, posizione, aggancio, cursori, fermo immagine. **BUONA** sovrappone in grigio la stessa misura su un'auto sana.
- **Gas clima**: la stazione di ricarica, coi manometri veri e una logica che lascia sbagliare. Vedi `docs/parti/clima.md`.
- **FOTO** e **Segna** scrivono sul Quaderno. Ogni misura nuova costa minuti, rifarla no.

## Come e' fatto

- `game/dati/strumenti.json`: punti (dove si mette la sonda, che cosa guardare, quanto e' buono, da dove viene il numero), consigli per ogni codice, minuti, misure degli apparecchi in mm.
- `game/script/strumenti/segnali.gd`: le onde, funzione del tempo e dello stato di `Paziente`. Niente immagini.
- `apparecchio.gd`: il modello 3D di fronte, con schermo e tasti messi sopra alle misure del json. Il modello si disegna una volta sola.
- `blender/strumenti.py` legge le stesse misure; esce dentro `attrezzi.glb`. Cambiate le misure: rifare `blender/attrezzi.py`, `campi.py attrezzi` e le icone.
- `Circuito.ohm`: ohm tra due punti a batteria staccata. Solo nel gioco, Python non l'ha.
- Prove: `solo_strumenti.gd` (mezzo minuto).

## Le spine, filo per filo

Scegliendo un sensore nel multimetro si vede la sua spina: piedini, colori, dove va ogni filo sulla centralina. Si tocca un filo per posarci il puntale rosso o nero, cosi' alimentazione, massa e segnale si misurano separati. I piedini vengono dallo schema Fiat E5030 (`fili` in `strumenti.json`). Ipotesi nostre, scritte in `nota_fili`: quale bobina e' la 1-4, l'ordine degli iniettori A-D, il piedino 4 di K43 come segnale di pressione. I piedini dei sensori ABS non sono rilevati.

La rete del motore e' la **B-CAN lenta** (corretto il 26 dicembre: prima era trattata come una rete veloce, con 2,5 volt e 60 ohm). A riposo 0 e 5 volt, chi parla li porta a 3,6 e 1,4. I 50 kbit/s sono da confermare.

## Da dove vengono i numeri

**Manuale Fiat** (scheda dell'iniezione): Marelli IAW 5AF, ruota 60 denti meno 2 con riferimento a 114 gradi, sensore di giri 1134-1386 ohm, fase a effetto Hall con quattro riscontri, due bobine a scintilla persa col primario da 0,52-0,62 ohm, iniettori 13,8-15,2 ohm in ordine 1-3-4-2, detonazione 532-588 ohm, farfalla 5 V e 1200 ohm. **Cataloghi**: sensori ABS attivi.

**Stimati**: altezza e durata delle onde, posizione dei riscontri di fase, scala in volt del sensore di pressione, impulsi di attuatore e vapori, frequenza dell'alternatore, minuti.

**Da confermare**: velocita' della rete B-CAN, quali codici P usi davvero la centralina.

**Regole usuali d'officina, non Fiat**: 0,1 V di ondulazione, 50 mA a riposo, 1 V del sensore di giri in avviamento.

## Non simulato

Pressione dentro il cilindro, secondario della bobina, codifiche e adattamenti, difetti che vanno e vengono.
