# Grafica realistica

Stato: stile approvato dall'utente il 25 dicembre 2026, provato su freno anteriore e ruota (ramo `grafica-realistica`). Il resto si fa quando lo chiede, dopo le parti tecniche: allora vanno rifatti TUTTI i pezzi, anche quelli aggiunti nel frattempo.

## Come e' fatta

- **Motore**: Forward+ su PC, `mobile` su telefono, `gl_compatibility` nel browser. Se manca Vulkan Godot passa da solo a OpenGL.
- **Officina** (`game/script/officina.gd`): foto HDRI per luce e riflessi, proiettata su una cupola; pavimento di cemento che sfuma nella foto; tre luci da lavoro con ombre morbide. Riflessi (SSR e sonda), occlusione (SSAO), luce indiretta (SSIL), antialiasing (TAA e MSAA 4x).
- **Luce indiretta**: rimbalzi calcolati sullo schermo piu' la foto. Non e' illuminazione globale completa: SDFGI ha celle troppo grandi per pezzi di pochi centimetri.
- **Materiali** (`game/script/libreria_materiali.gd`): `BASI` = materiali puliti, `PEZZI` = quale base usa ogni materiale di ogni GLB e quanto e' vecchio. Le texture sono una volta sola in `game/materiali/texture`, 2K, CC0, fonti in `game/materiali/FONTI.md`. I GLB non contengono nulla di nuovo.
- **Shader** (`game/materiali/shader/superficie.gdshaderinc`): proietta le texture in millimetri dai tre assi del pezzo (niente UV), poi aggiunge tornitura, solchi della pista, ruggine, grasso, polvere.
- **Campi** (`strumenti/campi.py`): un piccolo volume per pezzo dice dove sono angoli interni (sporco, ruggine) e spigoli (smussi). Va rifatto se cambia la forma.
- **Grafica leggera**: pulsante nel pannello, accanto ai fotogrammi al secondo. Una proiezione sola, niente SSAO/SSIL/SSR/TAA, una sola ombra, risoluzione 3D al 77%. La scelta resta salvata.

## Aggiungere un pezzo

1. Metterlo in `PEZZI` di `libreria_materiali.gd`, con tutti i nomi dei materiali del suo GLB.
2. Metterlo in `PEZZI` di `strumenti/campi.py` e lanciare `python3 strumenti/campi.py <id>`.
3. `godot --headless --path game -s res://test/solo_materiali.gd` e `pytest tests/test_materiali.py`.
4. Foto da nuovo e da usato, confrontate con foto vere.

Le viste di tutta l'auto usano `Parte.separa`, che perde l'etichetta `pezzo`: andra' conservata quando si estende lo stile. I cavi e le molle deformabili si muovono dentro la proiezione: per loro servono le UV.

## Confronti

`docs/img/realistica_insieme.jpg`, `realistica_disco.jpg`, `realistica_pinza.jpg`, `realistica_schermo.jpg`.

## Che cosa resta poco realistico

- Nella vista "Davanti" gamba, montante, braccio, semiasse col dado da 32, tubo freno e tratti arancioni di scocca hanno ancora i materiali di prima.
- Pinza e supporto hanno spigoli raccordati e grana di fusione, ma la forma resta semplificata: mancano nervature, segni di stampo, molle antirumore. Servono foto del pezzo vero.
- La ruggine e' solo colore e rilievo finto: non ci sono scaglie che cambiano il profilo.
- Il battistrada ha tasselli semplici, senza lamelle; la gomma non si schiaccia a terra.
- Le macchie sono calcolate, non dipinte: niente colature d'acqua o ditate in punti precisi.
- I pezzi singoli stanno sospesi nell'officina, non appoggiati su un banco.
- In OpenGL sfondo e ombre sono piu' duri che in Forward+.

## Piano per il resto dell'auto, in ordine di resa

1. **Avantreno** (gamba, molla, montante, braccio, semiasse, tubo): completa la vista gia' rifatta, usa gli stessi materiali.
2. **Freno e assale posteriori**: tamburo e ruota sono quasi gratis.
3. **Motore**: il gruppo piu' visto. Serve alluminio pressofuso, plastica nera, olio.
4. **Carrozzeria, porte e vetri**: vernice metallizzata, vetro, fari. Prima vanno rifatte le forme con le foto.
5. **Interni e plancia**: tessuto, plastica goffrata, gomma.
6. **Vano motore attorno**: raffreddamento, aria, batteria, cablaggi.
7. **Cambio e frizione**: ingranaggi e olio.
8. **Scarico, serbatoio, scocca e pianale**: ruggine a caldo, antirombo.

## Foto della Panda che servono per la carrozzeria

Telefono in orizzontale, zoom 2x da 4-5 metri (il grandangolo deforma), luce uniforme, cielo coperto, auto pulita, su terreno piano.

1. Fianco destro intero, telefono all'altezza della maniglia, perpendicolare al centro dell'auto.
2. Fianco sinistro, uguale.
3. Davanti, centrata, all'altezza della targa. Targa coperta.
4. Dietro, uguale.
5. I quattro angoli a tre quarti.
6. Una serie di 40-60 foto girando attorno, un passo per volta, sovrapposte: servono a ricostruire le superfici in 3D.
7. Dall'alto, da un balcone o una scala, se si puo'.
8. Cofano aperto: vano motore intero e bordo del cofano.
9. Primi piani: faro, fanale, griglia, paraurti e viti sotto la griglia, specchio, maniglia, sportello benzina, base del parabrezza, passaruota.
10. Un metro o un foglio A4 appoggiato alla carrozzeria in almeno una foto per lato, per la scala.
11. Tre misure col metro: centro ruota-parafango, larghezza della porta davanti, altezza da terra della maniglia.
12. Con la ruota smontata, quando capita: pinza da davanti, da dietro e di lato.
