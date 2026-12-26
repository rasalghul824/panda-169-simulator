class_name Carrozzeria
extends Montaggio
## Carrozzeria anteriore: parafanghi, passaruota, cofano con serratura, griglia, paraurti; dietro, quello che li regge.
## Posizioni e moti da res://dati/carrozzeria.json (blender/carrozzeria.py). Stessi conti di tests/carrozzeria.py: cambiarli insieme. Coordinate dell'auto come Sterzo, mm.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
## Pezzi di altri gruppi: file -> id.
const ATTORNO := {
	"scocca": ["longherone_ant", "traversa_superiore_ant", "traversa_rinforzo_ant", "vite_scocca_m8", "vite_scocca_m10", "supporto_batteria"],
	"elettrico": ["faro_ant", "freccia_laterale", "clacson", "batteria", "vaschetta_batteria", "centralina_vano_motore", "cablaggio_fendinebbia"],
	"raffreddamento": ["radiatore", "elettroventola", "vaschetta_acqua", "tappo_vaschetta"],
}
## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a]. Piu' righe dello stesso pezzo si sommano.
const MOSSE := {
	"griglia_tolta": [["vite_autofilettante griglia", "vite", 0.0, 0.4], ["griglia_ant", -DIETRO * 320, 0.4, 1.0]],
	"targa_tolta": [["vite_autofilettante targa", "vite", 0.0, 0.4], ["targa_ant", -DIETRO * 300, 0.4, 1.0], ["portatarga_ant", -DIETRO * 220, 0.6, 1.0]],
	"fendinebbia_tolti": [["vite_autofilettante cornice", "vite", 0.0, 0.3], ["cornice_fendinebbia", -DIETRO * 230, 0.3, 1.0], ["fendinebbia", -DIETRO * 230, 0.3, 1.0], ["vite_autofilettante faretto", -DIETRO * 230, 0.3, 1.0]],
	"serratura_tolta": [["vite_carrozzeria_m6 serratura", "vite", 0.0, 0.4], ["serratura_cofano", -DIETRO * 260, 0.4, 1.0]],
	"cavo_tolto": [["cavo_cofano", SU * 200, 0.0, 1.0]],
	"ruote_tolte": [["ruota destra", DX * 420, 0.0, 1.0], ["ruota sinistra", -DX * 420, 0.0, 1.0]],
	"passaruota_tolti": [["vite_autofilettante passaruota", "vite", 0.0, 0.4], ["passaruota_ant destro", DX * 330, 0.4, 1.0], ["passaruota_ant sinistro", -DX * 330, 0.4, 1.0]],
	"paraurti_tolto": [["vite_paraurti", "vite", 0.0, 0.3], ["vite_carrozzeria_m6 unione", "vite", 0.0, 0.3], ["paraurti_ant", -DIETRO * 40, 0.3, 0.45], ["paraurti_ant", -SU * 50, 0.45, 0.6], ["paraurti_ant", -DIETRO * 420, 0.6, 1.0]],
	"fari_tolti": [["vite_carrozzeria_m6 faro", "vite", 0.0, 0.35], ["faro_ant", -DIETRO * 360, 0.35, 1.0]],
	"parafanghi_tolti": [["vite_carrozzeria_m6 parafango", "vite", 0.0, 0.4], ["parafango_ant destro", DX * 380, 0.4, 1.0], ["parafango_ant sinistro", -DX * 380, 0.4, 1.0], ["freccia_laterale destro", DX * 380, 0.4, 1.0], ["freccia_laterale sinistro", -DX * 380, 0.4, 1.0]],
	"cofano_tolto": [["vite_cerniera_m8 cofano", "vite", 0.0, 0.4], ["cofano_ant", SU * 420, 0.4, 1.0], ["tampone_cofano", SU * 420, 0.4, 1.0]],
}
const PASSI := [
	["Tira la leva", "leva_tirata", 1.0, "Sotto la plancia, a sinistra. Il cavo gira la forchetta: il cofano sale di un dito e si ferma sulla sicura. Se la leva è dura, guarda cavo e serratura."],
	["Alza il cofano", "cofano_aperto", 1.0, "Sposta la sicura nera con la mano, alza, infila l'asta nell'asola fino al collare. Prima di lasciarlo prova che regga: col vento può sfilarsi."],
	["Togli la griglia", "griglia_tolta", 1.0, "Quattro viti in alto, dal disegno Fiat. Plastica vecchia e fredda = linguette che si rompono: non tirare, sfila."],
	["Togli la serratura", "serratura_tolta", 1.0, "Prima segna il contorno con un pennarello. Due viti in asole, poi sgancia il cavo. NON chiudere più il cofano finché non è rimontata."],
	["Sfila il cavo del cofano", "cavo_tolto", 1.0, "Prima la leva sotto la plancia, poi il gommino nella paratia. Legaci uno spago in fondo e tira: il cavo nuovo passa seguendo lo spago."],
	["Togli la targa", "targa_tolta", 1.0, "Due viti, poi il portatarga. Non piegarla: rovinata o persa vuol dire denuncia e reimmatricolazione. Davanti è 360 x 110 mm."],
	["Togli i fendinebbia", "fendinebbia_tolti", 1.0, "Batteria staccata. Tre viti da davanti e la cornice esce col faretto: dal manuale Fiat. Stacca la spina, F15 a sinistra e F16 a destra. Due viti dietro separano il faretto. Le auto senza hanno un tappo."],
	["Togli le ruote", "ruote_tolte", 1.0, "Auto sui cavalletti, mai solo sul cric. Bulloni in croce, come nella vista 'Davanti'."],
	["Togli i passaruota", "passaruota_tolti", 1.0, "Cinque viti per lato: tre nel paraurti, due nel montante. Un forum parla anche di due dadi: qui non ci sono, contali sulla tua."],
	["Togli il paraurti", "paraurti_tolto", 1.0, "Tre viti T30 sopra, sei sotto, una M6 per lato nel parafango: quella si blocca, sbloccante la sera prima. In due: avanti, giù, poi via. I fari restano sull'auto: ora si vedono le loro viti."],
	["Togli i fari", "fari_tolti", 1.0, "Batteria staccata. Tre viti per faro, dal disegno Fiat: due verso il centro, una di lato. Stacca la spina, F10 a sinistra e F11 a destra, poi il faro esce in avanti. Per la sola lampada non serve: si cambia da dietro."],
	["Togli i parafanghi", "parafanghi_tolti", 1.0, "Sei M6 per lato: tre in alto, due nel vano della porta, una sotto. Proteggi porta e montante col nastro. In basso c'è sigillante: taglialo, non strappare."],
	["Togli il cofano", "cofano_tolto", 1.0, "In DUE, uno per lato. Segna le cerniere col pennarello, poi due viti M8 per lato. Pesa 8,4 kg ma è largo: appoggialo su un cartone."],
	["Rimetti il cofano", "cofano_tolto", 0.0, "Viti a mano, cofano sui segni. I fori sono larghi: è qui che si regola. Il manuale non dà la coppia lato cofano; lato scocca 24 Nm."],
	["Rimetti i parafanghi", "parafanghi_tolti", 0.0, "Pulisci e rifai il sigillante, tutte le viti a mano. Controlla la luce con porta e cofano, POI stringi: M6 a 8 Nm."],
	["Rimetti i fari", "fari_tolti", 0.0, "Prima la spina, poi le tre viti a mano. Controlla la luce con cofano e parafango, stringi poco: l'orecchia è di plastica. Alla fine l'altezza dei fari va regolata."],
	["Rimetti il paraurti", "paraurti_tolto", 0.0, "Dal basso, poi indietro: le tre linguette vanno SOPRA la traversa. Prima le viti in alto, poi i lati, per ultime quelle sotto."],
	["Rimetti i passaruota", "passaruota_tolti", 0.0, "Il bordo va dietro l'orlo del parafango. Gira lo sterzo da un lato all'altro: la gomma non deve toccare."],
	["Rimetti le ruote", "ruote_tolte", 0.0, "Bulloni a mano, auto a terra, poi in croce con la dinamometrica. Dopo 50 km ricontrolla."],
	["Rimetti i fendinebbia", "fendinebbia_tolti", 0.0, "Prima la spina, poi la cornice. Poca coppia: le viti prendono nella plastica. Accendili davanti a un muro: tutti e due bassi e alla stessa altezza."],
	["Rimetti la targa", "targa_tolta", 0.0, "Due viti a mano, targa piana. Con la targa storta o coperta si prende la multa."],
	["Infila il cavo nuovo", "cavo_tolto", 0.0, "Un goccio di grasso nella guaina, curve larghe, gommino in sede: da lì entra acqua. Chiudi il cofano SOLO dopo aver provato la leva: se il cavo non tira, resti chiuso fuori."],
	["Rimetti la serratura", "serratura_tolta", 0.0, "Aggancia il cavo, viti sui segni. Prova a cofano APERTO: chiudi la forchetta con un cacciavite e tira la leva. Deve scattare."],
	["Rimetti la griglia", "griglia_tolta", 0.0, "Poca coppia: è plastica. Prima però prova la serratura almeno due volte."],
	["Abbassa il cofano", "cofano_aperto", 0.0, "Alza un poco, sfila l'asta e rimettila al suo posto. Accompagnalo fino a un palmo dalla traversa."],
	["Chiudi", "leva_tirata", 0.0, "Lascialo cadere da un palmo: non premere, si ammacca. Prova ad alzarlo con la mano. Luce uguale ai due lati, altrimenti si regola: serratura, tamponi, cerniere."],
]
## Dove guarda la camera: punto (m), distanza, rotazione.
const MUSO := [Vector3(-0.42, -0.68, -0.55), 1.6, Vector2(2.0, 0.4)]
const FIANCO := [Vector3(-0.3, -0.35, -0.1), 2.4, Vector2(2.2, 0.25)]
const SGUARDI := {
	"leva_tirata": [Vector3(-0.52, -0.68, -0.58), 1.1, Vector2(1.9, 0.25)],
	"cofano_aperto": [Vector3(-0.6, -0.68, -0.1), 3.0, Vector2(2.5, 0.45)],
	"griglia_tolta": MUSO, "cavo_tolto": [Vector3(-0.5, -0.9, -0.2), 1.7, Vector2(2.3, 0.6)], "serratura_tolta": [Vector3(-0.49, -0.7, -0.58), 0.62, Vector2(1.75, 0.3)],
	"targa_tolta": [Vector3(-0.18, -0.68, -0.68), 1.0, Vector2(1.75, 0.15)], "fendinebbia_tolti": [Vector3(-0.1, -0.35, -0.66), 0.95, Vector2(2.0, 0.12)],
	"ruote_tolte": FIANCO, "passaruota_tolti": FIANCO,
	"paraurti_tolto": [Vector3(-0.2, -0.68, -0.6), 2.8, Vector2(2.5, 0.35)],
	"fari_tolti": [Vector3(-0.42, -0.35, -0.55), 1.5, Vector2(2.35, 0.35)],
	"parafanghi_tolti": [Vector3(-0.4, -0.68, -0.1), 3.2, Vector2(2.4, 0.4)],
	"cofano_tolto": [Vector3(-0.8, -0.68, 0.0), 3.6, Vector2(2.4, 0.4)],
}

