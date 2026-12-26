class_name Apparecchio
extends Control
## Un apparecchio vero in primo piano: il modello 3D fa da cornice, lo schermo e i tasti sono Control messi sopra alle misure di dati/strumenti.json.
## Il modello si disegna una volta sola, quando cambia misura o si gira la manopola: sul telefono non costa niente.

signal premuto(tasto: String)

static var _scena: PackedScene

var d := {}
var schermo := Control.new()
var tasti := {}
var scala := 1.0             ## pixel per millimetro
var _vista := SubViewport.new()
var _camera := Camera3D.new()
var _manopola: MeshInstance3D
var _figura := TextureRect.new()
var _scritte := Control.new()
var _scelto := ""


func _init(nome: String) -> void:
	d = Segnali.dati().apparecchi[nome]
	mouse_filter = Control.MOUSE_FILTER_PASS
	_vista.own_world_3d = true
	_vista.transparent_bg = true
	_vista.msaa_3d = Viewport.MSAA_4X
	_vista.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(_vista)
	_luci()
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera.near = 0.01
	_camera.far = 2.0
	_camera.transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2.0), Vector3(0, 1, 0))
	_vista.add_child(_camera)
	if _scena == null:
		_scena = load("res://modelli/attrezzi.glb")
	var g: Node3D = _scena.instantiate()
	for pezzo: String in [d.nodo, d.nodo + "_manopola"]:
		var n: MeshInstance3D = g.get_node_or_null(NodePath(pezzo))
		if n:
			n = n.duplicate()
			n.transform = Transform3D()
			LibreriaMateriali.vesti_attrezzo(n, pezzo, false, true)
			_vista.add_child(n)
			if pezzo != d.nodo:
				_manopola = n
	g.free()
	_figura.texture = _vista.get_texture()
	_figura.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_figura.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_figura)
	schermo.clip_contents = true
	add_child(schermo)
	_scritte.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_scritte.draw.connect(_scrivi)
	add_child(_scritte)
	for t: String in d.tasti:
		var b := Button.new()
		b.flat = true
		b.focus_mode = Control.FOCUS_NONE
		b.text = d.tasti[t][4]
		b.add_theme_color_override("font_color", Color("e8edf2"))
		b.add_theme_stylebox_override("hover", StyleBoxEmpty.new())
		var giu := StyleBoxFlat.new()
		giu.bg_color = Color(1, 1, 1, 0.18)
		giu.set_corner_radius_all(6)
		b.add_theme_stylebox_override("pressed", giu)
		b.pressed.connect(func() -> void: premuto.emit(t))
		add_child(b)
		tasti[t] = b
	resized.connect(_impagina)


func _luci() -> void:
	var amb := WorldEnvironment.new()
	var e := Environment.new()
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.86, 0.90, 1.0)
	e.ambient_light_energy = 0.9
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	var volta := ProceduralSkyMaterial.new()
	volta.sky_top_color = Color(0.75, 0.78, 0.82)
	volta.sky_horizon_color = Color(0.30, 0.31, 0.33)
	volta.ground_bottom_color = Color(0.10, 0.10, 0.11)
	volta.ground_horizon_color = Color(0.25, 0.25, 0.26)
	e.sky = Sky.new()
	e.sky.sky_material = volta
	e.sky.radiance_size = Sky.RADIANCE_SIZE_64
	amb.environment = e
	_vista.add_child(amb)
	for x: Array in [[Vector3(-0.95, -0.55, 0), 2.6], [Vector3(-0.5, 2.4, 0), 0.9]]:
		var l := DirectionalLight3D.new()
		l.rotation = x[0]
		l.light_energy = x[1]
		_vista.add_child(l)


## Rettangolo in pixel da [centro x, centro y, largo, alto] in mm.
func in_pixel(x: float, y: float, l: float, a: float) -> Rect2:
	return Rect2(size / 2.0 + Vector2(x - l / 2.0, -y - a / 2.0) * scala, Vector2(l, a) * scala)


func _impagina() -> void:
	if size.x < 20.0 or size.y < 20.0:
		return
	scala = minf(size.x / d.largo, size.y / d.alto)
	var fitto := clampf(get_viewport_transform().get_scale().x if is_inside_tree() else 1.0, 1.0, 2.0)
	_vista.size = Vector2i(size * fitto)
	_figura.size = size
	_scritte.size = size
	_camera.size = size.y / scala / 1000.0
	var s: Array = d.schermo
	var r := in_pixel((s[0] + s[1]) / 2.0, (s[2] + s[3]) / 2.0, s[1] - s[0], s[3] - s[2])
	schermo.position = r.position
	schermo.size = r.size
	for t: String in tasti:
		var q: Array = d.tasti[t]
		var k := in_pixel(q[0], q[1], q[2], q[3])
		var b: Button = tasti[t]
		b.add_theme_font_size_override("font_size", clampi(int(minf(k.size.y * 0.52, (k.size.x - 6.0) / maxf(q[4].length(), 2) * 1.42)), 8, 20))
		b.position = k.position
		b.size = k.size
	_ridisegna()


func _ridisegna() -> void:
	_vista.render_target_update_mode = SubViewport.UPDATE_ONCE
	_scritte.queue_redraw()


func accendi_tasto(t: String, acceso: bool) -> void:
	(tasti[t] as Button).add_theme_color_override("font_color", Color("ffb340") if acceso else Color("e8edf2"))


## Gira la manopola del multimetro sulla posizione.
func gira(posizione: String) -> void:
	_scelto = posizione
	if _manopola:
		var c: Array = d.manopola
		var o := Vector3(c[0], 0, -c[1]) / 1000.0
		var b := Basis(Vector3.UP, -deg_to_rad(d.giro[posizione]))
		_manopola.transform = Transform3D(b, o - b * o)
	_ridisegna()


func _scrivi() -> void:
	if not d.has("giro"):
		return
	var f := ThemeDB.fallback_font
	var corpo := int(5.6 * scala)
	for p: String in d.giro:
		var a := deg_to_rad(d.giro[p])
		var q := size / 2.0 + Vector2(d.manopola[0] + sin(a) * 34.5, -(d.manopola[1] + cos(a) * 34.5)) * scala
		_scritte.draw_string(f, q + Vector2(-20.0 * scala, corpo * 0.36), d.scritte[p], HORIZONTAL_ALIGNMENT_CENTER, 40.0 * scala, corpo, Color("ffb340") if p == _scelto else Color("dfe5ea"))
	for i in d.boccole.size():
		var b: Array = d.boccole[i]
		_scritte.draw_string(f, size / 2.0 + Vector2(b[0] - 20.0, -(b[1] + 9.0)) * scala, d.nomi_boccole[i], HORIZONTAL_ALIGNMENT_CENTER, 40.0 * scala, int(4.4 * scala), Color("dfe5ea"))


## La posizione della manopola sotto il dito, o vuoto.
func posizione_a(p: Vector2) -> String:
	if not d.has("giro"):
		return ""
	var v := (p - size / 2.0) / scala
	v = Vector2(v.x - d.manopola[0], -v.y - d.manopola[1])
	if v.length() > 46.0 or v.length() < 6.0:
		return ""
	var a := rad_to_deg(atan2(v.x, v.y))
	var chi := ""
	var meglio := 17.0
	for g: String in d.giro:
		if absf(d.giro[g] - a) < meglio:
			meglio = absf(d.giro[g] - a)
			chi = g
	return chi
