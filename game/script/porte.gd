class_name Porte
extends GruppoAuto
## Porte, vetri, portellone e paraurti posteriore, sull'auto intera. Posizioni e moti da res://dati/porte.json (blender/porte.py).

const ATTORNO := {
	"cellula": ["paratia", "tunnel_pianale", "sottoporta", "fiancata", "tetto", "passaruota_post", "pannello_coda"],
	"scocca": ["longherone_ant", "pianale", "traversa_superiore_ant", "traversa_rinforzo_ant"],
	"carrozzeria": ["ossatura_parafango", "parafango_ant", "passaruota_ant", "cofano_ant", "griglia_ant", "paraurti_ant", "fendinebbia", "cornice_fendinebbia", "portatarga_ant", "targa_ant"],
	"elettrico": ["faro_ant", "fanale_post"],
	"interni": ["pannello_porta_ant", "pannello_porta_post", "sedile_ant", "sedile_post", "schienale_post", "poggiatesta", "guida_sedile"],
	"plancia": ["rivestimento_plancia", "cornice_quadro", "cassetto_plancia", "vano_plancia", "bocchetta_plancia"],
	"alimentazione": ["bocchettone_benzina", "tappo_benzina"],
}
const MOSSE := {
	"sportello_aperto": [["sportello_benzina", DX * 160, 0.0, 1.0]],
	"pannelli_tolti": [["pannello_porta_ant destro", -DX * 90, 0.0, 0.5], ["pannello_porta_ant destro", SU * 420, 0.5, 1.0], ["pannello_porta_ant sinistro", DX * 90, 0.0, 0.5], ["pannello_porta_ant sinistro", SU * 420, 0.5, 1.0],
		["pannello_porta_post destro", -DX * 90, 0.0, 0.5], ["pannello_porta_post destro", SU * 420, 0.5, 1.0], ["pannello_porta_post sinistro", DX * 90, 0.0, 0.5], ["pannello_porta_post sinistro", SU * 420, 0.5, 1.0]],
	"specchi_tolti": [["specchio_est destra", DX * 260, 0.0, 1.0], ["specchio_est sinistra", -DX * 260, 0.0, 1.0]],
	"porte_tolte": [["vite_cerniera_porta porta", "vite", 0.0, 0.35], ["porta_ant destra", DX * 520, 0.35, 1.0], ["porta_ant sinistra", -DX * 520, 0.35, 1.0], ["porta_post destra", DX * 520, 0.35, 1.0], ["porta_post sinistra", -DX * 520, 0.35, 1.0],
		["vetro_porta_ant destra", DX * 520, 0.35, 1.0], ["vetro_porta_ant sinistra", -DX * 520, 0.35, 1.0], ["vetro_porta_post destra", DX * 520, 0.35, 1.0], ["vetro_porta_post sinistra", -DX * 520, 0.35, 1.0],
		["maniglia_porta ant destra", DX * 520, 0.35, 1.0], ["maniglia_porta ant sinistra", -DX * 520, 0.35, 1.0], ["maniglia_porta post destra", DX * 520, 0.35, 1.0], ["maniglia_porta post sinistra", -DX * 520, 0.35, 1.0]],
	"cerniere_tolte": [["vite_cerniera_porta scocca", "vite", 0.0, 0.4], ["cerniera_porta ant destra", DX * 200, 0.4, 1.0], ["cerniera_porta ant sinistra", -DX * 200, 0.4, 1.0], ["cerniera_porta post destra", DX * 200, 0.4, 1.0], ["cerniera_porta post sinistra", -DX * 200, 0.4, 1.0]],
	"paraurti_tolto": [["vite_paraurti_post", "vite", 0.0, 0.4], ["paraurti_post", DIETRO * 420, 0.4, 1.0]],
	"griglia_tolta": [["griglia_parabrezza", SU * 220, 0.0, 1.0]],
}
const PASSI := [
	["Apri le porte", "porte_aperte", 1.0, "Sessanta gradi. Alza ogni porta con la mano: se scende e poi sale, il perno della cerniera è consumato."],
	["Abbassa i vetri", "vetri_giu", 1.0, "Il vetro è un arco di cerchio e scende girando su se stesso: per questo entra in una porta spessa 5 centimetri."],
	["Alza i vetri", "vetri_giu", 0.0, "Se si inclina o rallenta, prima pulisci le guide di gomma: di solito non è il motorino."],
	["Apri il portellone", "portellone_aperto", 1.0, "Lo reggono due molle a gas, qui non modellate. Se cala da solo sono scariche: si cambiano in coppia, con qualcuno che lo tiene."],
	["Apri lo sportello", "sportello_aperto", 1.0, "Solo a destra. Dietro: tappo, bocca e uno scolo che deve restare libero."],
	["Togli il coperchio del parabrezza", "griglia_tolta", 1.0, "Prima i bracci dei tergicristalli. Sotto: foglie, scarichi dell'acqua e il motorino del tergi."],
	["Togli i pannelli", "pannelli_tolti", 1.0, "Prima TUTTE le viti nascoste, poi le clip con una leva di plastica. Dietro c'è un telo incollato: taglialo piano, il manuale lo vuole nuovo."],
	["Togli gli specchi", "specchi_tolti", 1.0, "Da dentro, sotto il triangolino di plastica. Reggili da fuori mentre sviti."],
	["Togli le porte", "porte_tolte", 1.0, "Batteria staccata e dieci minuti di attesa. In DUE: una vite per cerniera, poi si solleva. Attento ai fili."],
	["Togli le cerniere", "cerniere_tolte", 1.0, "Due M8 per cerniera. Prima segna il contorno col pennarello: è la registrazione della porta."],
	["Togli il paraurti dietro", "paraurti_tolto", 1.0, "Tre viti per lato: sotto, di lato, sopra. Quella di lato si prende dal vano ruota."],
	["Rimetti il paraurti dietro", "paraurti_tolto", 0.0, "Tutte a mano, controlla la luce coi fanali, poi stringi. Il manuale non dà la coppia: poca."],
	["Rimetti le cerniere", "cerniere_tolte", 0.0, "Sui segni. M8 a 32 Nm sulla scocca, dal manuale Fiat."],
	["Rimetti le porte", "porte_tolte", 0.0, "In due. Chiudi piano e guarda la luce tutto intorno prima di stringere. Si regola qui, mai piegando la porta."],
	["Rimetti gli specchi", "specchi_tolti", 0.0, "Guarnizione al suo posto, altrimenti fischia."],
	["Rimetti i pannelli", "pannelli_tolti", 0.0, "Telo nuovo e ben incollato, prova vetro e serratura, poi clip e per ultime le viti."],
	["Rimetti il coperchio", "griglia_tolta", 0.0, "Pulisci gli scarichi e versa un bicchiere d'acqua: deve uscire sotto l'auto, non sui tappeti."],
	["Chiudi lo sportello", "sportello_aperto", 0.0, "Il tappo prima, fino allo scatto."],
	["Chiudi il portellone", "portellone_aperto", 0.0, "Luce uguale ai due lati e filo coi fanali."],
	["Chiudi le porte", "porte_aperte", 0.0, "Il rumore deve essere uno solo. Se senti due colpi, la serratura non è registrata."],
]
const FIANCO := [Vector3(-0.5, -0.3, 1.2), 3.6, Vector2(0.45, 0.22)]
const RETRO := [Vector3(-0.6, -0.68, 2.5), 3.6, Vector2(-0.95, 0.28)]
const SGUARDI := {
	"porte_aperte": [Vector3(-0.5, -0.68, 1.2), 4.8, Vector2(1.9, 0.5)], "vetri_giu": FIANCO,
	"portellone_aperto": RETRO, "sportello_aperto": [Vector3(-0.62, 0.05, 2.1), 1.4, Vector2(0.35, 0.2)],
	"griglia_tolta": [Vector3(-0.8, -0.68, 0.2), 2.2, Vector2(1.9, 0.5)],
	"pannelli_tolti": [Vector3(-0.6, -0.4, 1.2), 4.2, Vector2(0.4, 0.4)], "specchi_tolti": FIANCO, "porte_tolte": [Vector3(-0.5, -0.4, 1.2), 4.4, Vector2(0.5, 0.35)],
	"cerniere_tolte": [Vector3(-0.35, 0.0, 0.7), 1.7, Vector2(-0.5, 0.2)], "paraurti_tolto": RETRO,
}