var centro := Vector3(-0.35, -0.68, -0.15)
var voci: Array[Dictionary] = []
var moti := {}
var _stato_passi := {}
## 1 = cavo tirato: il cofano sale fino alla sicura.
var leva_tirata := 0.0:
	set(v):
		leva_tirata = v
		_posa()
## 1 = cofano aperto, retto dall'asta. In mezzo: sicura, alzata, asta, appoggio.
var cofano_aperto := 0.0:
	set(v):
		cofano_aperto = v
		_posa()


func _set(nome: StringName, v: Variant) -> bool:
	if not MOSSE.has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if MOSSE.has(String(nome)) else null


func monta(usato: bool) -> void:
	var dati := _dati("carrozzeria")
	moti = dati.moti
	for s in dati.sedi:
		_voce(s, usato)
	for file in ATTORNO:
		for s in _dati(file).sedi:
			if s.id in ATTORNO[file]:
				_voce(s, usato)
	# Le ruote, appoggiate al disco (40 mm piu' fuori dell'origine): a sinistra il cerchio e' specchiato, la gomma girata (altrimenti le scritte vanno al contrario).
	for id in ["cerchio_ant", "pneumatico_ant"]:
		_voce({"nome": "ruota destra " + id, "id": id, "p": [0, 40, 0]}, usato)
		if id == "cerchio_ant":
			_voce({"nome": "ruota sinistra " + id, "id": id, "p": [0, 40, 0], "specchio": true}, usato)
		else:
			_voce({"nome": "ruota sinistra " + id, "id": id, "p": [0, 2.0 * Punti.numero("mezzeria") - 40.0, 0], "base": [[1, 0, 0], [0, -1, 0], [0, 0, -1]]}, usato)
	_posa()


