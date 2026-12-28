class_name TuboFlessibile
extends Node3D
## Tubo freno che si piega tra pinza, gommino e scocca. La lunghezza non cambia mai: se manca, il tubo tira.
## Il modello e' disteso lungo +Y; ogni PASSO mm c'e' un osso che segue la linea calcolata.

const PASSO := 5.0  ## mm
const MEZZO_GOMMINO := 12.5

var punti := PackedVector3Array()    ## Linea d'asse in mm, un punto per osso.
var tensione := 0.0                  ## Distanza tra gli attacchi divisa per il tubo disponibile, nel tratto che tira di piu. 1 = teso.
var _s0: float  ## Fine del raccordo maschio, rigido.
var _g: float
var _s1: float  ## Inizio del raccordo femmina.
var _lunghezza: float
var _scheletro := Skeleton3D.new()
var _mesh := MeshInstance3D.new()


func prepara(parte: Parte, variante: String, rigido := 40.0) -> void:
	_s0 = rigido
	_lunghezza = parte.quota("lunghezza_totale" if parte.dati.quote.has("lunghezza_totale") else "lunghezza")
	_g = parte.quota("posizione_gommino") if parte.dati.quote.has("posizione_gommino") else 0.0
	_s1 = parte.quota("fine_guaina") if parte.dati.quote.has("fine_guaina") else _lunghezza - rigido
	var n := int(_lunghezza / PASSO) + 1
	for i in n:
		_scheletro.add_bone("o%d" % i)
		_scheletro.set_bone_rest(i, Transform3D(Basis(), Vector3(0, i * PASSO / 1000.0, 0)))
	var origine := parte.modello(variante)
	var m: Mesh = (origine as MeshInstance3D if origine is MeshInstance3D else origine.find_children("*", "MeshInstance3D", true, false)[0]).mesh
	var nuova := ArrayMesh.new()
	for sup in m.get_surface_count():
		var a := m.surface_get_arrays(sup)
		var ossa := PackedInt32Array()
		var pesi := PackedFloat32Array()
		for v: Vector3 in a[Mesh.ARRAY_VERTEX]:
			var t := clampf(v.y * 1000.0 / PASSO, 0.0, n - 1.0)
			var i := mini(int(t), n - 2)
			ossa.append_array([i, i + 1, 0, 0])
			pesi.append_array([1.0 - (t - i), t - i, 0.0, 0.0])
		a[Mesh.ARRAY_BONES] = ossa
		a[Mesh.ARRAY_WEIGHTS] = pesi
		nuova.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		nuova.surface_set_material(sup, m.surface_get_material(sup))
	_mesh.set_meta("pezzo", origine.get_meta("pezzo"))
	origine.free()
	_mesh.mesh = nuova
	add_child(_scheletro)
	_scheletro.add_child(_mesh)
	_mesh.skin = _scheletro.create_skin_from_rest_transforms()
	_mesh.skeleton = NodePath("..")


## Tutto in mm. sganciato: 1 = il gommino e' fuori dalla staffa e il tubo fa una curva sola. a, da = punta del maschio e verso d'uscita; g, dg = centro del gommino; b, db = punta della femmina.
func piega(a: Vector3, da: Vector3, g: Vector3, dg: Vector3, b: Vector3, db: Vector3, verso_x := Vector3.ZERO, sganciato := 0.0) -> void:
	if sganciato > 0.0:
		var c := _curva(a + da * _s0, da, b - db * (_lunghezza - _s1), db, _s1 - _s0)
		var qui := _g - _s0
		g = g.lerp(c.sample_baked(qui), sganciato)
		dg = dg.lerp((c.sample_baked(qui + 2.0) - c.sample_baked(qui - 2.0)).normalized(), sganciato).normalized()
	var l1 := _g - MEZZO_GOMMINO - _s0
	var l2 := _s1 - _g - MEZZO_GOMMINO
	var p1 := a + da * _s0
	var q1 := g - dg * MEZZO_GOMMINO
	var p2 := g + dg * MEZZO_GOMMINO
	var q2 := b - db * (_lunghezza - _s1)
	tensione = maxf(p1.distance_to(q1) / l1, p2.distance_to(q2) / l2)
	var c1 := _curva(p1, da, q1, dg, l1)
	var c2 := _curva(p2, dg, q2, db, l2)
	punti.clear()
	for i in _scheletro.get_bone_count():
		var s := i * PASSO
		if s <= _s0:
			punti.append(a + da * s)
		elif s < _g - MEZZO_GOMMINO:
			punti.append(c1.sample_baked(s - _s0))
		elif s <= _g + MEZZO_GOMMINO:
			punti.append(g + dg * (s - _g))
		elif s < _s1:
			punti.append(c2.sample_baked(s - _g - MEZZO_GOMMINO))
		else:
			punti.append(b - db * (_lunghezza - s))
	_posa(verso_x)


