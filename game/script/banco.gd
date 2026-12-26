class_name Banco
extends Node3D
## Banco da lavoro sotto i pezzi singoli: assi di legno vissute e due attrezzi posati. Il piano e' a y = 0.
## Solo scena: niente quote di catalogo, niente da misurare.

const LUNGO := 1.9
const PROFONDO := 0.86
const SPESSO := 0.045
const ASSI := 5
const ALTO := 0.88     ## Dal pavimento al piano.
const MASSIMO := 0.62  ## m: i pezzi piu' larghi restano sul pavimento.
const LEGNO := {"passo_mm": 430.0, "tinta": Color(0.33, 0.31, 0.29), "rilievo": 1.0, "ruvido_min": 0.42, "ruvido_max": 0.80, "grasso": 0.42, "polvere": 0.22, "macchia_mm": 160.0, "chiazza_mm": 520.0, "colature": 0.0}
const FERRO := {"tinta": Color(0.10, 0.13, 0.15), "polvere": 0.25}
## Attrezzo, giro in gradi, quanto sta indietro rispetto al pezzo.
const POSATI := [["chiave_17", 24.0, -1.0], ["pinza_becchi", -38.0, 1.0]]

var _attrezzi: Array[Node3D] = []
var _leggera := -1


func _init() -> void:
	name = "Banco"


func _monta(leggera: bool) -> void:
	for n in get_children():
		n.free()
	_attrezzi.clear()
	var largo := PROFONDO / ASSI
	for i in ASSI:
		_scatola(Vector3(LUNGO, SPESSO, largo - 0.0025), Vector3(0, -SPESSO / 2.0, (i - (ASSI - 1) / 2.0) * largo), LibreriaMateriali.di_base("legno", LEGNO, leggera, Vector3(137.0 * i, 0, 61.0 * i)))
	var ferro := LibreriaMateriali.di_base("vernice", FERRO, leggera, Vector3.ZERO)
	for x in [-1.0, 1.0]:
		for z in [-1.0, 1.0]:
			_scatola(Vector3(0.06, ALTO - SPESSO, 0.06), Vector3(x * (LUNGO / 2.0 - 0.08), -SPESSO - (ALTO - SPESSO) / 2.0, z * (PROFONDO / 2.0 - 0.07)), ferro)
	for z in [-1.0, 1.0]:
		_scatola(Vector3(LUNGO - 0.2, 0.07, 0.035), Vector3(0, -SPESSO - 0.035, z * (PROFONDO / 2.0 - 0.07)), ferro)
	var g: Node3D = load("res://modelli/attrezzi.glb").instantiate()
	for p in POSATI:
		var m: MeshInstance3D = g.get_node(NodePath(p[0])).duplicate()
		LibreriaMateriali.vesti_attrezzo(m, p[0], leggera, true)
		add_child(m)
		_attrezzi.append(m)
	g.free()


func _scatola(misura: Vector3, dove: Vector3, mat: Material) -> void:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = misura
	m.mesh = b
	m.material_override = mat
	m.position = dove
	add_child(m)


## Attrezzi sdraiati ai due lati del pezzo, senza toccarlo. `raggio` e' il mezzo ingombro in pianta, in metri.
func prepara(raggio: float, leggera: bool) -> void:
	if _leggera != int(leggera):
		_monta(leggera)
		_leggera = int(leggera)
	for i in _attrezzi.size():
		var m := _attrezzi[i] as MeshInstance3D
		var a := m.mesh.get_aabb()
		# Il lato piu' sottile va in verticale, il piu' lungo lungo il banco.
		var assi := [0, 1, 2]
		assi.sort_custom(func(p: int, q: int) -> bool: return a.size[p] < a.size[q])
		var b := Basis()
		b[assi[0]] = Vector3.UP
		b[assi[2]] = Vector3.RIGHT
		b[assi[1]] = Vector3.BACK if Basis(b[0] if assi[1] != 0 else Vector3.BACK, b[1] if assi[1] != 1 else Vector3.BACK, b[2] if assi[1] != 2 else Vector3.BACK).determinant() > 0 else Vector3.FORWARD
		b = Basis(Vector3.UP, deg_to_rad(POSATI[i][1])) * b
		var lungo := a.size[assi[2]] / 2.0
		var z: float = POSATI[i][2] * -minf(raggio + 0.07, PROFONDO / 2.0 - 0.1)
		var x := (raggio * 0.5 + lungo * 0.6) * (1.0 if i == 0 else -1.0)
		m.visible = raggio < 0.26
		m.transform = Transform3D(b, Vector3(x, a.size[assi[0]] / 2.0, z) - b * a.get_center())
