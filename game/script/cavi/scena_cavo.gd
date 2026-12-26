class_name ScenaCavo
extends SubViewportContainer
## Il filo sul tappetino, in 3D: si vede com'e' il rame, quanto se ne e' tolto, la giunta, la guaina che si stringe. Un'unita' = 100 mm.
## Si ridisegna solo quando cambia qualcosa.

const FUORI := {0.5: 1.6, 0.75: 1.9, 1.0: 2.1, 1.5: 2.4, 2.5: 3.0, 4.0: 3.7, 6.0: 4.3}  ## mm, cavo per auto a isolante sottile.
const TREFOLI := {0.5: 7, 0.75: 9, 1.0: 11, 1.5: 13, 2.5: 17, 4.0: 19, 6.0: 23}          ## Per l'occhio: quelli veri sono di piu'.
const ALTO := 0.035
const ATTREZZO := {"taglio": "tronchesina", "spela": "spelafili", "giunto": "crimpatrice", "scalda": "pistola_calda"}
const GIUNTI := {"rosso": Color("c62f2a"), "blu": Color("2a62c0"), "giallo": Color("dcae22")}

static var _scena: PackedScene

var _vista := SubViewport.new()
var _camera := Camera3D.new()
var _fatto := Node3D.new()
var _attrezzi := {}
var _mossa := 0.0            ## 0-1: l'attrezzo si avvicina e lavora.
var _r: RiparaFilo
var _tween: Tween


func _init() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vista.own_world_3d = true
	_vista.msaa_3d = Viewport.MSAA_4X
	_vista.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(_vista)
	var amb := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("12171d")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.80, 0.86, 1.0)
	e.ambient_light_energy = 0.42
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var volta := ProceduralSkyMaterial.new()
	volta.sky_top_color = Color(0.8, 0.82, 0.86)
	volta.sky_horizon_color = Color(0.32, 0.33, 0.35)
	volta.ground_bottom_color = Color(0.08, 0.08, 0.09)
	volta.ground_horizon_color = Color(0.22, 0.22, 0.23)
	e.sky = Sky.new()
	e.sky.sky_material = volta
	e.sky.radiance_size = Sky.RADIANCE_SIZE_64
	amb.environment = e
	_vista.add_child(amb)
	for x: Array in [[Vector3(-1.0, -0.6, 0), 0.85, true], [Vector3(-0.5, 2.5, 0), 0.2, false]]:
		var l := DirectionalLight3D.new()
		l.rotation = x[0]
		l.light_energy = x[1]
		l.shadow_enabled = x[2]
		l.directional_shadow_max_distance = 3.5
		l.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
		l.shadow_bias = 0.02
		l.shadow_normal_bias = 2.5
		_vista.add_child(l)
	_camera.keep_aspect = Camera3D.KEEP_WIDTH  # il filo riempie sempre la larghezza
	_camera.fov = 60.0
	_camera.transform = Transform3D(Basis(), Vector3(0.0, 0.92, 1.12)).looking_at(Vector3(0, 0.0, 0.05))
	_vista.add_child(_camera)
	_tappetino()
	_vista.add_child(_fatto)
	resized.connect(ridisegna)
	visibility_changed.connect(ridisegna)


func ridisegna() -> void:
	_vista.render_target_update_mode = SubViewport.UPDATE_ONCE


## Tappetino di gomma con le righe ogni centimetro.
func _tappetino() -> void:
	var piano := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2(9, 6)
	piano.mesh = q
	piano.position.y = -0.002
	piano.material_override = _mat(Color(0.075, 0.125, 0.140), 0.95)
	_vista.add_child(piano)
	var righe := MeshInstance3D.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(-30, 31):
		var s := 0.0035 if i % 5 else 0.007
		for v: Array in [[Vector3(i * 0.1 - s, 0, -2), Vector3(i * 0.1 + s, 0, 2)], [Vector3(-3, 0, i * 0.1 - s), Vector3(3, 0, i * 0.1 + s)]]:
			var a: Vector3 = v[0]
			var b: Vector3 = v[1]
			st.set_normal(Vector3.UP)
			for p: Vector3 in [a, Vector3(b.x, 0, a.z), b, a, b, Vector3(a.x, 0, b.z)]:
				st.add_vertex(p)
	righe.mesh = st.commit()
	righe.material_override = _mat(Color(0.14, 0.21, 0.23), 0.95)
	_vista.add_child(righe)


