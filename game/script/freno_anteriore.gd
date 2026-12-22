class_name FrenoAnteriore
extends Node3D
## Freno anteriore sinistro. Origine: asse ruota, faccia interna del disco nuovo. +Y = lato ruota.
## La pinza e' flottante: le dita seguono la pastiglia esterna, il pistoncino quella interna.

const CORSA := 0.05          ## Scostamento delle pastiglie per lato.
const APERTURA := 75.0       ## Gradi di rotazione della pinza aperta.
const PUNTA_PERNO := -0.003  ## La punta del perno resta appena dentro il disco: la fissera' il supporto.

var disco := Parte.carica("disco_freno_ant")
var pastiglia := Parte.carica("pastiglia_freno_ant")
var pinza := Parte.carica("pinza_freno_ant")
var pistoncino := Parte.carica("pistoncino_freno_ant")
var perno := Parte.carica("perno_guida_pinza_ant")

var interna: Node3D
var esterna: Node3D
var corpo: Node3D
var cerniera: Node3D  ## Ruota attorno al perno di guida e porta pinza e pistoncino.
var sporgenza := 0.0  ## Quanto esce il pistoncino dal cilindro, in mm.
var _y_interna: float
var _y_esterna: float

## 0 = pinza chiusa, 1 = aperta sul perno di guida.
var apertura := 0.0:
	set(v):
		apertura = v
		if cerniera:
			cerniera.rotation.y = deg_to_rad(APERTURA) * v

## 0 = pastiglie a contatto, 1 = scostate del tutto. Possibile solo a pinza aperta.
var scostamento := 0.0:
	set(v):
		scostamento = v
		if interna:
			interna.position.y = _y_interna - CORSA * v
			esterna.position.y = _y_esterna + CORSA * v


func monta(var_disco: String, var_pastiglia: String, var_pinza := "nuova") -> void:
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

	var asse := Vector3(-pinza.quota("distanza_guida"), 0, -pinza.quota("raggio_asse_pistoncino")) / 1000.0
	var y_pinza := _y_esterna - pinza.quota("apertura_gola") / 1000.0
	sporgenza = (_y_interna - y_pinza) * 1000.0
	cerniera = Node3D.new()
	cerniera.position = asse
	var getto := pinza.modello(var_pinza)
	getto.name = "Pinza"
	getto.position = Vector3(-asse.x, y_pinza, 0)
	var stelo := pistoncino.modello("nuovo")
	stelo.name = "Pistoncino"
	stelo.position = Vector3(-asse.x, _y_interna, 0)
	cerniera.add_child(getto)
	cerniera.add_child(stelo)
	var guida := perno.modello("nuovo")
	guida.name = "Perno"
	guida.position = asse + Vector3(0, PUNTA_PERNO, 0)
	for n in [corpo, interna, esterna, cerniera, guida]:
		add_child(n)
	apertura = apertura
	scostamento = scostamento
