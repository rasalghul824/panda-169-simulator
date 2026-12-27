class_name GruppoAuto
extends Montaggio
## Base delle viste con tutta l'auto: legge posizioni e moti da res://dati/<file>.json, aggiunge i pezzi attorno, muove e smonta.
## Chi eredita dice file, mosse e pezzi attorno, e in `moto` come si muove ogni pezzo. Coordinate dell'auto in mm: vedi impianto.json.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)

var voci: Array[Dictionary] = []
var moti := {}
var _stato_passi := {}
var _velo := ShaderMaterial.new()


## Nome del json col gruppo proprio.
func file() -> String:
	return ""


## Per ogni passo: [inizio del nome, "vite", "dado" o spostamento in mm, da, a]. Piu' righe dello stesso pezzo si sommano.
func mosse() -> Dictionary:
	return {}


## Pezzi di altri gruppi: file -> id.
func attorno() -> Dictionary:
	return {}


## Inizi di nome da non montare in questa vista.
func esclusi() -> Array:
	return []


## Spostamento dalla sede, in mm, secondo lo stato della vista.
func moto(_nome: String) -> Transform3D:
	return Transform3D()


func _set(nome: StringName, v: Variant) -> bool:
	if not mosse().has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if mosse().has(String(nome)) else null


func monta(usato: bool, _sinistra := false) -> void:
	_velo.shader = load("res://materiali/shader/velo.gdshader")
	_velo.set_shader_parameter("lucido", 0.15)
	_velo.set_shader_parameter("fondo", 0.05)
	var dati := _dati(file())
	moti = dati.moti
	for s in dati.sedi:
		_voce(s, usato)
	var altri := attorno()
	for f in altri:
		for s in _dati(f).sedi:
			if s.id in altri[f]:
				_voce(s, false)
	_posa()


func _dati(f: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://dati/%s.json" % f))


func _voce(s: Dictionary, usato: bool) -> void:
	if esclusi().any(func(e): return s.nome.begins_with(e)):
		return
	var dove := Transform3D(Basis(), _v(s.p))
	if s.has("base"):
		dove.basis = Basis(_v(s.base[0]), _v(s.base[1]), _v(s.base[2]))
	var sinistra: bool = s.get("specchio", false)
	if sinistra:
		dove = Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * Punti.numero("mezzeria"), 0)) * dove
	var parti := Parte.separa(Parte.carica(s.id).modello(_stato(s.id, usato), sinistra))
	var tutte := mosse()
	for m in parti:
		var nome := "%s %s" % [s.nome, m]
		_metti(nome, parti[m], dove)
		var sue := []
		for passo in tutte:
			for x in tutte[passo]:
				if nome.begins_with(x[0]):
					sue.append([passo] + x)
		voci.append({"nome": nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": sue})


func _v(p: Array) -> Vector3:
	return Vector3(p[0], p[1], p[2])


## Rotazione attorno a un asse che passa per `perno`; a sinistra il perno e' specchiato.
func giro(perno: Array, asse: Vector3, gradi: float, sinistra := false) -> Transform3D:
	var p := _v(perno)
	if sinistra:
		p.y = 2.0 * Punti.numero("mezzeria") - p.y
	var r := Basis(asse, deg_to_rad(gradi))
	return Transform3D(r, p - r * p)


## Mette in trasparenza i pezzi che cominciano con uno dei nomi.
func vela(nomi: Array, quanto: float) -> void:
	for v in voci:
		if nomi.any(func(n): return v.nome.begins_with(n)):
			v.nodo.material_override = _velo if quanto > 0.5 else null
			v.nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if quanto > 0.5 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON


func _posa() -> void:
	if moti.is_empty() and voci.is_empty():
		return
	for v in voci:
		var t: Transform3D = moto(v.nome) * v.sede
		var visibile := true
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			if k == 0.0:
				continue
			if m[2] is Vector3:
				t.origin += m[2] * k
			else:
				var verso := -1.0 if m[2] == "dado" else 1.0      # le viti escono dalla parte della testa, i dadi dall'altra
				t = t * Transform3D(Basis(Vector3.UP, verso * TAU * 12.0 * k), Vector3(0, verso * 70.0 * k, 0))
			visibile = visibile and (k < 1.0 or resta(m[0]) or (m[4] < 1.0 and m[2] is Vector3))
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile


## Vero se il passo sposta soltanto, senza far sparire il pezzo.
func resta(_passo: String) -> bool:
	return false
