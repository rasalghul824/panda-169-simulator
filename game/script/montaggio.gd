class_name Montaggio
extends Node3D
## Base dei gruppi montati: pezzi con nome, posizione in sede e movimenti comuni.
## +Y = lato ruota, -X = alto, -Z = avanti: lato DESTRO. Il sinistro lo specchia chi lo mostra.

var mano := 1.0  ## -1 a sinistra: svitare resta antiorario anche nel gruppo specchiato.
var pezzi := {}
var _sede := {}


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
