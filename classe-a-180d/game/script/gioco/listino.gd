class_name Listino
extends RefCounted
## Quanto costano i pezzi. Con fonte se c'e', altrimenti stimati dal nome o dal gruppo: un pezzo aggiunto domani ha gia' un prezzo. Dati: res://dati/listino.json.

static var _dati := {}


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/listino.json"))
	return _dati


## Numero di gioco senza fonte.
static func stimato(nome: String) -> float:
	return float(dati().stimati[nome])


## {euro, stato: "catalogo" o "stimato", nota}
static func prezzo(pezzo: String) -> Dictionary:
	var d := dati()
	if d.prezzi.has(pezzo):
		var p: Array = d.prezzi[pezzo]
		return {"euro": float(p[0]), "stato": "catalogo", "nota": p[2]}
	var meglio := ""
	for k: String in d.stime:
		if pezzo.begins_with(k) and k.length() > meglio.length():
			meglio = k
	if meglio:
		return {"euro": float(d.stime[meglio]), "stato": "stimato", "nota": ""}
	return {"euro": float(d.stime_gruppo.get(Parte.carica(pezzo).dati.gruppo, d.altro)), "stato": "stimato", "nota": ""}


## "84,58 €", "1.250 €"
static func euro(x: float, decimali := true) -> String:
	var t := ("%.2f" if decimali and absf(x) < 1000.0 and absf(x - roundf(x)) > 0.004 else "%.0f") % absf(x)
	var intero := t.get_slice(".", 0)
	if intero.length() > 3:
		intero = intero.left(-3) + "." + intero.right(3)
	return ("-" if x < -0.004 else "") + intero + ("," + t.get_slice(".", 1) if "." in t else "") + " €"
