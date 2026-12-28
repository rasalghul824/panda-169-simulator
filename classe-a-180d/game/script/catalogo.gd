class_name Catalogo
extends RefCounted
## Che cosa si puo' aprire nel gioco. Un pezzo o una vista nuova si aggiunge QUI e basta: il Visore non va toccato.
##
## Una vista e' una classe che eredita da Montaggio e ha: const PASSI, const SGUARDI, var centro, func monta(usato, sinistra),
## e, se servono, func suolo() -> altezza del pavimento (m, coordinate della vista) e func cursore(v) -> testo da mostrare.

const PRIMA := "freno_anteriore"   ## Vista che si apre con "Officina libera".
const PRIMO := "disco_freno_ant"   ## Pezzo che si vede all'avvio.

## id: [nome sul pulsante, distanza della camera (m), giro e inclinazione]
const PEZZI := {
	"cerchio_ant": ["Cerchio", 0.85, Vector2(0.55, 0.3)],
	"pneumatico_ant": ["Gomma", 1.2, Vector2(0.9, 0.25)],
	"bullone_ruota": ["Bullone", 0.13, Vector2(0.6, 0.35)],
	"valvola_ruota": ["Valvola", 0.17, Vector2(0.7, 0.3)],
	"disco_freno_ant": ["Disco", 0.56, Vector2(0.75, 0.5)],
	"pastiglia_int_ant": ["Past. interna", 0.32, Vector2(0.75, 0.35)],
	"pastiglia_est_ant": ["Past. esterna", 0.32, Vector2(0.75, 0.35)],
	"pinza_freno_ant": ["Pinza", 0.42, Vector2(0.75, 0.3)],
	"pistoncino_freno_ant": ["Pistoncino", 0.2, Vector2(0.7, 0.4)],
	"supporto_pinza_ant": ["Supporto", 0.42, Vector2(0.75, 0.3)],
	"perno_guida_ant": ["Perno", 0.16, Vector2(0.8, 0.3)],
	"cuffia_perno_ant": ["Cuffia", 0.09, Vector2(0.8, 0.4)],
	"tubo_freno_ant": ["Tubo freno", 0.85, Vector2(0.75, 0.3)],
	"vite_tubo_ant": ["Vite forata", 0.1, Vector2(0.6, 0.35)],
	"rondella_tubo_ant": ["Rondella", 0.07, Vector2(0.6, 0.6)],
	"raccordo_tubo_ant": ["Raccordo", 0.15, Vector2(0.6, 0.3)],
	"spia_pastiglie_ant": ["Spia usura", 0.2, Vector2(0.9, 0.4)],
	"sensore_giri_ant": ["Sensore giri", 0.19, Vector2(0.75, 0.3)],
	"parapolvere_ant": ["Parapolvere", 0.62, Vector2(0.6, 0.55)],
	"vite_sensore_ant": ["Vite sens.", 0.08, Vector2(0.6, 0.35)],
	"vite_parapolvere_ant": ["Vite parap.", 0.07, Vector2(0.6, 0.35)],
	"mozzo_ant": ["Mozzo", 0.36, Vector2(0.75, 0.4)],
	"semiasse_ant": ["Semiasse", 0.95, Vector2(1.1, 0.25)],
	"vite_semiasse_ant": ["Vite semiasse", 0.17, Vector2(0.6, 0.35)],
	"montante_ant": ["Montante", 0.75, Vector2(0.75, 0.3)],
	"staffa_tubo_ant": ["Staffa tubo", 0.26, Vector2(0.75, 0.3)],
	"ammortizzatore_ant": ["Ammortizz.", 1.0, Vector2(0.6, 0.35)],
	"molla_ant": ["Molla", 0.85, Vector2(0.6, 0.25)],
	"supporto_ammortizzatore_ant": ["Supporto", 0.36, Vector2(0.6, 0.55)],
	"cuscinetto_ammortizzatore_ant": ["Cuscinetto", 0.27, Vector2(0.6, 0.5)],
	"tampone_ant": ["Tampone", 0.24, Vector2(0.6, 0.35)],
	"cuffia_ammortizzatore_ant": ["Cuffia", 0.45, Vector2(0.6, 0.35)],
	"duomo_ant": ["Duomo", 1.0, Vector2(2.4, 0.3)],
	"braccio_ant": ["Braccio", 0.8, Vector2(0.9, 0.45)],
	"barra_ant": ["Barra", 1.7, Vector2(1.2, 0.5)],
	"bielletta_ant": ["Bielletta", 0.6, Vector2(0.9, 0.2)],
	"telaietto_ant": ["Telaietto", 1.6, Vector2(1.2, 0.6)],
	"longherone_ant": ["Longherone", 0.95, Vector2(0.75, 0.25)],
	"bussola_sfera_ant": ["Bussola", 0.12, Vector2(0.6, 0.4)],
	"dado_sfera_ant": ["Dado sfera", 0.1, Vector2(0.6, 0.45)],
	"dado_bielletta_ant": ["Dado biell.", 0.09, Vector2(0.6, 0.45)],
	"vite_braccio_ant": ["Vite braccio", 0.24, Vector2(0.6, 0.35)],
	"vite_staffa_braccio_ant": ["Vite staffa", 0.12, Vector2(0.6, 0.35)],
	"vite_barra_ant": ["Vite barra", 0.1, Vector2(0.6, 0.35)],
	"gancio_pinza": ["Gancio", 0.6, Vector2(0.75, 0.25)],
	"vite_pinza_ant": ["Vite pinza", 0.11, Vector2(0.6, 0.35)],
	"vite_supporto_ant": ["Vite supp.", 0.13, Vector2(0.6, 0.35)],
	"vite_mozzo_ant": ["Vite mozzo", 0.13, Vector2(0.6, 0.35)],
	"vite_disco_ant": ["Vite disco", 0.09, Vector2(0.6, 0.6)],
	"dado_stelo_ant": ["Dado stelo", 0.09, Vector2(0.6, 0.45)],
	"vite_duomo_ant": ["Vite duomo", 0.1, Vector2(0.6, 0.35)],
	"vite_morsetto_ant": ["Vite mors.", 0.15, Vector2(0.6, 0.35)],
	"disco_freno_post": ["Disco post.", 0.52, Vector2(0.75, 0.5)],
	"pastiglia_freno_post": ["Pastiglia", 0.27, Vector2(0.75, 0.35)],
	"pinza_freno_post": ["Pinza post.", 0.38, Vector2(-0.75, 0.3)],
	"pistoncino_freno_post": ["Pistoncino", 0.15, Vector2(0.7, 0.4)],
	"madrevite_freno_post": ["Madrevite", 0.1, Vector2(0.7, 0.3)],
	"alberino_freno_post": ["Alberino", 0.14, Vector2(-0.9, 0.25)],
	"motorino_freno_post": ["Motorino", 0.33, Vector2(-2.3, 0.3)],
	"supporto_pinza_post": ["Supporto", 0.4, Vector2(-0.75, 0.3)],
	"parapolvere_post": ["Parapolvere", 0.58, Vector2(0.6, 0.55)],
	"tubo_freno_post": ["Tubo post.", 0.5, Vector2(0.75, 0.3)],
	"mozzo_post": ["Mozzo post.", 0.40, Vector2(0.75, 0.4)],
	"sensore_giri_post": ["Sens. giri post.", 0.15, Vector2(0.75, 0.35)],
	"vite_mozzo_post": ["Vite mozzo post.", 0.15, Vector2(0.6, 0.35)],
	"attacco_post": ["Attacco", 0.85, Vector2(-0.9, 0.25)],
	"gancio_pinza_post": ["Gancio", 0.45, Vector2(0.75, 0.25)],
	"vite_pinza_post": ["Vite pinza", 0.11, Vector2(0.6, 0.35)],
	"vite_supporto_post": ["Vite supp.", 0.13, Vector2(0.6, 0.35)],
	"vite_motorino_post": ["Vite motorino", 0.09, Vector2(0.6, 0.6)],
	"schema_elettrico": ["Schema", 1.0, Vector2.ZERO],
	"diagnosi": ["Diagnosi", 1.0, Vector2.ZERO],
	"cassetta": ["Attrezzi", 2.7, Vector2(0.3, 0.3)],
	"freno_anteriore": ["Ruota e freno", 2.0, Vector2(0.75, 0.14)],
	"freno_posteriore": ["Ruota e freno post.", 2.0, Vector2(-0.75, 0.14)],
	"motorino_posteriore": ["Motorino freno", 1.9, Vector2(-0.9, 0.14)],
	"pinza_posteriore": ["Pinza e tubo post.", 1.9, Vector2(-0.9, 0.14)],
	"sospensione_anteriore": ["Sospensione", 2.3, Vector2(0.95, 0.12)],
	"braccio_anteriore": ["Braccio e barra", 2.1, Vector2(1.05, 0.1)],
	"semiasse_anteriore": ["Semiasse", 2.1, Vector2(1.25, 0.08)],
	"mozzo_anteriore": ["Mozzo", 2.0, Vector2(0.75, 0.14)],
	"mozzo_posteriore": ["Mozzo post.", 1.9, Vector2(-0.75, 0.14)],
	"gamba_ant": ["Gamba al banco", 1.5, Vector2(0.35, 0.12)],
}
## Pulsanti divisi per gruppo: se ne vede uno alla volta. Ogni voce di PEZZI sta in un gruppo.
const GRUPPI := {
	"Ruota": ["cerchio_ant", "pneumatico_ant", "valvola_ruota", "bullone_ruota"],
	"Freno ant.": ["disco_freno_ant", "pastiglia_int_ant", "pastiglia_est_ant", "pinza_freno_ant", "pistoncino_freno_ant", "supporto_pinza_ant", "perno_guida_ant", "cuffia_perno_ant", "tubo_freno_ant", "raccordo_tubo_ant", "rondella_tubo_ant", "spia_pastiglie_ant", "parapolvere_ant", "staffa_tubo_ant"],
	"Freno post.": ["disco_freno_post", "pastiglia_freno_post", "pinza_freno_post", "pistoncino_freno_post", "madrevite_freno_post", "alberino_freno_post", "motorino_freno_post", "supporto_pinza_post", "tubo_freno_post", "parapolvere_post"],
	"Sospensione": ["montante_ant", "ammortizzatore_ant", "molla_ant", "supporto_ammortizzatore_ant", "cuscinetto_ammortizzatore_ant", "tampone_ant", "cuffia_ammortizzatore_ant", "braccio_ant", "bussola_sfera_ant", "barra_ant", "bielletta_ant"],
	"Mozzo": ["mozzo_ant", "semiasse_ant", "sensore_giri_ant", "mozzo_post", "sensore_giri_post"],
	"Attorno": ["telaietto_ant", "longherone_ant", "duomo_ant", "gancio_pinza", "attacco_post", "gancio_pinza_post"],
	"Viti": ["vite_pinza_ant", "vite_supporto_ant", "vite_pinza_post", "vite_supporto_post", "vite_motorino_post", "vite_disco_ant", "vite_mozzo_ant", "vite_mozzo_post", "vite_semiasse_ant", "vite_tubo_ant", "vite_sensore_ant", "vite_parapolvere_ant", "vite_morsetto_ant", "vite_duomo_ant", "dado_stelo_ant", "dado_sfera_ant", "dado_bielletta_ant", "vite_braccio_ant", "vite_staffa_braccio_ant", "vite_barra_ant"],
	"Insieme": ["freno_anteriore", "freno_posteriore", "motorino_posteriore", "pinza_posteriore", "sospensione_anteriore", "braccio_anteriore", "semiasse_anteriore", "mozzo_anteriore", "mozzo_posteriore", "gamba_ant", "schema_elettrico", "diagnosi", "cassetta"],
}
## Viste coi passi: [titolo, spiegazione, com'e' allargata l'officina, si vede da destra e da sinistra, cursore (minimo, massimo) o null]
const VISTE := {
	"freno_anteriore": ["Ruota e freno anteriore", "Cerchio in lega 6,5J x 16 ET 44, gomma 205/60 R16, cinque bulloni M14 a sede sferica.\n\nPinza flottante con un pistoncino da 60, disco autoventilato 305 x 28.\n\nPremendo il pedale il pistoncino spinge la pastiglia interna; la pinza scivola sui perni e tira quella esterna.\n\nIl tubo del freno segue la pinza. Il sensore giri legge l'anello magnetico del mozzo. La spia di usura sta solo a destra (da confermare).\n\nLe forme di pinza, supporto e razze sono stimate, le coppie del freno da confermare. Per togliere la gamba molleggiata apri 'Sospensione'.", 1.0, true, null],
	"freno_posteriore": ["Ruota e freno posteriore", "Disco pieno 276 x 11, minimo 9. Pinza flottante con un pistoncino da 38, dietro l'asse. Ruota uguale a quella davanti.\n\nQui c'è anche il freno di stazionamento: un motorino elettrico gira una vite, la madrevite avanza e spinge lo stesso pistoncino del pedale. Che sia elettrico è confermato da catalogo e manuale d'uso.\n\nATTENZIONE: per cambiare le pastiglie il pistoncino si arretra solo in modo officina, con lo strumento di diagnosi. Nel gioco lo strumento non c'è ancora (passo 22). Il motorino può partire da solo: dita lontane.\n\nForma di pinza e supporto da foto, misure stimate. Coppie del freno dietro: nessuna trovata. Il pezzo che regge il mozzo è un SEGNAPOSTO: l'asse vero arriva al passo 4. Mozzo, parapolvere e sensore giri: vista 'Mozzo post.'. Il cavo del motorino arriva più avanti.", 1.0, true, null],
	"motorino_posteriore": ["Motorino del freno di stazionamento", "Il motorino gira un alberino, la madrevite avanza e spinge il pistoncino della pinza. A corrente spenta resta tirato.\n\nSi cambia da dietro, con due viti, senza aprire l'impianto dei freni.\n\nDal manuale d'uso ufficiale (W177, agosto 2022): si tira da solo quando spegni l'auto col cambio in P. Spia rossa fissa = tirato. Gialla accesa = guasto. Tenendo premuta la levetta mentre viaggi fa la frenata di emergenza. Edizione 2025 non letta.\n\nViti da foto; impronta e coppia da confermare. Alberino e madrevite: disegno nostro.", 1.0, true, null],
	"pinza_posteriore": ["Pinza e tubo posteriori", "Cambiare la pinza dietro vuol dire aprire l'impianto dei freni: dopo si spurga sempre. Lo spurgo si fa al passo 6: per ora si legge.\n\nDa catalogo: tubo da 315 mm, femmina M10x1 dalla parte dell'auto, occhiello con vite forata M12x1 sulla pinza.\n\nLe altre marche danno tubi da 316, 337 e 345 mm: le fonti non concordano. Dove il tubo si attacca all'asse è stimato: l'asse vero arriva al passo 4.\n\nTUTTE le coppie sono ordini di grandezza, non quelle della casa.", 1.0, true, null],
	"sospensione_anteriore": ["Sospensione anteriore", "Schema MacPherson: un braccio in basso, e in alto l'ammortizzatore che fa anche da guida. Lo stelo e la molla girano con la ruota quando si sterza.\n\nIl montante in alluminio stringe l'ammortizzatore in un morsetto con una vite sola.\n\nDa catalogo: stelo 22, supporto con tre viti M10, cuscinetto 119,5 x 27. Inclinazioni, forma del montante e lunghezza dell'ammortizzatore sono stimate o da foto. La molla è da confermare: cambia con motore e assetto.\n\nIn basso il braccio tiene il montante con la sua sfera. Per cambiarlo apri 'Braccio e barra'. La semiasse va sfilata dal mozzo prima di abbassarlo: vista 'Semiasse'.", 1.0, true, null],
	"braccio_anteriore": ["Braccio e barra", "Il braccio in alluminio tiene in basso il montante: fuori con la sfera, dentro con due silent block di gomma avvitati al telaietto.\n\nLa barra è un tubo che collega le due ruote e frena il rollio. La bielletta la unisce all'ammortizzatore.\n\nDa catalogo: 386,4 mm di braccio, sfera M14x1,5, bielletta 339 mm con filetti M12x1,5, barra larga 1080. Altezze e posti sono stimati; la forma viene da foto. TUTTE le coppie sono da confermare.\n\nSi monta una ruota alla volta: l'altro lato è vuoto. Scatola dello sterzo e motore non ci sono ancora.", 1.0, true, null],
	"semiasse_anteriore": ["Semiasse anteriore", "Porta il moto dal cambio alla ruota. Il giunto verso la ruota si piega quando sterzi; quello interno si piega e scorre quando la sospensione lavora.\n\nDa catalogo: destra 505 mm, 30 denti alla ruota, 27 al cambio, vite M14x1,5. La sinistra è più lunga: 543 da confermare.\n\nFinisce nel vuoto: cambio e albero intermedio non ci sono ancora. Dove sta il giunto interno è stimato. Dentro i giunti sfere e gabbia sono semplificate.\n\nCoppia della vite non trovata: quella del gioco è un ordine di grandezza.", 1.0, true, null],
	"mozzo_anteriore": ["Mozzo e cuscinetto", "Mozzo e cuscinetto sono un pezzo solo, tenuto da quattro viti che si svitano da dietro.\n\nPer arrivarci: via il freno, poi la semiasse fuori dal mozzo.\n\nLa vite della semiasse stringe anche il cuscinetto: senza, l'auto non si appoggia sulle ruote.\n\nMisure delle quattro viti e tutte le coppie sono da confermare. Il cavo del sensore giri non c'è ancora.", 1.0, true, null],
	"mozzo_posteriore": ["Mozzo e cuscinetto posteriori", "Mozzo e cuscinetto sono un pezzo solo, tenuto da quattro viti che si svitano da dietro. Qui il perno è pieno: dietro le ruote non portano il moto, e non c'è semiasse.\n\nLe stesse quattro viti stringono anche il parapolvere: esce solo dopo il mozzo.\n\nIl sensore giri entra da dietro nel coperchio del mozzo e legge l'anello magnetico lì dentro. Si cambia senza smontare il freno.\n\nDa catalogo: flangia 148,9, 64,5 mm dal disco all'asse, viti M12x1,5, sensore lungo 46. Forma da foto. Dove guarda il sensore è stimato. Sfere: disegno nostro.\n\nCoppie di viti del mozzo e del sensore: non trovate. Il pezzo che regge tutto è un SEGNAPOSTO: l'asse vero arriva al passo 4.", 1.0, true, null],
	"gamba_ant": ["Gamba al banco", "Ammortizzatore, molla e supporto fuori dall'auto.\n\nPERICOLO: la molla resta compressa anche qui. La trattiene solo il dado dello stelo. Senza compressore non si tocca.\n\nIl compressore non è disegnato sulla molla. La spinta è calcolata dalle misure della molla, che sono da confermare.", 1.0, true, null],
	"schema_elettrico": ["Banco elettrico", "Un circuito da esercizio: batteria, interruttori, fusibili, relè, lampada, motorino.\n\nNON è lo schema dell'auto: quello arriva al passo 19.\n\nTocca un filo per misurarlo, un simbolo per sapere cos'è.", 1.0, false, null],
	"diagnosi": ["Diagnosi", "Prove, multimetro, oscilloscopio e quaderno.\n\nPer ora ci sono i guasti di freni, ruote, sospensioni, semiasse e mozzi. Gli altri arrivano ai passi 22 e 23.", 1.0, false, null],
	"cassetta": ["Cassetta degli attrezzi", "Tutti gli attrezzi del meccanico: tocca un pezzo per sapere a cosa serve.\n\nPer usarli apri una vista di 'Insieme' e premi 'Lavora', in alto.\n\nMisure di bussole, leve e chiavi da catalogo dove ci sono, le altre stimate.", 1.7, false, null],
}
## Fogli, non oggetti 3D: niente attrezzi.
const FOGLI := ["schema_elettrico", "diagnosi", "cassetta"]
## Gruppi con la vernice lucida dell'auto.
const VERNICIATE := []


static func classe(vista: String) -> Script:
	return {"freno_anteriore": FrenoAnteriore, "freno_posteriore": FrenoPosteriore, "motorino_posteriore": MotorinoPosteriore, "pinza_posteriore": PinzaPosteriore, "sospensione_anteriore": SospensioneAnteriore, "braccio_anteriore": BraccioAnteriore, "semiasse_anteriore": SemiasseAnteriore, "mozzo_anteriore": MozzoAnteriore, "mozzo_posteriore": MozzoPosteriore, "gamba_ant": GambaMolleggiata, "schema_elettrico": SchemaElettrico, "diagnosi": DiagnosiAuto, "cassetta": Cassetta}.get(vista)


## I passi scritti nella classe, senza montare niente.
static func passi(vista: String) -> Array:
	var c := classe(vista)
	return c.get_script_constant_map().get("PASSI", []) if c else []
