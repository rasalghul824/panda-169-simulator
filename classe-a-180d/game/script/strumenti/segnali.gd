class_name Segnali
extends RefCounted
## Le tensioni che cambiano nel tempo, per oscilloscopio e multimetro. Si calcolano dallo stato dell'auto (Paziente), non sono immagini.
## Punti e misure degli apparecchi in res://dati/strumenti.json.
## Per ora ci sono solo i punti del banco elettrico: batteria, uscita del rele' e un generatore di segnali d'officina.
## I sensori dell'auto (giri, pressione rail, candelette...) arrivano coi passi 18-23: un caso nuovo in `valore`, uno in `ohm`.

static var _dati := {}

var paz: Paziente
var stato := "fermo"         ## fermo, mar
var acceso := false
var giri := 0.0
var volt := {}
var _spenti := {}


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/strumenti.json"))
	return _dati


static func punto(id: String) -> Dictionary:
	for d: Dictionary in dati().punti:
		if d.id == id:
			return d
	return {}


## Fotografa l'auto in uno stato.
func prepara(di: Paziente, nuovo: String, _caldo := true) -> Segnali:
	paz = di
	stato = nuovo
	di.metti(nuovo)
	volt = di.circuito.volt.duplicate()
	di.metti("fermo")
	return self


func v(a: String, b := "31") -> float:
	return volt[a] - volt[b]


func _rumore(t: float, quanto: float) -> float:
	var x := sin(t * 1271.13 + 3.1) * 43758.547
	return (x - floorf(x) - 0.5) * quanto


## Tensione di un filo della spina rispetto al meno della batteria. `quale` = riga di `fili` in strumenti.json.
func filo(id: String, quale: int, t: float) -> float:
	return valore(id, t) if punto(id).fili[quale][3] == "segnale" else _rumore(t, 0.01)


## Valore del punto al tempo t (ms). `_passo` = ms tra due colonne dello schermo.
func valore(id: String, t: float, _passo := 0.0) -> float:
	if id.begins_with("n:"):  # un nodo dello schema
		return v(id.substr(2)) + _rumore(t, 0.03)
	match id:
		"batteria":
			return v("30", "0") + _rumore(t, 0.03)
		"rele":
			return v("k") + _rumore(t, 0.03)
		"generatore":  # onda quadra: 100 volte al secondo, accesa per il 30 per cento del tempo
			return (5.0 if fposmod(t, 10.0) < 3.0 else 0.0) + _rumore(t, 0.05)
	return 0.0


# --- quello che ne ricava un multimetro -----------------------------------------------------------------------------

## [media, efficace della parte alternata, frequenza in Hz]. Guarda una finestra abbastanza lunga per i segnali lenti.
## `rosso` e `nero` = fili della spina su cui stanno i puntali; -1 = il filo del segnale, -2 = il meno della batteria.
func misura(id: String, da := 0.0, rosso := -1, nero := -2) -> Array:
	var d := punto(id)
	var finestra: float = clampf(d.get("tdiv", 10.0) * 20.0, 4.0, 400.0)
	var n := 1600
	var passo := finestra / n
	var campioni := PackedFloat32Array()
	campioni.resize(n)
	var somma := 0.0
	for i in n:
		var t := da + i * passo
		campioni[i] = (valore(id, t) if rosso == -1 else 0.0 if rosso == -2 else filo(id, rosso, t)) - (0.0 if nero == -2 else filo(id, nero, t))
		somma += campioni[i]
	var media := somma / n
	var quadri := 0.0
	var alto := -INF
	var basso := INF
	for x in campioni:
		quadri += (x - media) * (x - media)
		alto = maxf(alto, x)
		basso = minf(basso, x)
	var salite := 0
	var prima := 0
	var ultima := 0
	var meta := (alto + basso) / 2.0
	var isteresi := (alto - basso) * 0.2
	var su := campioni[0] > meta
	for i in n:
		var x := campioni[i]
		if su and x < meta - isteresi:
			su = false
		elif not su and x > meta + isteresi:
			su = true
			salite += 1
			ultima = i
			if salite == 1:
				prima = i
	return [media, sqrt(quadri / n), (salite - 1) * 1000.0 / ((ultima - prima) * passo) if salite > 1 and alto - basso > 0.1 * maxf(d.get("vdiv", 1.0), 0.1) * 4.0 else 0.0]


## Ohm tra due fili della spina staccata, dalla parte del pezzo. -2 = massa della batteria.
func ohm_tra(id: String, a: int, b: int) -> float:
	return 0.0 if a == b else ohm(id)


## Ohm del componente a spina staccata. INF = interrotto, -1 = non si misura cosi'.
func ohm(_id: String) -> float:
	return -1.0
