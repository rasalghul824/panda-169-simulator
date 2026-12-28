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
	"montante_ant": ["Montante", 0.75, Vector2(0.75, 0.3)],
	"cavalletto_freno": ["Cavalletto", 1.6, Vector2(0.75, 0.25)],
	"vite_pinza_ant": ["Vite pinza", 0.11, Vector2(0.6, 0.35)],
	"vite_supporto_ant": ["Vite supp.", 0.13, Vector2(0.6, 0.35)],
	"vite_mozzo_ant": ["Vite mozzo", 0.13, Vector2(0.6, 0.35)],
	"vite_disco_ant": ["Vite disco", 0.09, Vector2(0.6, 0.6)],
	"schema_elettrico": ["Schema", 1.0, Vector2.ZERO],
	"diagnosi": ["Diagnosi", 1.0, Vector2.ZERO],
	"cassetta": ["Attrezzi", 2.7, Vector2(0.3, 0.3)],
	"freno_anteriore": ["Ruota e freno", 1.55, Vector2(0.75, 0.16)],
}
## Pulsanti divisi per gruppo: se ne vede uno alla volta. Ogni voce di PEZZI sta in un gruppo.
const GRUPPI := {
	"Ruota": ["cerchio_ant", "pneumatico_ant", "valvola_ruota", "bullone_ruota"],
	"Freno ant.": ["disco_freno_ant", "pastiglia_int_ant", "pastiglia_est_ant", "pinza_freno_ant", "pistoncino_freno_ant", "supporto_pinza_ant", "perno_guida_ant", "cuffia_perno_ant", "tubo_freno_ant", "raccordo_tubo_ant", "rondella_tubo_ant", "spia_pastiglie_ant", "parapolvere_ant"],
	"Mozzo": ["mozzo_ant", "sensore_giri_ant", "montante_ant", "cavalletto_freno"],
	"Viti": ["vite_pinza_ant", "vite_supporto_ant", "vite_disco_ant", "vite_mozzo_ant", "vite_tubo_ant", "vite_sensore_ant", "vite_parapolvere_ant"],
	"Insieme": ["freno_anteriore", "schema_elettrico", "diagnosi", "cassetta"],
}
## Viste coi passi: [titolo, spiegazione, com'e' allargata l'officina, si vede da destra e da sinistra, cursore (minimo, massimo) o null]
const VISTE := {
	"freno_anteriore": ["Ruota e freno anteriore", "Cerchio in lega 6,5J x 16 ET 44, gomma 205/60 R16, cinque bulloni M14 a sede sferica.\n\nPinza flottante con un pistoncino da 60, disco autoventilato 305 x 28.\n\nPremendo il pedale il pistoncino spinge la pastiglia interna; la pinza scivola sui perni e tira quella esterna.\n\nIl tubo del freno segue la pinza. Il sensore giri legge l'anello magnetico del mozzo. La spia di usura sta solo a destra (da confermare).\n\nLe forme di pinza, supporto e razze sono stimate, le coppie del freno da confermare. Montante provvisorio e cavalletto: finché non c'è la sospensione.", 1.0, true, null],
	"schema_elettrico": ["Banco elettrico", "Un circuito da esercizio: batteria, interruttori, fusibili, relè, lampada, motorino.\n\nNON è lo schema dell'auto: quello arriva al passo 19.\n\nTocca un filo per misurarlo, un simbolo per sapere cos'è.", 1.0, false, null],
	"diagnosi": ["Diagnosi", "Prove, multimetro, oscilloscopio e quaderno.\n\nPer ora ci sono i guasti di freni e ruote. Gli altri arrivano ai passi 22 e 23.", 1.0, false, null],
	"cassetta": ["Cassetta degli attrezzi", "Tutti gli attrezzi del meccanico: tocca un pezzo per sapere a cosa serve.\n\nPer usarli apri una vista di 'Insieme' e premi 'Lavora', in alto.\n\nMisure di bussole, leve e chiavi da catalogo dove ci sono, le altre stimate.", 1.7, false, null],
}
## Fogli, non oggetti 3D: niente attrezzi.
const FOGLI := ["schema_elettrico", "diagnosi", "cassetta"]
## Gruppi con la vernice lucida dell'auto.
const VERNICIATE := []


static func classe(vista: String) -> Script:
	return {"freno_anteriore": FrenoAnteriore, "schema_elettrico": SchemaElettrico, "diagnosi": DiagnosiAuto, "cassetta": Cassetta}.get(vista)


## I passi scritti nella classe, senza montare niente.
static func passi(vista: String) -> Array:
	var c := classe(vista)
	return c.get_script_constant_map().get("PASSI", []) if c else []
