class_name Cellula
extends GruppoAuto
## Scocca dell'abitacolo. E' tutta saldata: la vista la apre come un disegno esploso, solo per capire com'e' fatta.

const ATTORNO := {"scocca": ["longherone_ant", "pianale", "traversa_rinforzo_ant"], "carrozzeria": ["ossatura_parafango"], "plancia": ["traversa_plancia", "montante_plancia", "vite_traversa_plancia"]}
const MOSSE := {
	"tetto_alzato": [["tetto", SU * 420, 0.0, 1.0]],
	"fiancate_aperte": [["fiancata destro", DX * 520, 0.0, 1.0], ["fiancata sinistro", -DX * 520, 0.0, 1.0]],
	"sottoporta_aperti": [["sottoporta destro", DX * 260, 0.0, 1.0], ["sottoporta sinistro", -DX * 260, 0.0, 1.0]],
	"paratia_avanti": [["paratia", -DIETRO * 420, 0.0, 1.0]],
	"dorso_alzato": [["tunnel_pianale", SU * 260, 0.0, 1.0]],
	"coda_indietro": [["pannello_coda", DIETRO * 380, 0.0, 1.0], ["passaruota_post", SU * 300, 0.0, 1.0]],
}
const PASSI := [
	["Guarda attraverso", "spaccato", 1.0, "La scocca porta tutto: motore, sospensioni, persone. Non c'è un telaio separato. Qui niente si svita: i passi la aprono solo per vederla."],
	["Richiudi", "spaccato", 0.0, "Altezza, larghezza, lunghezza e passo sono quelli del libretto. Le sagome sono ipotesi, ricavate dai pezzi già modellati."],
	["Alza il tetto", "tetto_alzato", 1.0, "Pelle da meno di un millimetro su tre centine. Lavora insieme ai montanti e al parabrezza incollato."],
	["Apri le fiancate", "fiancate_aperte", 1.0, "Montanti, giro porte e parafango dietro sono un pezzo solo. Sul montante centrale: cerniere della porta dietro e cintura."],
	["Apri i sottoporta", "sottoporta_aperti", 1.0, "Il punto più importante da controllare: scatole chiuse che marciscono da dentro. Fori di scolo sempre liberi."],
	["Avanti la paratia", "paratia_avanti", 1.0, "Tredici passaggi più la presa d'aria: servofreno, sterzo, frizione, cambio, acqua, fili, cofano. Ogni foro vuole il suo gommino."],
	["Alza il dorso", "dorso_alzato", 1.0, "Il pianale è quasi piatto: al centro c'è solo un dorso basso, sotto la leva del cambio."],
	["Indietro la coda", "coda_indietro", 1.0, "Parete dietro, piano del bagagliaio e calotte sopra le ruote. Acqua nel bagagliaio? Si cerca qui, partendo dai fanali."],
	["Rimetti la coda", "coda_indietro", 0.0, "Il paraurti si avvita qui: dopo un tamponamento si misura se è dritta."],
	["Rimetti il dorso", "dorso_alzato", 0.0, "Forma ipotizzata: guardala sull'auto, tolto il mobiletto."],
	["Rimetti la paratia", "paratia_avanti", 0.0, "Tra servofreno e pedaliera ci sono 2 mm: lo spazio della lamiera."],
	["Rimetti i sottoporta", "sottoporta_aperti", 0.0, "Ponte e cric solo nei punti del libretto, mai al centro del sottoporta."],
	["Rimetti le fiancate", "fiancate_aperte", 0.0, "A destra c'è il vano della bocca della benzina: a sinistra no."],
	["Rimetti il tetto", "tetto_alzato", 0.0, "Fine del giro. Porte e vetri sono nella vista 'Porte'."],
]
const SGUARDI := {
	"tetto_alzato": [Vector3(-0.9, -0.68, 1.5), 4.6, Vector2(2.3, 0.35)],
	"fiancate_aperte": [Vector3(-0.6, -0.68, 1.4), 5.0, Vector2(2.3, 0.4)],
	"sottoporta_aperti": [Vector3(-0.3, -0.5, 1.2), 4.0, Vector2(0.6, 0.45)],
	"paratia_avanti": [Vector3(-0.4, -0.68, 0.2), 3.4, Vector2(2.1, 0.35)],
	"dorso_alzato": [Vector3(-0.2, -0.68, 0.7), 3.0, Vector2(0.4, 0.7)],
	"coda_indietro": [Vector3(-0.3, -0.68, 2.5), 3.8, Vector2(-0.95, 0.4)],
}

var centro := Vector3(-0.55, -0.68, 1.25)
## 1 = fiancate e tetto in trasparenza.
var spaccato := 0.0:
	set(v):
		spaccato = v
		vela(["fiancata", "tetto"], v)


func file() -> String:
	return "cellula"


func mosse() -> Dictionary:
	return MOSSE


func attorno() -> Dictionary:
	return ATTORNO


## Il disegno esploso lascia tutto in vista.
func resta(_passo: String) -> bool:
	return true