static func _mat(c: Color, ruvido: float, metallo := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = ruvido
	m.metallic_specular = 0.5 if ruvido < 0.9 else 0.1
	m.metallic = metallo
	if c.a < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


## Tubo lungo una linea di punti; raggi = uno per punto. `piatto` schiaccia in altezza, un valore per punto.
func _tubo(punti: Array, raggi: Array, m: Material, lati := 20, piatto := []) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var giri := []
	for i in punti.size():
		var t: Vector3 = (punti[mini(i + 1, punti.size() - 1)] - punti[maxi(i - 1, 0)]).normalized()
		var u := t.cross(Vector3.UP).normalized()
		var w := u.cross(t)
		var giro := []
		for k in lati:
			var a := TAU * k / lati
			var h: float = piatto[i] if piatto else 1.0
			giro.append([punti[i] + (u * cos(a) / sqrt(h) + w * sin(a) * h) * raggi[i], (u * cos(a) + w * sin(a)).normalized()])
		giri.append(giro)
	for i in giri.size() - 1:
		for k in lati:
			var j := (k + 1) % lati
			for v: Array in [giri[i][k], giri[i + 1][j], giri[i + 1][k], giri[i][k], giri[i][j], giri[i + 1][j]]:
				st.set_normal(v[1])
				st.add_vertex(v[0])
	for capo: Array in [[giri[0], punti[0], punti[0] - punti[1], 1], [giri[-1], punti[-1], punti[-1] - punti[-2], -1]]:
		st.set_normal((capo[2] as Vector3).normalized())
		for k in lati:
			var tre := [capo[1], capo[0][k][0], capo[0][(k + 1) % lati][0]]
			if capo[3] > 0:
				tre = [tre[0], tre[2], tre[1]]
			for p: Vector3 in tre:
				st.add_vertex(p)
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	n.material_override = m
	_fatto.add_child(n)


## Il filo passa qui: una curva appena mossa, dritta vicino al centro.
func _dove(x: float, dz := 0.0, dy := 0.0) -> Vector3:
	var fuori := maxf(absf(x) - 0.75, 0.0)
	return Vector3(x, ALTO + dy, dz + 0.10 * signf(x) * fuori * fuori)


func _linea(a: float, b: float, dz := 0.0, dy := 0.0) -> Array:
	var n := maxi(int(absf(b - a) / 0.04), 2)
	return range(n + 1).map(func(i: int) -> Vector3: return _dove(lerpf(a, b, float(i) / n), dz, dy))


func _colori(c: Array) -> Array:
	var t: Dictionary = Segnali.dati().colori
	return [Color(t[c[0]][1]), Color(t[c[1]][1]) if c[1] else null]


## Filo isolato da a a b.
func _filo(a: float, b: float, sez: float, colori: Array, dz := 0.0, dy := 0.0) -> void:
	var r: float = FUORI[sez] / 200.0
	var l := _linea(a, b, dz, dy)
	_tubo(l, l.map(func(_p: Vector3) -> float: return r), _mat(colori[0], 0.42))
	if colori[1] != null:
		var su := l.map(func(p: Vector3) -> Vector3: return p + Vector3(0, r * 0.80, r * 0.42))
		_tubo(su, su.map(func(_p: Vector3) -> float: return r * 0.26), _mat(colori[1], 0.42), 8)


## Trefoli di rame da a (dentro la guaina) a b (la punta).
func _rame(a: float, b: float, sez: float, verde: bool, dz := 0.0, dy := 0.0, apri := 0.25, quanti := 1.0) -> void:
	var r := sqrt(sez / PI) / 100.0 * 1.12
	var n := int(TREFOLI[sez] * quanti)
	var filo := r * 1.55 / sqrt(TREFOLI[sez])
	for i in n:
		var giro := 2.399 * i
		var raggio := (r - filo) * sqrt((i + 0.4) / TREFOLI[sez])
		var p := []
		for k in 9:
			var t := k / 8.0
			var ang := giro + 1.7 * t
			var q := raggio * (1.0 + apri * t * t)
			p.append(_dove(lerpf(a, b, t), dz, dy) + Vector3(0, sin(ang), cos(ang)) * q)
		var c: Color = Color(0.86, 0.45, 0.27) if not verde else [Color(0.16, 0.40, 0.30), Color(0.12, 0.13, 0.11), Color(0.25, 0.50, 0.40)][i % 3]
		_tubo(p, p.map(func(_v: Vector3) -> float: return filo), _mat(c, 0.28 if not verde else 0.95, 1.0 if not verde else 0.0), 6)


func _giunto(x: float, dz := 0.0) -> void:
	var sez := _r.sezione
	match _r.giunto:
		"stagno":
			_tubo(_linea(x - 0.09, x + 0.09, dz), _linea(x - 0.09, x + 0.09, dz).map(func(p: Vector3) -> float: return sqrt(sez / PI) / 100.0 * (1.75 - 9.0 * absf(p.x - x))), _mat(Color(0.80, 0.81, 0.83), 0.16, 1.0))
		"attorcigliato":
			_rame(x - 0.08, x + 0.08, sez, not _r.rame_lucido(), dz, 0.0, 0.8)
			var l := _linea(x - 0.12, x + 0.12, dz)
			var tondo: Array = l.map(func(p: Vector3) -> float: return FUORI[sez] / 200.0 * (1.5 + 0.18 * sin(p.x * 90.0)))
			_tubo(l, tondo, _mat(Color(0.03, 0.03, 0.035), 0.5))
		_:
			var campo: Array = RiparaFilo.dati().giunti[_r.giunto]
			var r: float = maxf(FUORI[campo[1]] / 200.0 * 1.28, 0.016)
			var pressato := _r.sede != ""
			var passi := 26
			var p := []
			var raggi := []
			var piatto := []
			for i in passi + 1:
				var t := float(i) / passi * 2.0 - 1.0
				p.append(_dove(x + t * 0.13, dz))
				raggi.append(r * (1.0 if absf(t) < 0.78 else 1.12))
				var stretta := exp(-pow((absf(t) - 0.38) / 0.13, 2.0))
				piatto.append(1.0 - stretta * (0.0 if not pressato else 0.42 if _r.sede == _r.giunto else 0.16))
			_tubo(p, raggi, _mat(Color(GIUNTI[_r.giunto], 0.72), 0.25), 28, piatto)
			var canna := _linea(x - 0.085, x + 0.085, dz)
			_tubo(canna, canna.map(func(_v: Vector3) -> float: return r * 0.50), _mat(Color(0.82, 0.82, 0.84), 0.25, 1.0))


## Guaina: larga e lontana prima, stretta sulla giunta dopo.
func _guaina(x: float, stretta: float, bruciata := false, dz := 0.0, dy := 0.0) -> void:
	var largo: float = FUORI[maxf(_r.sezione, _r.cavo.sezione)] / 200.0 * 1.9
	var l := _linea(x - 0.21, x + 0.21, dz, dy)
	var giunta: float = 0.016 if _r.giunto in ["rosso", "blu"] else 0.026
	if _r.fase >= 7:
		largo = maxf(largo, giunta * 2.05)
	var raggi := l.map(func(p: Vector3) -> float:
		var sotto := lerpf(FUORI[_r.cavo.sezione] / 200.0 * 1.15, giunta * 1.85, smoothstep(0.17, 0.10, absf(p.x - x)))
		return lerpf(largo, sotto, stretta))
	_tubo(l, raggi, _mat(Color(0.10, 0.05, 0.02) if bruciata else Color(0.02, 0.02, 0.023), 0.75 if bruciata else 0.33))
	if stretta >= 1.0 and not bruciata:  # la colla che esce dai bordi
		for s: float in [-1.0, 1.0]:
			var q := _linea(x + s * 0.205, x + s * 0.235, dz, dy)
			_tubo(q, [1.32, 1.42, 1.05].slice(0, q.size()).map(func(k: float) -> float: return FUORI[_r.cavo.sezione] / 200.0 * k), _mat(Color(0.80, 0.66, 0.38, 0.8), 0.12))


## Il tubo corrugato del cablaggio, ai due lati.
func _corrugato(da: float, a: float) -> void:
	var p := []
	var raggi := []
	var n := int(absf(a - da) / 0.012)
	for i in n + 1:
		p.append(_dove(lerpf(da, a, float(i) / n), 0.0, 0.03))
		raggi.append(0.058 + 0.007 * (1.0 if i % 4 < 2 else -1.0))
	_tubo(p, raggi, _mat(Color(0.028, 0.028, 0.032), 0.5), 24)


func mostra(r: RiparaFilo) -> void:
	_r = r
	for n in _fatto.get_children():
		_fatto.remove_child(n)
		n.queue_free()
	for s: float in [-1.0, 1.0]:
		_corrugato(s * 0.90, s * 3.0)
	var f := r.fase
	var colori := _colori(r.cavo.colore)
	var sez: float = r.cavo.sezione
	if not r.tagliato:
		_filo(-1.2, 1.2, sez, colori) if r.guasto in ["", "marcio"] else _rotto(sez, colori)
		if r.guasto == "marcio":  # da fuori si vede solo una vecchia giunta gonfia
			var l := _linea(-0.13, 0.13)
			_tubo(l, l.map(func(p: Vector3) -> float: return FUORI[sez] / 200.0 * (1.75 + 0.22 * sin(p.x * 70.0) - 2.0 * absf(p.x))), _mat(Color(0.05, 0.05, 0.045), 0.85))
			_rame(0.10, 0.17, sez, true, 0.012, 0.012, 1.4, 0.4)
	else:
		_dopo_il_taglio(f, colori, sez)
	_metti_attrezzo()
	ridisegna()


func _rotto(sez: float, colori: Array) -> void:
	var corto := _r.guasto == "corto"
	var b := 0.03 if corto else 0.05
	for s: float in [-1.0, 1.0]:
		_filo(s * 1.2, s * b, sez, colori)
	if corto:
		_rame(-b - 0.01, b + 0.01, sez, false, 0.0, 0.0, 0.0)
	else:
		for s: float in [-1.0, 1.0]:
			_rame(s * (b + 0.01), s * 0.012, sez, not _r.cavo.get("piega", false), 0.0, 0.0, 1.6)


func _dopo_il_taglio(f: int, colori: Array, sez: float) -> void:
	var t: float = maxf(_r.tolto, 14.0) / 100.0
	var nudo: float = _r.spela / 100.0
	var unito: bool = _r.giunto != ""
	var verde := not _r.rame_lucido()
	for s: float in [-1.0, 1.0]:
		var fine := s * (t + maxf(nudo, 0.07) if unito else t + 0.02)
		_filo(s * 1.2, fine + s * (nudo if not unito else 0.0), sez, colori)
		if not unito:
			_rame(fine + s * (nudo + 0.01), fine - s * (0.004 if nudo == 0.0 else 0.0), sez, verde, 0.0, 0.0, 0.12, 0.7 if _r.tacca < _r.sezione else 1.0)
		elif _r.giunto in GIUNTI:
			_rame(fine + s * 0.01, s * t, sez, verde, 0.0, 0.0, 0.0)
	if _r.sezione > 0.0:
		var dz := 0.0 if unito else 0.17
		var dentro: float = t - maxf(nudo, 0.07) if unito else t - 0.015 - nudo
		_filo(-dentro, dentro, _r.sezione, colori, dz)
		if not unito and nudo > 0.0:
			for s: float in [-1.0, 1.0]:
				_rame(s * (dentro - 0.01), s * (dentro + nudo), _r.sezione, false, dz, 0.0, 0.2, 0.6 if _r.tacca < _r.sezione else 1.0)
	if unito:
		for s: float in [-1.0, 1.0]:
			_giunto(s * t)
	if _r.guaina:
		if _r.scaldato > 0.0 and unito:
			var k: float = clampf(_r.scaldato / RiparaFilo.CALDO[0], 0.0, 1.0)
			for s: float in [-1.0, 1.0]:
				_guaina(s * t, k * k, _r.scaldato > RiparaFilo.CALDO[1])
		elif f >= 7 and unito:
			for s: float in [-1.0, 1.0]:
				_guaina(s * t, 0.0)
		else:
			for s: float in [-1.0, 1.0]:
				_guaina(s * (t + 0.32), 0.0)
	if _r.fissato == "fascette":
		for s: float in [-1.0, 1.0]:
			_fascetta(s * 0.66)


func _fascetta(x: float) -> void:
	var r: float = FUORI[_r.cavo.sezione] / 200.0 * 1.5
	var l := [_dove(x - 0.018), _dove(x + 0.018)]
	_tubo(l, [r, r], _mat(Color(0.03, 0.03, 0.035), 0.4))
	var testa := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.05, 0.03, 0.05)
	testa.mesh = b
	testa.position = _dove(x, r + 0.012)
	testa.material_override = _mat(Color(0.03, 0.03, 0.035), 0.4)
	_fatto.add_child(testa)