func _dati(file: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://dati/%s.json" % file))


func _voce(s: Dictionary, usato: bool) -> void:
	var dove := Transform3D(Basis(), _v(s.p))
	if s.has("base"):
		dove.basis = Basis(_v(s.base[0]), _v(s.base[1]), _v(s.base[2]))
	var sinistra: bool = s.get("specchio", false)
	if sinistra:
		dove = Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * Punti.numero("mezzeria"), 0)) * dove
	var parti := Parte.separa(Parte.carica(s.id).modello(_stato(s.id, usato), sinistra))
	for m in parti:
		var nome := "%s %s" % [s.nome, m]
		_metti(nome, parti[m], dove)
		var mosse := []
		for passo in MOSSE:
			for x in MOSSE[passo]:
				if nome.begins_with(x[0]):
					mosse.append([passo] + x)
		voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse})


func _v(p: Array) -> Vector3:
	return Vector3(p[0], p[1], p[2])


## Quanto e' alzato il cofano: 1 = appoggiato all'asta, un po' di piu' mentre la si infila.
func alzato() -> float:
	var preso := 0.015 * leva_tirata
	var k := cofano_aperto
	if k <= 0.7:
		return lerpf(preso, moti.oltre, smoothstep(0.2, 0.7, k))
	return lerpf(moti.oltre, 1.0, smoothstep(0.9, 1.0, k))