## Come piega, ma per un tubo senza gommino: una curva sola tra i due raccordi.
func piega_libera(a: Vector3, da: Vector3, b: Vector3, db: Vector3, verso_x := Vector3.ZERO) -> void:
	var p := a + da * _s0
	var q := b - db * (_lunghezza - _s1)
	tensione = p.distance_to(q) / (_s1 - _s0)
	var c := _curva(p, da, q, db, _s1 - _s0)
	punti.clear()
	for i in _scheletro.get_bone_count():
		var s := i * PASSO
		punti.append(a + da * s if s <= _s0 else c.sample_baked(s - _s0) if s < _s1 else b - db * (_lunghezza - s))
	_posa(verso_x)


## Curva dolce tra due estremi con la lunghezza richiesta: si allargano le tangenti finche' non torna.
func _curva(p: Vector3, dp: Vector3, q: Vector3, dq: Vector3, lungo: float) -> Curve3D:
	var basso := 0.0
	var alto := lungo * 2.0
	var c := Curve3D.new()
	c.bake_interval = 1.0
	for i in 26:
		var m := (basso + alto) / 2.0
		c.clear_points()
		c.add_point(p, Vector3.ZERO, dp * m)
		c.add_point(q, -dq * m, Vector3.ZERO)
		if c.get_baked_length() > lungo:
			alto = m
		else:
			basso = m
	return c


## verso_x: direzione del fianco +X del modello al primo osso; serve ai pezzi che non sono di rivoluzione.
func _posa(verso_x: Vector3) -> void:
	var n := punti.size()
	var x := Vector3.ZERO
	var prima := Vector3.ZERO
	var ingombro := AABB(punti[0] / 1000.0, Vector3.ZERO)
	for i in n:
		var y := (punti[mini(i + 1, n - 1)] - punti[maxi(i - 1, 0)]).normalized()
		if i == 0:
			x = verso_x if verso_x else y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
		else:
			x = Quaternion(prima, y) * x  # nessuna torsione lungo il tubo
			x = (x - y * x.dot(y)).normalized()
		prima = y
		var osso := Transform3D(Basis(x, y, x.cross(y)), punti[i] / 1000.0)
		_scheletro.set_bone_pose(i, osso)
		ingombro = ingombro.expand(osso.origin)
	_mesh.custom_aabb = ingombro.grow(0.02)


## Raggio di curvatura piu' stretto, in mm.
func raggio_minimo() -> float:
	var r := INF
	for i in range(2, punti.size() - 2, 1):
		var a := punti[i - 2]
		var b := punti[i]
		var c := punti[i + 2]
		var area := (b - a).cross(c - a).length()
		if area > 0.001:
			r = minf(r, (b - a).length() * (c - b).length() * (c - a).length() / (2.0 * area))
	return r


func lunghezza() -> float:
	var l := 0.0
	for i in punti.size() - 1:
		l += punti[i].distance_to(punti[i + 1])
	return l
