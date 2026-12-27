class_name Cassetta
extends Montaggio
## Il carrello degli attrezzi: si aprono i cassetti, si tocca un attrezzo e si legge a cosa serve. Attrezzi da res://dati/attrezzi.json, modelli da attrezzi.glb.
## Dentro `banco` le coordinate sono quelle di Godot: y in alto, z verso chi guarda.

const PASSI := [
	["Apri il primo cassetto", "cassetto_0", 1.0, "Cricchetti, prolunghe e gli attrezzi da cavi. Il quadro dice la forza: 1/4 per le M6, 3/8 per quasi tutto, 1/2 per ruote e sospensioni."],
	["Apri il secondo", "cassetto_1", 1.0, "Bussole piccole e medie, inserti esagonali e Torx. Quali servano su quest'auto si vede passo per passo."],
	["Apri il terzo", "cassetto_2", 1.0, "Bussole da 1/2. Quelle nere, più spesse, sono le UNICHE che vanno sull'avvitatore. Quelle lunghe servono dove sporge il filetto."],
	["Apri il quarto", "cassetto_3", 1.0, "Chiavi combinate. Spesso servono a tenere fermo il dado dall'altra parte. Quella tagliata è per i raccordi dei freni."],
	["Apri il quinto", "cassetto_4", 1.0, "Pinze, cacciaviti, brugole, leve di plastica: per fermi, fascette e pannelli."],
	["Guarda il pannello", "pannello", 1.0, "Dinamometriche, leva lunga, avvitatore, estrattori, compressori. Le dinamometriche si ripongono SCARICHE, regolate al minimo."],
	["Guarda per terra", "terra", 1.0, "Il cric alza, i cavalletti reggono. Mai sotto l'auto col solo cric: è la regola che salva la vita."],
	["Chiudi tutto", "chiusi", 1.0, "Un attrezzo mancante a fine lavoro è un attrezzo rimasto nel motore: prima di avviare si contano."],
]
const DENTRO := [
	["cricchetto_", "giravite_14", "prolunga_12_255", "prolunga_12_125", "prolunga_38_150", "prolunga_38_75", "prolunga_14_150", "prolunga_14_50", "snodo_12", "snodo_38", "snodo_14", "tronchesina", "spelafili", "saldatore", "goniometro"],
	["bussola_38_", "bussola_14_", "bussola_candele", "brugola_38_", "brugola_12_", "torx_14_"],
	["bussola_12_", "impatto_12_", "lunga_12_", "bussola_sonda"],
	["chiave_8", "chiave_1", "chiave_2", "chiave_3", "chiave_raccordi"],
	["cacciavite_", "pinza_", "brugola_4", "brugola_5", "brugola_6", "brugola_7", "brugola_8", "leva_plastica", "pinzetta_fusibili", "cacciaspine", "raschietto", "dime", "centradisco", "estrattore_viti"],
]
const APPESI := ["dinamo_340", "snodato_12", "leva", "dinamo_200", "dinamo_100", "dinamo_50", "dinamo_25", "compressore_molle", "compressore_valvole", "mazzuolo", "martello", "estrattore", "estrattore_testine", "arretratore", "chiave_ghiera", "crimpatrice", "avvitatore", "oscilloscopio", "scanner", "pistola_calda"]
const SOPRA := [["sbloccante", "spurgo", "imbuto", "fascia_segmenti"], ["pasta", "ventosa", "giunti", "pinza_amperometrica"], ["tester"]]
const TERRA := {"cric": Vector3(-1.05, 0, 0.35), "cavalletti": Vector3(0.85, 0, 0.45), "gru": Vector3(1.65, 0, -0.55), "cric_cambio": Vector3(-1.25, 0, -0.45), "vaschetta": Vector3(-0.62, 0, 0.62)}
const SGUARDI := {
	"cassetto_0": [Vector3(-0.63, 0.40, 0), 0.92, Vector2(0.0, 0.95)], "cassetto_1": [Vector3(-0.53, 0.40, 0), 0.92, Vector2(0.0, 0.95)],
	"cassetto_2": [Vector3(-0.43, 0.40, 0), 0.92, Vector2(0.0, 0.95)], "cassetto_3": [Vector3(-0.31, 0.40, 0), 0.92, Vector2(0.0, 0.95)],
	"cassetto_4": [Vector3(-0.18, 0.40, 0), 0.92, Vector2(0.0, 0.95)], "pannello": [Vector3(-1.24, -0.33, 0), 1.75, Vector2(0.0, 0.05)],
	"terra": [Vector3(-0.6, 0.0, -0.3), 4.3, Vector2(0.2, 0.3)],
}