var centro := Vector3(-0.5, -0.68, 1.1)
var porte_aperte := 0.0:
	set(v):
		porte_aperte = v
		_posa()
var vetri_giu := 0.0:
	set(v):
		vetri_giu = v
		_posa()
var portellone_aperto := 0.0:
	set(v):
		portellone_aperto = v
		_posa()


func file() -> String:
	return "porte"


func mosse() -> Dictionary:
	return MOSSE


func attorno() -> Dictionary:
	return ATTORNO


func con_ruote() -> bool:
	return true


## [porta, lato] a cui e' attaccato un pezzo; vuoto per gli altri.
static func porta_di(nome: String) -> Array:
	var lato := "sinistra" if "sinistr" in nome else "destra"
	if nome.begins_with("vite_cerniera_porta scocca") or (nome.begins_with("cerniera_porta") and nome.ends_with("fissa")):
		return []
	if nome.begins_with("specchio_est"):
		return ["ant", lato]
	for p in ["ant", "post"]:
		for inizio in ["porta_%s", "vetro_porta_%s", "pannello_porta_%s", "maniglia_porta %s", "cerniera_porta %s", "vite_cerniera_porta porta %s"]:
			if nome.begins_with(inizio % p):
				return [p, lato]
	return []


func moto(nome: String) -> Transform3D:
	var p := porta_di(nome)
	if p:
		var sinistra: bool = p[1] == "sinistra"
		var s := -1.0 if sinistra else 1.0
		var t := giro(moti["cerniera_" + p[0]], Vector3.RIGHT, -s * moti.apertura_porta * porte_aperte, sinistra)
		if nome.begins_with("vetro_porta"):
			t = t * giro(moti.perno_vetro, DIETRO, -s * moti.corsa_vetro * vetri_giu, sinistra)
		return t
	if nome.begins_with("portellone") or nome.begins_with("lunotto"):
		return giro(moti.perno_portellone, DX, -moti.apertura_portellone * portellone_aperto)
	return Transform3D()
