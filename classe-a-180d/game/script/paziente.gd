class_name Paziente
extends RefCounted
## L'auto sul ponte: quale guasto ha e che cosa rispondono le prove. Dati in res://dati/diagnosi.json.
## Un guasto dice da solo che cosa si legge (`esiti`: prova -> testo); dove tace vale il testo da sano della prova.
## Un guasto con `circuito` porta con se' quello dello schema elettrico. Due guasti insieme: "uno+due".
## I conti del motore diesel, le centraline e i codici arrivano ai passi 19, 22 e 23: finche' non ci sono, `parametri`, `codici` e
## `spie` restano vuoti invece di inventare valori.

static var _dati := {}

var guasto := {}           ## Il primo, se sono piu' d'uno.
var guasti := []
var id_circuito := ""
var esiti := {}
var p := {"ondulazione": 0.0}  ## Grandezze che si vedono negli strumenti.
var circuito: Circuito
var stato := "fermo"       ## fermo, mar
var acceso := false
var gira := false


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/diagnosi.json"))
	return _dati


## Numero con la virgola.
static func virgola(x: float, cifre := 1) -> String:
	return ("%." + str(cifre) + "f") % x if cifre == 0 else (("%." + str(cifre) + "f") % x).replace(".", ",")


static func scheda_guasto(i: String) -> Dictionary:
	for g: Dictionary in dati().guasti:
		if g.id == i:
			return g
	return {}


static func scheda_prova(i: String) -> Dictionary:
	for d: Dictionary in dati().prove:
		if d.id == i:
			return d
	return {}


func _init(id_guasto := "") -> void:
	var elettrici := []
	for i in id_guasto.split("+", false):
		var g := scheda_guasto(i)
		if g.is_empty():
			push_error("Guasto sconosciuto: " + i)
			continue
		guasti.append(g)
		esiti.merge(g.get("esiti", {}))
		if g.has("circuito"):
			elettrici.append(g.circuito)
	guasto = guasti[0] if guasti else {}
	id_circuito = "+".join(elettrici)
	circuito = Circuito.new(id_circuito)


## Mette l'auto in uno stato: "fermo" chiave via, "mar" quadro acceso.
func metti(nuovo: String, _a_caldo := true) -> Paziente:
	stato = nuovo
	circuito.comanda({"chiave": 0 if nuovo == "fermo" else 1})
	return self


## Il motore puo' partire? Non c'e' ancora un motore.
func _puo() -> bool:
	return false


func prova(i: String) -> String:
	return esiti.get(i, scheda_prova(i).sano)


func parametri() -> Dictionary:
	return {}


func codici() -> Array:
	return []


func altre_centraline() -> Array:
	return []


func spie() -> Array:
	return []
