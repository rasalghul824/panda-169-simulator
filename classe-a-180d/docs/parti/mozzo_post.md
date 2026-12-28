# Mozzo, parapolvere e sensore giri posteriori

Passo 3c. Vista `mozzo_posteriore`, 34 passi, due lati. Posti: `game/dati/freno_post.json`; movimenti: `game/script/retrotreno.gd`; prove: `tests/test_freno_post.py`. Assi come nel freno dietro: **x = ALTO, y = INDIETRO, z = ruota**.

## Un errore corretto

I 64,5 mm del mozzo erano presi per l'ingombro totale. **Sbagliato.** Il disegno di FAG li misura dalla faccia del disco alla faccia che appoggia sull'asse. Il mozzo e' rifatto: ora la flangia dell'asse sta 20 mm piu' indietro, e con lei il centro del parapolvere, le viti e il segnaposto `attacco_post`.

## Da catalogo (nomi in `FONTI.md`)

- **Mozzo** A 247 356 02 00, codice U54: flangia 148,9; dal disco all'asse 64,5; viti M12x1,5 (BGA); 96 denti; 3,64 kg (Bogap). Il modello pesa 3,77 contando le sfere.
- **Sensore giri** A 247 905 86 00, Hella 6PU 358 217-061, codice U54: lungo 46, entra per 18,5 (Triscan), flangia 34 x 20, due contatti, niente cavo.
- **Quattro viti nuove col mozzo**: FAG, Meyle, BGA. Quelle di BGA hanno gia' il frenafiletti.

La 177.010 compare nelle pagine di FAG, Meyle e Triscan solo tra le auto dei clienti, non nella tabella. Il mozzo e il sensore stanno pero' nell'elenco del tipo 177.010, col codice U54.

## Da foto

- Il perno e' pieno: dietro la ruota non porta il moto. Dietro c'e' un coperchio nero con una torretta: un foro per il sensore, e verso il centro un inserto di metallo per la sua vite. Tre foto concordano.
- **Testa delle viti del mozzo: stella esterna** (Torx esterno). La misura E14 e' quella solita per una M12: da confermare. Bussola aggiunta alla cassetta (`bussola_12_e14`).
- Rinforzi dietro ai cinque fori dei bulloni ruota.

## Le fonti non concordano, o non dicono

- **Altezza**: 81,6 (First Line, Borg & Beck), 83 (Autokit), 110 (Bogap). Nessuno dice da dove a dove. Qui: 81,6 dal disco al fondo del coperchio, 110 dal centraggio alla cima della torretta. I conti tornano, ma non e' una conferma.
- **Codici del sensore**: un articolo di go-parts ne da' altri (A 247 540 06 00 e 07 00, A 247 905 01 00) e avvisa lui stesso che non concordano. Il 905 01 00 e' quello del multilink (U55).
- **Vite del sensore**: lo stesso articolo dice stella esterna E10. Non dice per quale asse. Nel gioco e' un esagono da 10, `da_confermare`.

## Stimato

- **Da che parte guarda la torretta.** In foto sta a meta' tra due viti del mozzo; quale meta' stia in alto non si sa. Nel gioco e' in alto.
- Raggio del foro del sensore (31), spessori, sfere (14 per fila da 12 mm: disegno nostro), lunghezza delle viti (42), un millimetro d'aria tra sensore e anello.
- Le cavita' del perno sono scelte perche' il peso torni.

**Coppie: nessuna trovata.** Viti del mozzo 80 Nm, ordine di grandezza. In rete, su ALTRE Mercedes: 71 e 80 (W211), 100 (W176, il modello prima, da un forum). Vite del sensore 8. Il gioco lo dice.

## Come si smonta

- Il **sensore** esce da dietro, col freno ancora montato. La ruota si toglie per arrivarci comodi.
- Il **mozzo** vuole via ruota, sensore, pinza, supporto e disco. Le quattro viti si svitano da dietro.
- Il **parapolvere** non ha viti sue: esce dopo il mozzo.

La torretta passa dal foro dell'asse anche col sensore montato. Si toglie prima per non rovinarlo e perche' il cavo lo terrebbe legato.

## Controllato sul modello

- Nessun contatto da nuovo e da usato. Sensore, viti, mozzo e parapolvere escono senza attraversare niente, nell'ordine del gioco. Il sensore anche con ruota e freno montati.
- Dietro alle quattro viti c'e' posto per bussola E14 e cricchetto. **Dipende dal segnaposto**: la barra finta ci passava davanti ed e' stata spostata. Con l'asse vero (passo 4) va riprovato.
- La punta del sensore sta a un millimetro dall'anello e dentro la sua corona.
- Le sfere stanno nelle gole senza toccare gli anelli.

## Semplificato o mancante

- Spina e cavo del sensore: passo 18. Lettura delle velocita' con lo strumento: passo 22.
- Le sfere si vedono solo nella variante Spaccato. I 96 poli dell'anello non sono disegnati.
- La variante Rumoroso e' quella arrugginita, piu' il grasso colato.
- La vite del sensore e' quella davanti, riusata.

## Guasti

**Cuscinetto dietro rumoroso** e **sensore giri dietro con la spina ossidata**. Dietro la punta sta al riparo nel coperchio: il guasto tipico e' nella spina. Due prove nuove: stetoscopio sui mozzi dietro, sensore smontato. Esiti e sintomi sono casi tipici, non misure.

![Mozzo intero](../img/mozzo_post_dietro.jpg)
![Spaccato](../img/mozzo_post_spaccato.jpg)
![Sensore](../img/sensore_giri_post.jpg)
![Sensore che esce](../img/sensore_post_sfilato.jpg)
![Viti del mozzo](../img/mozzo_post_viti.jpg)
![Mozzo tolto](../img/mozzo_post_tolto.jpg)
