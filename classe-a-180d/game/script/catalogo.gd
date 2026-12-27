class_name Catalogo
extends RefCounted
## Che cosa si puo' aprire nel gioco. Un pezzo o una vista nuova si aggiunge QUI e basta: il Visore non va toccato.
##
## Una vista e' una classe che eredita da Montaggio e ha: const PASSI, const SGUARDI, var centro, func monta(usato, sinistra),
## e, se servono, func suolo() -> altezza del pavimento (m, coordinate della vista) e func cursore(v) -> testo da mostrare.

const PRIMA := "prova"             ## Vista che si apre con "Officina libera".
const PRIMO := "disco_freno_ant"   ## Pezzo che si vede all'avvio.

## id: [nome sul pulsante, distanza della camera (m), giro e inclinazione]
const PEZZI := {
	"disco_freno_ant": ["Disco", 0.56, Vector2(0.75, 0.5)],
	"dima_prova": ["Supporto", 0.75, Vector2(0.75, 0.3)],
	"vite_prova": ["Vite M12", 0.13, Vector2(0.6, 0.35)],
	"schema_elettrico": ["Schema", 1.0, Vector2.ZERO],
	"diagnosi": ["Diagnosi", 1.0, Vector2.ZERO],
	"cassetta": ["Attrezzi", 2.7, Vector2(0.3, 0.3)],
	"prova": ["Prova", 0.85, Vector2(0.55, 0.22)],
}
## Pulsanti divisi per gruppo: se ne vede uno alla volta. Ogni voce di PEZZI sta in un gruppo.
const GRUPPI := {
	"Freno": ["disco_freno_ant"],
	"Prova": ["dima_prova", "vite_prova"],
	"Insieme": ["prova", "schema_elettrico", "diagnosi", "cassetta"],
}
## Viste coi passi: [titolo, spiegazione, com'e' allargata l'officina, si vede da destra e da sinistra, cursore (minimo, massimo) o null]
const VISTE := {
	"prova": ["Disco sul supporto di prova", "Serve solo a provare il gioco: un disco coi dati di catalogo su un supporto inventato.\n\nCinque viti M12 commerciali. NON sono i bulloni della ruota, e la coppia non è dell'auto.\n\nSparisce col passo 1, quando arrivano mozzo, pinza e ruota.", 1.0, false, null],
	"schema_elettrico": ["Banco elettrico", "Un circuito da esercizio: batteria, interruttori, fusibili, relè, lampada, motorino.\n\nNON è lo schema dell'auto: quello arriva al passo 19.\n\nTocca un filo per misurarlo, un simbolo per sapere cos'è.", 1.0, false, null],
	"diagnosi": ["Diagnosi", "Prove, multimetro, oscilloscopio e quaderno.\n\nPer ora c'è un guasto solo, sul disco. Gli altri arrivano ai passi 22 e 23.", 1.0, false, null],
	"cassetta": ["Cassetta degli attrezzi", "Tutti gli attrezzi del meccanico: tocca un pezzo per sapere a cosa serve.\n\nPer usarli apri una vista di 'Insieme' e premi 'Lavora', in alto.\n\nMisure di bussole, leve e chiavi da catalogo dove ci sono, le altre stimate.", 1.7, false, null],
}
## Fogli, non oggetti 3D: niente attrezzi.
const FOGLI := ["schema_elettrico", "diagnosi", "cassetta"]
## Gruppi con la vernice lucida dell'auto.
const VERNICIATE := []


static func classe(vista: String) -> Script:
	return {"prova": Prova, "schema_elettrico": SchemaElettrico, "diagnosi": DiagnosiAuto, "cassetta": Cassetta}.get(vista)


## I passi scritti nella classe, senza montare niente.
static func passi(vista: String) -> Array:
	var c := classe(vista)
	return c.get_script_constant_map().get("PASSI", []) if c else []