func _giro(perno: Array, asse: Vector3, gradi: float) -> Transform3D:
	var r := Basis(asse, deg_to_rad(gradi))
	return Transform3D(r, _v(perno) - r * _v(perno))


## Gradi della forchetta: segue la barra dello scontrino che sale, poi resta aperta.
func giro_scrocco() -> float:
	var p := _v(moti.scontrino)
	var q := _giro(moti.perno_cofano, DX, moti.apertura * alzato()) * p
	return maxf(moti.giro_scrocco, -rad_to_deg(atan2(p.x - q.x, moti.perno_scrocco[1] - p.y)))


func col_cofano(nome: String) -> bool:
	return nome.begins_with("cofano_ant") or nome.begins_with("tampone_cofano") or nome.begins_with("vite_cerniera_m8 cofano") or (nome.begins_with("cerniera_cofano") and nome.ends_with("braccio"))


func _moto(nome: String) -> Transform3D:
	if col_cofano(nome):
		return _giro(moti.perno_cofano, DX, moti.apertura * alzato())
	if nome.begins_with("asta_cofano"):
		return _giro(moti.perno_asta, DX, moti.alzata_asta * smoothstep(0.7, 0.9, cofano_aperto))
	if nome.ends_with("forchetta"):
		return _giro(moti.perno_scrocco, DIETRO, giro_scrocco())
	if nome.ends_with("sicura"):
		# La mano la sposta, poi una molla la riporta indietro.
		return _giro(moti.perno_sicura, DIETRO, moti.giro_sicura * (smoothstep(0.0, 0.2, cofano_aperto) - smoothstep(0.5, 0.7, cofano_aperto)))
	return Transform3D()


func _posa() -> void:
	if moti.is_empty():
		return
	for v in voci:
		var t: Transform3D = _moto(v.nome) * v.sede
		var visibile := true
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			if k == 0.0:
				continue
			if m[2] is Vector3:
				t.origin += m[2] * k
			else:
				t = t * Transform3D(Basis(Vector3.UP, TAU * 12.0 * k), Vector3(0, 70.0 * k, 0))
			visibile = visibile and (k < 1.0 or (m[4] < 1.0 and m[2] is Vector3))
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile
