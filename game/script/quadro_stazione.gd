class_name QuadroStazione
extends Node3D
## Rende viva la stazione di ricarica: scale graduate, lancette che si muovono e scritte sullo schermo.
## Posizioni da dati/clima.json (blender/clima.py). Si appoggia ai nodi della stazione gia' montata, nelle coordinate dell'auto.

const GIRO := 2.36        ## Mezza corsa della lancetta, radianti: lo zero e' in basso a sinistra.
## [minimo, massimo, numeri scritti, tacche piccole, nome, unita'].
const SCALE := {
	"alta": [0.0, 35.0, [0, 5, 10, 15, 20, 25, 30, 35], 35, "ALTA", "bar"],
	"bassa": [-1.0, 10.0, [-1, 0, 2, 4, 6, 8, 10], 22, "BASSA", "bar"],
	"vuoto": [0.0, 1000.0, [0, 250, 500, 750, 1000], 20, "VUOTO", "mbar"],
	"bombola": [0.0, 20.0, [0, 5, 10, 15, 20], 20, "BOMBOLA", "bar"],
}
const TINTE := {"alta": Color(0.62, 0.02, 0.02), "bassa": Color(0.02, 0.12, 0.6), "vuoto": Color(0.08, 0.08, 0.08), "bombola": Color(0.08, 0.08, 0.08)}

var valori := {"alta": 0.0, "bassa": 0.0, "vuoto": 1000.0, "bombola": 5.6}
var _lancette := {}
var _sedi := {}
var _perni := {}
var _fuori := Vector3.UP
var _schermo := Label3D.new()


## nodi: {nome: MeshInstance3D} delle quattro lancette.
func prepara(q: Dictionary, nodi: Dictionary) -> void:
	_fuori = _v(q.fuori)
	var su := _v(q.su)
	var base := Basis(su.cross(_fuori), su, _fuori)
	for n: String in SCALE:
		_lancette[n] = nodi[n]
		_sedi[n] = (nodi[n] as Node3D).transform
		_perni[n] = _v(q[n].p) / 1000.0
		_quadrante(n, Transform3D(base, _perni[n] + _fuori * 0.0093), float(q[n].raggio) / 1000.0)
	_schermo.transform = Transform3D(base, _v(q.schermo.p) / 1000.0 + _fuori * 0.0083)
	_schermo.pixel_size = 0.00018
	_schermo.font_size = 96
	_schermo.outline_size = 0
	_schermo.modulate = Color(0.62, 0.95, 0.85)
	_schermo.width = q.schermo.largo / 1000.0 / _schermo.pixel_size * 0.95
	_schermo.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_schermo.line_spacing = -8.0
	_piatta(_schermo)
	add_child(_schermo)
	mostra({})


func scrivi(t: String) -> void:
	_schermo.text = t


## Porta le lancette sui valori dati: gli altri restano dove sono.
func mostra(nuovi: Dictionary) -> void:
	for n: String in nuovi:
		valori[n] = float(nuovi[n])
	for n: String in SCALE:
		var a := -(angolo(n, valori[n]) + GIRO)
		var b := Basis(_fuori, a)
		var perno: Vector3 = _perni[n]
		_lancette[n].transform = Transform3D(b, perno - b * perno) * _sedi[n]


static func angolo(n: String, v: float) -> float:
	var s: Array = SCALE[n]
	return lerpf(-GIRO, GIRO, clampf((v - s[0]) / (s[1] - s[0]), 0.0, 1.0))


func _v(p: Array) -> Vector3:
	return Vector3(p[0], p[1], p[2])


func _piatta(l: Label3D) -> void:
	l.no_depth_test = false
	l.shaded = false
	l.double_sided = false
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC


func _scritta(dove: Transform3D, x: float, y: float, t: String, alto: float, tinta: Color) -> void:
	var l := Label3D.new()
	l.text = t
	l.font_size = 48
	l.outline_size = 0
	l.pixel_size = alto / 48.0
	l.modulate = tinta
	l.transform = dove * Transform3D(Basis(), Vector3(x, y, 0))
	_piatta(l)
	add_child(l)


func _quadrante(n: String, dove: Transform3D, r: float) -> void:
	var s: Array = SCALE[n]
	r -= 0.004
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in s[3] + 1:
		_tacca(st, lerpf(-GIRO, GIRO, float(i) / s[3]), r * 0.90, r * 0.97, 0.00035)
	for v: float in s[2]:
		_tacca(st, angolo(n, v), r * 0.84, r * 0.97, 0.0007)
		var a := angolo(n, v)
		_scritta(dove, sin(a) * r * 0.68, cos(a) * r * 0.68, str(int(v)), r * 0.22, Color(0.05, 0.05, 0.05))
	_scritta(dove, 0, r * 0.34, s[4], r * 0.13, TINTE[n])
	_scritta(dove, 0, -r * 0.40, s[5], r * 0.13, Color(0.2, 0.2, 0.2))
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = TINTE[n]
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = 0.6
	m.material_override = mat
	m.transform = dove
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)


func _tacca(st: SurfaceTool, a: float, da: float, fino: float, mezza: float) -> void:
	var d := Vector3(sin(a), cos(a), 0)
	var l := Vector3(cos(a), -sin(a), 0) * mezza
	for p: Vector3 in [d * da - l, d * fino - l, d * fino + l, d * da - l, d * fino + l, d * da + l]:
		st.set_normal(Vector3(0, 0, 1))
		st.add_vertex(p)
