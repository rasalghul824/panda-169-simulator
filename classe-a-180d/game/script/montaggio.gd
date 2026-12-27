class_name Montaggio
extends Node3D
## Base dei gruppi montati: pezzi con nome, posizione in sede e movimenti comuni.
## +Y = lato ruota, -X = alto, -Z = avanti: lato DESTRO. Il sinistro lo specchia chi lo mostra.

var mano := 1.0  ## -1 a sinistra: svitare resta antiorario anche nel gruppo specchiato.
var pezzi := {}
var _sede := {}
var _vestiti := {}  ## Materiali realistici dei pezzi che si velano: [mesh, superficie] -> materiale.
var _vetri := {}


## Il primo stato e' il pezzo nuovo, il secondo (quando c'e') quello vecchio.
func _aggiungi(nome: String, id: String, usato: bool, dove := Transform3D(), padre: Node3D = self) -> void:
	_metti(nome, Parte.carica(id).modello(_stato(id, usato)), dove, padre)


func _stato(id: String, usato: bool) -> String:
	var stati: Array = Parte.carica(id).dati.varianti.keys()
	return stati[1 if usato and stati.size() > 1 else 0]


## dove = posizione in mm.
func _metti(nome: String, n: Node3D, dove: Transform3D, padre: Node3D = self) -> void:
	n.name = nome
	n.transform = Transform3D(dove.basis, dove.origin / 1000.0)
	padre.add_child(n)
	pezzi[nome] = n
	_sede[n] = n.transform


func _sposta(nome: String, via: Vector3) -> void:
	if pezzi.has(nome):
		pezzi[nome].position = _sede[pezzi[nome]].origin + via


func _nascondi(nome: String, v: float) -> void:
	if pezzi.has(nome):
		pezzi[nome].visible = v < 1.0


## Esce verso la propria testa (mm) e gira col passo del filetto finche' e' in presa.
func _svita(nome: String, corsa: float, presa: float, passo: float) -> void:
	if pezzi.has(nome):
		var s: Transform3D = _sede[pezzi[nome]]
		pezzi[nome].transform = s * Transform3D(Basis(Vector3.UP, mano * TAU * minf(corsa, presa) / passo), Vector3(0, corsa / 1000.0, 0))


## Un nodo per materiale, chiamati "prefisso materiale". Per i pezzi che nascono in sede e si muovono a parti.
func _parti(prefisso: String, id: String, variante: String, padre: Node3D = self, dove := Transform3D()) -> void:
	var p := Parte.separa(Parte.carica(id).modello(variante))
	for n in p:
		_metti(prefisso + " " + n, p[n], dove, padre)


## Specchio rispetto al piano y = mezzeria (mm): porta il lato destro sul sinistro.
static func specchio(mezzeria: float) -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * mezzeria / 1000.0, 0))


# --- Trasparenza dei getti (motore, cambio) ---------------------------------------------------------------------------
## Le mesh sotto un nodo, lui compreso.
static func mesh_di(n: Node) -> Array:
	return n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else [])


## quanto: 0 = pieno, 1 = trasparente. Chi ha il materiale realistico diventa vetro, gli altri un velo piatto.
func _vela_mesh(mesh: Array, quanto: float) -> void:
	for m: MeshInstance3D in mesh:
		for i in m.mesh.get_surface_count():
			var vestito: Variant = _vestiti.get([m, i])
			m.set_surface_override_material(i, vestito if quanto == 0.0 else _vetro(quanto) if vestito else _velo_piatto(m.mesh.surface_get_material(i), quanto))
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if quanto > 0.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_ON


## Dopo LibreriaMateriali.vesti: ricorda i materiali, cosi' tornano quando finisce la trasparenza.
func _ricorda(mesh: Array) -> void:
	for m: MeshInstance3D in mesh:
		for i in m.mesh.get_surface_count():
			_vestiti[[m, i]] = m.get_surface_override_material(i)


func _vetro(quanto: float) -> Material:
	if not _vetri.has("vetro"):
		_vetri.vetro = ShaderMaterial.new()
		_vetri.vetro.shader = load("res://materiali/shader/velo.gdshader")
	_vetri.vetro.set_shader_parameter("quanto", quanto)
	return _vetri.vetro


## Vetro colorato per le viste che velano con material_override: un materiale per chiave, che poi si puo' solo sbiadire.
func _vetro_colorato(chiave: Variant, colore: Color, quanto: float, fondo := 0.05) -> ShaderMaterial:
	if not _vetri.has(chiave):
		var v := ShaderMaterial.new()
		v.shader = load("res://materiali/shader/velo.gdshader")
		v.set_shader_parameter("lucido", 0.15)
		_vetri[chiave] = v
	_vetri[chiave].set_shader_parameter("fondo", fondo)
	_vetri[chiave].set_shader_parameter("tinta", colore)
	_vetri[chiave].set_shader_parameter("quanto", quanto)
	return _vetri[chiave]


func _velo_piatto(m: BaseMaterial3D, quanto: float) -> Material:
	if not _vetri.has(m):
		var c := m.duplicate() as BaseMaterial3D
		c.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		c.metallic = 0.0
		c.cull_mode = BaseMaterial3D.CULL_BACK
		_vetri[m] = c
	_vetri[m].albedo_color = Color(0.55, 0.65, 0.75, lerpf(1.0, 0.07, quanto))
	return _vetri[m]
