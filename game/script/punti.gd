class_name Punti
extends RefCounted
## Punti comuni di sterzo e impianto freni, da res://dati/impianto.json: gli stessi usati dai modelli e dai test. In mm.

static var _dati := {}


static func numero(nome: String) -> float:
	return _leggi()[nome]


static func punto(nome: String) -> Vector3:
	var p: Array = _leggi()[nome]
	return Vector3(p[0], p[1], p[2])


static func _leggi() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/impianto.json"))
	return _dati
