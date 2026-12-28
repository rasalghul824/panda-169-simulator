class_name Semiasse
extends Node3D
## Semiasse montata: giunto della ruota, albero, giunto interno che scorre, e le due cuffie che si piegano con loro.
## La muove Avantreno. Gli stessi conti in tests/semiasse.py: cambiarli insieme. Tutto in mm, negli assi della vista.

const FERMO := 16.0   ## Cuffia ruota: dal centro del giunto, fine del bordo largo.
const CODA := 78.0    ## E inizio del bordo stretto.
const FERMO2 := -1.0  ## Cuffia cambio: dal bordo del tulipano verso la ruota.
const CODA2 := 58.0
const TULIPANO := 39.0
const CHI := {"giunto": "giunto", "fascetta_giunto": "giunto", "albero": "barra", "fascetta_albero": "barra", "interno": "interno", "fascetta_interno": "interno"}

var scorre := 0.0        ## Quanto e' uscito (+) o rientrato (-) il giunto interno.
var piega_ruota := 0.0   ## Gradi.
var piega_cambio := 0.0
var corda := 0.0         ## Tra i centri dei due giunti: non cambia mai.
var pose := {}           ## giunto, barra, interno -> Transform3D in mm.

var _c1 := Vector3.ZERO  ## Centro del giunto ruota nel pezzo disteso.
var _nodi := {}
var _cuffie := {}


func monta(variante: String, sinistra: bool) -> void:
	var s := Parte.carica("semiasse_ant")
	_c1 = Vector3(0, -s.quota("centro_giunto_ruota"), 0)
	corda = s.quota("tra_i_giunti") + (s.quota("lunghezza_sinistra") - s.quota("lunghezza") if sinistra else 0.0)
	var parti := Parte.separa(s.modello(variante, sinistra))
	var alto := _c1.y - corda + TULIPANO
	for n: String in parti:
		if n == "cuffia_ruota":
			_cuffie[n] = [_molle(parti[n], _c1.y - FERMO, _c1.y - CODA), "giunto", "barra"]
		elif n == "cuffia_cambio":
			_cuffie[n] = [_molle(parti[n], alto + FERMO2, alto + CODA2), "interno", "barra"]
		else:
			_nodi[n] = parti[n]
			add_child(parti[n])


## Due ossa: il bordo largo segue un pezzo, quello stretto l'altro. Le pieghe si dividono la strada.
func _molle(m: MeshInstance3D, inizio: float, fine: float) -> Skeleton3D:
	var k := Skeleton3D.new()
	k.add_bone("largo")
	k.add_bone("stretto")
	var a := m.mesh.surface_get_arrays(0)
	var ossa := PackedInt32Array()
	var pesi := PackedFloat32Array()
	for v: Vector3 in a[Mesh.ARRAY_VERTEX]:
		var p := clampf((v.y * 1000.0 - inizio) / (fine - inizio), 0.0, 1.0)
		p = p * p * (3.0 - 2.0 * p)
		ossa.append_array([0, 1, 0, 0])
		pesi.append_array([1.0 - p, p, 0.0, 0.0])
	a[Mesh.ARRAY_BONES] = ossa
	a[Mesh.ARRAY_WEIGHTS] = pesi
	var nuova := ArrayMesh.new()
	nuova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	nuova.surface_set_material(0, m.mesh.surface_get_material(0))
	m.mesh = nuova
	add_child(k)
	k.add_child(m)
	m.skin = k.create_skin_from_rest_transforms()
	m.skeleton = NodePath("..")
	return k


## auto: dove sta l'auto rispetto a com'era a ruota appesa. ruota: centro del giunto ruota; interno: centro di quello interno a ruota appesa.
## prima: l'auto com'era prima di abbassare il montante, col montante tirato in fuori. via: strada di uscita, se la si toglie.
func piega(auto: Transform3D, ruota: Vector3, interno: Vector3, fuori: float, prima: Transform3D, legata: float, via := Transform3D()) -> void:
	var g: Dictionary = Avantreno.posti_gamba().semiasse
	var o := ruota
	var t := auto * interno
	var verso := Vector3.UP
	var dritto := auto.basis.y
	if fuori == 0.0:
		var w := t - o
		scorre = -w.dot(dritto) - sqrt(pow(w.dot(dritto), 2) - w.length_squared() + corda * corda)
		t += dritto * scorre
	else:
		scorre = -g.rientra * fuori
		var dentro := interno + Vector3(0, scorre, 0)
		t = prima * dentro
		var lato := Vector2(t.x - ruota.x, t.z - ruota.z)
		o = Vector3(ruota.x, t.y + sqrt(corda * corda - lato.length_squared()), ruota.z)
		var r := prima.basis.inverse()
		var barra := Vector3(tan(deg_to_rad(g.legata[0])), 1, -tan(deg_to_rad(g.legata[1]))).normalized()
		var u := (r * (o - t) / corda).lerp(barra, legata).normalized()
		verso = auto.basis * (r * Vector3.UP).lerp(Avantreno._g(g.codolo_legato).normalized(), legata).normalized()
		t = auto * dentro
		o = t + auto.basis * u * corda
	var su := (o - t) / corda
	pose = {
		"giunto": via * _porta(Basis(Quaternion(Vector3.UP, verso)), _c1, o),
		"barra": via * _porta(Basis(Quaternion(Vector3.UP, su)), _c1, o),
		"interno": via * auto * Transform3D(Basis(), interno - _c1 + Vector3(0, corda, 0)),
	}
	piega_ruota = rad_to_deg(su.angle_to(verso))
	piega_cambio = rad_to_deg(su.angle_to(dritto))
	for n: String in _nodi:
		_nodi[n].transform = _metri(pose[CHI[n]])
	for n: String in _cuffie:
		var c: Array = _cuffie[n]
		for i in 2:
			c[0].set_bone_pose(i, _metri(pose[c[i + 1]]))
		var m := c[0].get_child(0) as MeshInstance3D
		var centro: Vector3 = pose["giunto"] * _c1 if n == "cuffia_ruota" else pose["interno"] * (_c1 - Vector3(0, corda, 0))
		m.custom_aabb = AABB(centro / 1000.0, Vector3.ZERO).grow(0.16)


static func _porta(r: Basis, da: Vector3, a: Vector3) -> Transform3D:
	return Transform3D(r, a - r * da)


static func _metri(t: Transform3D) -> Transform3D:
	return Transform3D(t.basis, t.origin / 1000.0)