const CORICATO := Transform3D(Vector3(0, -1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3.ZERO)

var centro := Vector3(-0.62, 0, 0)  ## Come le altre viste, coordinate dell'auto: -x in alto, y verso chi guarda, z verso la sua sinistra.
var banco := Node3D.new()
var cassetti: Array[Node3D] = []
var posti := {}                      ## id -> nodo
var _alone := StandardMaterial3D.new()
var _scelto: MeshInstance3D
var _stato_passi := {}


func _set(nome: StringName, v: Variant) -> bool:
	if not PASSI.any(func(p: Array) -> bool: return p[1] == String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if PASSI.any(func(p: Array) -> bool: return p[1] == String(nome)) else null


func monta(_usato: bool, _sinistra := false) -> void:
	# La vista gira tutto con Basis(DOWN, BACK, LEFT): qui si torna dritti.
	banco.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT).inverse()
	add_child(banco)
	_alone.albedo_color = Color(1.0, 0.62, 0.12)
	_alone.emission_enabled = true
	_alone.emission = Color(0.9, 0.45, 0.05)
	var g: Node3D = load("res://modelli/attrezzi.glb").instantiate()
	var prendi := func(id: String) -> MeshInstance3D:
		var n: MeshInstance3D = g.get_node(NodePath(id)).duplicate()
		n.transform = Transform3D()
		n.set_meta("attrezzo", id)
		return n
	banco.add_child(prendi.call("carrello_telaio"))
	var pannello: MeshInstance3D = prendi.call("pannello_forato")
	pannello.position = Vector3(0, 0.86, -0.36)
	banco.add_child(pannello)
	var tutti := Serraggio.attrezzi().keys().filter(func(k: String) -> bool: return k != "mani")
	var messi := {"pinza_amperometrica": true}  # sta sopra il carrello, non fra le pinze
	for i in DENTRO.size():
		var c := Node3D.new()
		var vuoto: MeshInstance3D = prendi.call("carrello_cassetto_%d" % i)
		c.add_child(vuoto)
		banco.add_child(c)
		cassetti.append(c)
		var dentro := []
		for inizio: String in DENTRO[i]:
			for id in tutti:
				if not messi.has(id) and (id == inizio or id.begins_with(inizio) and (inizio.ends_with("_") or inizio.begins_with("chiave_") and id.length() == 9)):
					messi[id] = true
					dentro.append(id)
		_riempi(c, dentro, prendi, vuoto.mesh.get_aabb().position.y + 0.005)
	_appendi(prendi)
	var alto: float = (banco.get_child(0) as MeshInstance3D).mesh.get_aabb().end.y
	for riga in SOPRA.size():
		var x := -0.33
		for id in SOPRA[riga]:
			var n: MeshInstance3D = prendi.call(id)
			var b := n.mesh.get_aabb()
			n.position = Vector3(x - b.position.x, alto - b.position.y, -b.get_center().z - 0.12 + 0.2 * riga)
			x += b.size.x + 0.02
			banco.add_child(n)
			posti[id] = n
	for id in TERRA:
		var n: MeshInstance3D = prendi.call(id)
		n.position = TERRA[id]
		if id in ["cric"]:
			n.rotation.y = PI * 0.5
		banco.add_child(n)
		posti[id] = n
	g.free()
	_posa()


## A file, da sinistra a destra e da dietro in avanti. Se nell'ordine dato non ci stanno, prima i piu' lunghi e ognuno nella prima fila che lo prende.
func _riempi(c: Node3D, ids: Array, prendi: Callable, piano: float) -> void:
	var largo := 0.65
	var fondo := 0.37
	var misure := {}
	var sdraiati := {}
	for id: String in ids:
		var campione: MeshInstance3D = prendi.call(id)
		misure[id] = campione.mesh.get_aabb()
		campione.free()
		if misure[id].size.y > 0.072 and (misure[id] as AABB).size.x < misure[id].size.y * 1.6:  # troppo alto per il cassetto: si corica
			sdraiati[id] = true
			misure[id] = CORICATO * misure[id]
	for prova: Array in [[0.03, false], [0.02, false], [0.012, false], [0.007, false], [0.004, false], [0.006, true], [0.002, true], [0.0005, true]]:
		var aria: float = prova[0]
		var ordine := ids.duplicate()
		if prova[1]:
			ordine.sort_custom(func(a: String, b: String) -> bool: return misure[a].size.x > misure[b].size.x)
		var file := []  # [occupato, profondita', ids]
		for id: String in ordine:
			var b: AABB = misure[id]
			var chi := file.filter(func(r: Array) -> bool: return r[0] + b.size.x <= largo) if prova[1] else file.slice(-1).filter(func(r: Array) -> bool: return r[0] + b.size.x <= largo)
			if chi.is_empty():
				file.append([0.0, 0.0, []])
				chi = [file[-1]]
			chi[0][2].append(id)
			chi[0][0] += b.size.x + aria
			chi[0][1] = maxf(chi[0][1], b.size.z)
		var serve := 0.0
		for r in file:
			serve += r[1] + aria
		if serve > fondo and prova[0] > 0.001:
			continue
		var z := -fondo / 2.0
		for r in file:
			var x := -largo / 2.0
			for id: String in r[2]:
				var b: AABB = misure[id]
				var n: MeshInstance3D = prendi.call(id)
				n.transform = Transform3D(CORICATO.basis if sdraiati.has(id) else Basis(), Vector3(x - b.position.x, piano - b.position.y, z - b.position.z))
				x += b.size.x + aria
				c.add_child(n)
				posti[id] = n
			z += r[1] + aria
		return


func _appendi(prendi: Callable) -> void:
	var x := -0.67
	var y := 1.60
	var riga := 0.0
	for id in APPESI:
		var n: MeshInstance3D = prendi.call(id)
		n.basis = Basis(Vector3.RIGHT, PI / 2.0)  # la base dell'attrezzo contro il pannello
		var b := n.transform * n.mesh.get_aabb()
		if x + b.size.x > 0.68:
			x = -0.67
			y -= riga + 0.018
			riga = 0.0
		n.position = Vector3(x - b.position.x, y - b.end.y, -0.350 - b.position.z)
		x += b.size.x + 0.03
		riga = maxf(riga, b.size.y)
		banco.add_child(n)
		posti[id] = n


func _posa() -> void:
	var chiusi: float = _stato_passi.get("chiusi", 0.0)
	for i in cassetti.size():
		var k: float = _stato_passi.get("cassetto_%d" % i, 0.0)
		var dopo := 0.0  # aprendo quello sotto si chiude quello sopra
		for j in range(i + 1, cassetti.size()):
			dopo = maxf(dopo, _stato_passi.get("cassetto_%d" % j, 0.0))
		dopo = maxf(dopo, maxf(_stato_passi.get("pannello", 0.0), chiusi))
		cassetti[i].position.z = 0.34 * clampf(k - dopo, 0.0, 1.0)
	if chiusi == 1.0:
		_stato_passi.clear()  # si puo' ricominciare


## Attrezzo sotto il dito: lo accende e ne racconta l'uso.
func tocca(camera: Camera3D, punto: Vector2) -> String:
	var da := camera.project_ray_origin(punto)
	var verso := camera.project_ray_normal(punto)
	var meglio := INF
	var chi := ""
	for id in posti:
		var n: MeshInstance3D = posti[id]
		var t := n.global_transform.affine_inverse()
		var q: Variant = n.mesh.get_aabb().grow(0.002).intersects_ray(t * da, (t.basis * verso).normalized())
		if q != null:
			var d: float = (n.global_transform * (q as Vector3)).distance_to(da)
			if d < meglio:
				meglio = d
				chi = id
	return racconta(chi) if chi else "Tocca un attrezzo per sapere a cosa serve."


func racconta(id: String) -> String:
	if _scelto:
		_scelto.material_overlay = null
	_scelto = posti[id]
	var velo := _alone.duplicate() as StandardMaterial3D
	velo.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	velo.albedo_color.a = 0.45
	_scelto.material_overlay = velo
	var a := Serraggio.attrezzo(id)
	var t := "%s\n%s" % [a.nome.to_upper(), a.testo]
	if a.quote.has("lunghezza"):
		var q: Dictionary = a.quote.lunghezza
		t += "\n\nLunghezza %s mm (%s)." % [Lavoro.num(q.valore), q.stato.replace("_", " ")]
	if a.has("dinamometrica"):
		t += " Precisione: buona da metà scala in su."
	elif a.has("coppia_max"):
		t += " Tira fino a circa %d Nm." % a.coppia_max
	return t


## Materiali realistici: gli attrezzi stanno in un GLB solo e non hanno scheda, quindi non li veste LibreriaMateriali.vesti.
func rivesti(leggera: bool, vecchi: bool) -> void:
	for m: MeshInstance3D in banco.find_children("*", "MeshInstance3D", true, false):
		if m.has_meta("attrezzo"):
			LibreriaMateriali.vesti_attrezzo(m, m.get_meta("attrezzo"), leggera, vecchi)