# --- attrezzi -------------------------------------------------------------------------------------------------------

func _attrezzo(id: String) -> MeshInstance3D:
	if not _attrezzi.has(id):
		if _scena == null:
			_scena = load("res://modelli/attrezzi.glb")
		var g := _scena.instantiate()
		var n: MeshInstance3D = g.get_node(NodePath(id)).duplicate()
		g.free()
		LibreriaMateriali.vesti_attrezzo(n, id, false, true)
		_vista.add_child(n)
		_attrezzi[id] = n
	return _attrezzi[id]


func _metti_attrezzo() -> void:
	for n: MeshInstance3D in _attrezzi.values():
		n.visible = false
	var quale: String = ATTREZZO.get(RiparaFilo.FASI[_r.fase], "")
	if quale == "crimpatrice" and _r.giunto in ["stagno", "attorcigliato"]:
		quale = "saldatore" if _r.giunto == "stagno" else ""
	if quale == "" or not is_inside_tree():
		return
	var n := _attrezzo(quale)
	n.visible = true
	var t: float = maxf(_r.tolto, 14.0) / 100.0 if _r.tagliato else 0.0
	var qui := _dove(t if quale != "tronchesina" else t * 0.9)
	var via := Vector3(0.75, 0.12, 0.60) * (1.0 - _mossa)
	var base := Basis(Vector3.UP, deg_to_rad(-68.0)) * Basis(Vector3.BACK, deg_to_rad(16.0)) * Basis(Vector3.RIGHT, deg_to_rad(90.0))
	var bocca := Vector3(0.0, 0.070, 0.0) if quale in ["tronchesina", "spelafili"] else Vector3(-0.06 + {"rosso": 0.0, "blu": 0.12, "giallo": 0.26}.get(_r.sede, 0.0), 0.11, 0.0)
	match quale:
		"saldatore":
			base = Basis(Vector3.UP, deg_to_rad(-60.0)) * Basis(Vector3.BACK, deg_to_rad(28.0))
			bocca = Vector3(0.0, 0.12, 0.0)
		"pistola_calda":
			base = Basis(Vector3.UP, deg_to_rad(-62.0)) * Basis(Vector3.BACK, deg_to_rad(20.0))
			bocca = Vector3(-0.62, 0.34, 0.0)
	n.transform = Transform3D(base.scaled(Vector3.ONE * 10.0), qui + via - base * bocca)


## L'attrezzo si avvicina, lavora e la scena si aggiorna.
func lavora(r: RiparaFilo, secondi := 0.55) -> void:
	if _tween:
		_tween.kill()
	_mossa = 0.0
	mostra(r)
	if not is_inside_tree():
		return
	_tween = create_tween()
	_tween.tween_method(func(v: float) -> void:
		_mossa = v
		_metti_attrezzo()
		ridisegna(), 0.0, 1.0, secondi).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_tween.tween_callback(func() -> void: mostra(r))
	_tween.tween_method(func(v: float) -> void:
		_mossa = v
		_metti_attrezzo()
		ridisegna(), 1.0, 0.0, secondi)  # si toglie di mezzo, per far vedere il lavoro
