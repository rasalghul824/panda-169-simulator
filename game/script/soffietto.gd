class_name Soffietto
extends Skeleton3D
## Cuffia della scatola sterzo: due ossa, un capo sulla scatola e l'altro sul tirante. Le pieghe si dividono la corsa.

const FERMO := 13.0  ## mm: bordo largo, rigido.
const CODA := 17.0   ## mm: bordo stretto, rigido.

var lunghezza := 0.0  ## Attuale, tra i due bordi, in mm.
var _riposo := 0.0
var _fascette: Array[Node3D] = []


func prepara(variante: String) -> void:
	var scheda := Parte.carica("cuffia_sterzo_ant")
	_riposo = scheda.quota("lunghezza")
	for n in ["scatola", "tirante"]:
		add_bone(n)
	var parti := Parte.separa(scheda.modello(variante))
	var tela: MeshInstance3D = parti.soffietto
	var dati: Array = (tela.mesh as ArrayMesh).surface_get_arrays(0)
	var ossa := PackedInt32Array()
	var pesi := PackedFloat32Array()
	for v: Vector3 in dati[Mesh.ARRAY_VERTEX]:
		var p := clampf((v.y * 1000.0 - FERMO) / (_riposo - FERMO - CODA), 0.0, 1.0)
		ossa.append_array([0, 1, 0, 0])
		pesi.append_array([1.0 - p, p, 0.0, 0.0])
	dati[Mesh.ARRAY_BONES] = ossa
	dati[Mesh.ARRAY_WEIGHTS] = pesi
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, dati)
	m.surface_set_material(0, tela.mesh.surface_get_material(0))
	tela.mesh = m
	tela.custom_aabb = AABB(Vector3(-2, -2, -2), Vector3(4, 4, 4))
	add_child(tela)
	tela.skin = create_skin_from_rest_transforms()
	tela.skeleton = NodePath("..")
	_fascette = [parti.fascetta_scatola, parti.fascetta_tirante]
	for f in _fascette:
		add_child(f)


## capo = bordo largo, coda = bordo stretto; +Y dei due va dalla scatola alla ruota. In mm.
func piega(capo: Transform3D, coda: Transform3D) -> void:
	var fine := coda.translated_local(Vector3(0, -_riposo, 0))
	lunghezza = capo.origin.distance_to(coda.origin)
	var a := Transform3D(capo.basis, capo.origin / 1000.0)
	var b := Transform3D(fine.basis, fine.origin / 1000.0)
	set_bone_pose(0, a)
	set_bone_pose(1, b)
	_fascette[0].transform = a
	_fascette[1].transform = b
