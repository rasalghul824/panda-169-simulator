class_name Accesso
extends RefCounted
## Ci passa l'attrezzo? Raggi contro le mesh vere attorno alla vite: bussola e prolunga lungo l'asse, poi lo spazio per girare il manico.
## Le forme di molti pezzi sono stimate: se nel modello non passa niente si lavora lo stesso, con la chiave combinata (vedi Lavoro).

const RAGGIO := 0.75         ## m: oltre non arriva nessun attrezzo.
const SPICCHI := 36

var preferito := Vector3(0.6, -0.5, 0.6)  ## Dove mettere il manico quando e' libero dappertutto.
var _vicini: Array = []      ## [TriangleMesh, trasformazione inversa]
static var _solidi := {}


## Cambiando vista: le mesh di prima non servono piu', e tenerle riempie la memoria (100 MB a vista).
static func dimentica() -> void:
	_solidi.clear()


## Raccoglie le mesh visibili attorno a un punto, meno i nodi della vite.
func _init(radice: Node3D, punto: Vector3, esclusi: Array) -> void:
	for m: MeshInstance3D in radice.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or m.layers == 0 or not m.is_visible_in_tree() or m is SoftBody3D or esclusi.any(func(e: Node) -> bool: return e == m or e.is_ancestor_of(m)):
			continue
		if m.get_parent() is Skeleton3D and m.get_parent().get_parent() is Semiasse:
			continue  # le cuffie si piegano: la mesh ferma sta altrove
		var scatola := m.global_transform * m.get_aabb()
		if not scatola.grow(RAGGIO).has_point(punto):
			continue
		if not _solidi.has(m.mesh):
			_solidi[m.mesh] = m.mesh.generate_triangle_mesh()
		if _solidi[m.mesh]:
			_vicini.append([_solidi[m.mesh], m.global_transform.affine_inverse(), scatola.grow(0.001)])


func tocca(a: Vector3, b: Vector3) -> bool:
	for v in _vicini:
		if (v[2] as AABB).intersects_segment(a, b) and not (v[0] as TriangleMesh).intersect_segment(v[1] * a, v[1] * b).is_empty():
			return true
	return false


## Colonna libera lungo l'asse, tra due altezze (m) dalla punta della vite.
func asse_libero(punta: Vector3, asse: Vector3, da: float, a: float, raggio: float) -> bool:
	var u := asse.cross(Vector3.UP if absf(asse.y) < 0.9 else Vector3.RIGHT).normalized()
	for i in 8:
		var r := u.rotated(asse, TAU * i / 8.0) * raggio
		if tocca(punta + asse * da + r, punta + asse * a + r):
			return false
	return true


## Gradi liberi di fila per un manico lungo `lungo`, largo 2 * `mezzo`, tra le altezze `da` e `a`. Restituisce [gradi, direzione al centro].
func giro_libero(punta: Vector3, asse: Vector3, da: float, a: float, lungo: float, mezzo: float) -> Array:
	var u := asse.cross(Vector3.UP if absf(asse.y) < 0.9 else Vector3.RIGHT).normalized()
	var libero := []
	for i in SPICCHI:
		var d := u.rotated(asse, TAU * i / SPICCHI)
		var lato := asse.cross(d) * mezzo
		var ok := true
		for h: float in [da, a]:
			for s: Vector3 in [lato, -lato]:
				if ok and tocca(punta + asse * h + d * 0.016 + s, punta + asse * h + d * lungo + s):
					ok = false
		libero.append(ok)
	if not false in libero:
		return [360.0, _verso_camera(u, asse)]
	var meglio := 0
	var centro := u
	for i in SPICCHI:
		if not libero[i] or libero[i - 1]:
			continue
		var n := 0
		while libero[(i + n) % SPICCHI]:
			n += 1
		if n > meglio:
			meglio = n
			centro = u.rotated(asse, TAU * (i + (n - 1) / 2.0) / SPICCHI)
	return [meglio * 360.0 / SPICCHI, centro]


func _verso_camera(u: Vector3, asse: Vector3) -> Vector3:
	var d := preferito
	d -= asse * d.dot(asse)
	return d.normalized() if d.length() > 0.2 else u
