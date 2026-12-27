class_name Prova
extends Montaggio
## Vista del passo 0: il disco sul supporto di prova, con cinque viti. Serve a provare passi, attrezzi, coppie e officina.
## Le stesse posizioni sono in tests/test_pezzi_prova.py. Da togliere quando c'e' la ruota anteriore vera (passo 1).

const PASSI := [
	["Svita le viti", "viti_tolte", 1.0, "Cinque viti, chiave 18, in croce. Sull'auto qui ci saranno i bulloni della ruota."],
	["Togli il disco", "disco_tolto", 1.0, "Il disco è pesante: tienilo con due mani. Se è incollato dalla ruggine, colpi di mazzuolo di gomma sulla campana, mai sulla pista."],
	["Rimetti il disco", "disco_tolto", 0.0, "Pulisci la faccia d'appoggio: con lo sporco sotto il disco gira storto e il pedale vibra."],
	["Avvita le viti", "viti_tolte", 0.0, "Prima le dita, poi il cricchetto, poi la dinamometrica in croce. La coppia qui è un numero di prova, non dell'auto."],
]
const SGUARDI := {}
const VITI := 5

var centro := Vector3(-0.02, 0.0, 0.0)
var viti_tolte := 0.0:
	set(v):
		viti_tolte = v
		for i in VITI:
			_svita("vite %d" % i, v * 90.0, 27.0, 1.75)
			_nascondi("vite %d" % i, v)
var disco_tolto := 0.0:
	set(v):
		disco_tolto = v
		_sposta("disco", Vector3(0, 0.30 * v, 0))
		_nascondi("disco", v)


func monta(usato: bool, _sinistra := false) -> void:
	var d := Parte.carica("disco_freno_ant")
	var sotto := d.quota("altezza_totale") - d.quota("spessore_flangia")
	_aggiungi("supporto", "dima_prova", usato)
	_aggiungi("disco", "disco_freno_ant", usato, Transform3D(Basis(), Vector3(0, -sotto, 0)))
	for i in VITI:
		var a := TAU * i / VITI
		_aggiungi("vite %d" % i, "vite_prova", usato, Transform3D(Basis(), Vector3(cos(a), 0, -sin(a)) * d.quota("interasse_fori") / 2.0 + Vector3(0, d.quota("spessore_flangia"), 0)))


## Il piede poggia a terra: -X e' l'alto.
func suolo() -> float:
	return Parte.carica("dima_prova").quota("altezza_asse") / 1000.0
