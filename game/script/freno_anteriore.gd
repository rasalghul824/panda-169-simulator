class_name FrenoAnteriore
extends Node3D
## Disco con le due pastiglie a contatto. Origine: asse ruota, faccia frenante interna del disco nuovo.
## +Y = lato ruota. Le pastiglie si scostano per lo smontaggio: la pinza arrivera' in seguito.

const CORSA := 0.05

var disco := Parte.carica("disco_freno_ant")
var pastiglia := Parte.carica("pastiglia_freno_ant")
var interna: Node3D
var esterna: Node3D
var corpo: Node3D
var _y_interna: float
var _y_esterna: float

## 0 = montate a contatto, 1 = scostate del tutto.
var scostamento := 0.0:
	set(v):
		scostamento = v
		if interna:
			interna.position.y = _y_interna - CORSA * v
			esterna.position.y = _y_esterna + CORSA * v


func monta(var_disco: String, var_pastiglia: String) -> void:
	for n in get_children():
		remove_child(n)
		n.queue_free()
	corpo = disco.modello(var_disco)
	interna = pastiglia.modello(var_pastiglia)
	esterna = pastiglia.modello(var_pastiglia)
	var nuovo := disco.quota("spessore_nuovo")
	var consumo: float = (nuovo - disco.dati.varianti[var_disco].spessore) / 2.0
	var pacco: float = pastiglia.quota("spessore_totale") - pastiglia.quota("spessore_guarnizione") \
			+ pastiglia.dati.varianti[var_pastiglia].spessore
	_y_interna = (consumo - pacco) / 1000.0
	_y_esterna = (nuovo - consumo + pacco) / 1000.0
	var raggio := -pastiglia.quota("raggio_montaggio") / 1000.0
	interna.position = Vector3(0, _y_interna, raggio)
	esterna.position = Vector3(0, _y_esterna, raggio)
	esterna.rotation = Vector3(0, 0, PI)  # stessa pastiglia, girata verso il disco
	for n in [corpo, interna, esterna]:
		add_child(n)
	scostamento = scostamento
