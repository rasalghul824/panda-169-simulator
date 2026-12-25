class_name Circuito
extends RefCounted
## Schema elettrico calcolato: gli stessi conti di tests/circuito.py, cambiarli insieme. Dati: res://dati/schema_elettrico.json.
## Metodo dei nodi con sole resistenze; rele', comandi elettronici, alternatore e fusibili si aggiornano finche' nulla cambia piu'.

const APERTO := 1e9      ## ohm di un contatto aperto.
const PERDITA := 1e-6    ## siemens verso il polo negativo, per i nodi rimasti isolati.
const SCATTO := 7.0      ## volt che attirano un rele'.
const FUSIONE := 1.35    ## quante volte la portata prima che il fusibile bruci.
const AVVIA_AMPERE := 100.0
const AVVIA_VOLT := 7.5

static var _dati := {}

var e := {}              ## Elementi, con l'eventuale guasto gia' applicato.
var rami := []           ## [elemento, nodo, nodo]
var comandi := {}
var bruciati := {}
var chiusi := {}
var volt := {}
var ampere := {}
var acceso := false
var gira := false
var guasto := {}
var _nodi := []
var _indice := {}


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/schema_elettrico.json"))
	return _dati


func _init(id_guasto := "") -> void:
	e = dati().elementi.duplicate(true)
	for t in dati().tavole:
		for r: String in t.rami:
			var p := r.split(" ")
			for i in range(1, p.size(), 2):
				rami.append([p[i], p[i - 1], p[i + 1]])
	for c in dati().comandi:
		comandi[c.id] = 0
	for g in dati().guasti:
		if g.id == id_guasto:
			guasto = g
	if not guasto.is_empty():
		var f: Dictionary = guasto.effetto
		if f.has("corto"):
			e["corto"] = {"nome": "Filo a massa", "tipo": "filo", "r": 0.02}
			rami.append(["corto", f.corto[0], f.corto[1]])
		for i in f.get("cambia", [guasto.colpevole]):
			for k in f:
				if not k in ["corto", "cambia"]:
					e[i][k] = f[k]
	var tutti := {}
	for r in rami:
		tutti[r[1]] = true
		tutti[r[2]] = true
	tutti.erase("0")
	_nodi = tutti.keys()
	_nodi.sort()
	for i in _nodi.size():
		_indice[_nodi[i]] = i
	calcola()


func comanda(nuovi: Dictionary) -> Circuito:
	comandi.merge(nuovi, true)
	calcola()
	return self


## Volt tra due nodi, come il tester: puntale rosso su a, nero su b.
func v(a: String, b := "0") -> float:
	return volt[a] - volt[b]


func _resistenza(i: String) -> float:
	var d: Dictionary = e[i]
	if d.get("r", 0.0) >= APERTO or bruciati.has(i):
		return APERTO
	match d.tipo:
		"batteria":
			return d.r_carica if chiusi.get(i, false) else d.r
		"generatore":
			return d.r if chiusi.get(i, false) else APERTO
		"filo":
			return d.r
		"carico":
			return d.ohm if d.has("ohm") else 144.0 / d.watt
		"fusibile":
			return 0.05 / d.ampere
	return d.get("r", 0.004) if chiusi.get(i, false) else APERTO


func _spinta(i: String) -> float:
	return e[i].volt if e[i].tipo in ["batteria", "generatore"] else 0.0


func _risolvi() -> void:
	var n := _nodi.size()
	var g := []
	for i in n:
		var riga := PackedFloat64Array()
		riga.resize(n + 1)
		riga[i] = PERDITA
		g.append(riga)
	for r in rami:
		var y := 1.0 / _resistenza(r[0])
		var s := _spinta(r[0]) * y if y > 1.0 / APERTO else 0.0
		for q in [[r[1], r[2], -1.0], [r[2], r[1], 1.0]]:
			if q[0] == "0":
				continue
			var a: int = _indice[q[0]]
			g[a][a] += y
			g[a][n] += q[2] * s
			if q[1] != "0":
				g[a][_indice[q[1]]] -= y
	# Eliminazione di Gauss: la matrice ha la diagonale dominante, non serve scambiare righe. Quasi tutti gli zeri si saltano.
	for k in n:
		var pk: PackedFloat64Array = g[k]
		var usati := []
		for c in range(k + 1, n + 1):
			if pk[c] != 0.0:
				usati.append(c)
		for i in range(k + 1, n):
			var ri: PackedFloat64Array = g[i]
			if ri[k] != 0.0:
				var m := ri[k] / pk[k]
				for c in usati:
					ri[c] -= m * pk[c]
				g[i] = ri
	var x := PackedFloat64Array()
	x.resize(n)
	for k in range(n - 1, -1, -1):
		var somma: float = g[k][n]
		for c in range(k + 1, n):
			if g[k][c] != 0.0:
				somma -= g[k][c] * x[c]
		x[k] = somma / g[k][k]
	volt = {"0": 0.0}
	for i in n:
		volt[_nodi[i]] = x[i]
	ampere = {}
	for r in rami:
		var o := _resistenza(r[0])
		ampere[r[0]] = (volt[r[1]] - volt[r[2]] + _spinta(r[0])) / o if o < APERTO else 0.0


func _comandato(d: Dictionary) -> bool:
	var quando: Dictionary = d.get("quando", {})
	for k in quando:
		if not float(comandi[k]) in quando[k]:
			return false
	return true


## Quali contatti sono chiusi, date le tensioni di adesso.
func _stati() -> Dictionary:
	var tra := {}
	for r in rami:
		tra[r[0]] = absf(volt[r[1]] - volt[r[2]])
	var out := {}
	for i in e:
		var d: Dictionary = e[i]
		match d.tipo:
			"interruttore":
				out[i] = _comandato(d)
			"rele":
				out[i] = tra[d.bobina] > SCATTO
			"batteria":  # chiuso = la sta caricando l'alternatore: oppone piu' resistenza
				out[i] = acceso and volt.a1 > d.volt
			"generatore":
				out[i] = acceso and not d.get("spento", false)
			"pilotato":
				var ok := _comandato(d)
				for c in d.get("se", []):
					ok = ok and volt[c[0]] - volt[c[1]] > c[2]
				if d.has("uno"):  # ne basta una
					ok = ok and d.uno.any(func(c: Array) -> bool: return volt[c[0]] - volt[c[1]] > c[2])
				if d.get("fermo", false):
					ok = not acceso or e.A10.get("spento", false)
				if d.get("gira", false):
					ok = ok and (acceso or gira)
				if d.get("acceso", false):
					ok = ok and acceso
				out[i] = ok
	return out


func _equilibrio() -> void:
	for giro in 40:
		var nuovi := {} if volt.is_empty() else _stati()
		chiusi = nuovi
		_risolvi()
		var peggio := ""
		var quanto := FUSIONE
		for i in e:
			if e[i].tipo == "fusibile" and not bruciati.has(i) and absf(ampere[i]) / e[i].ampere > quanto:
				peggio = i
				quanto = absf(ampere[i]) / e[i].ampere
		if peggio != "":
			bruciati[peggio] = true
		elif _stati() == nuovi:
			return


## Il motore resta acceso se ha pompa, iniettori, bobina, centralina e segnale di giri.
func puo_andare() -> bool:
	return ampere.N40 > 3.0 and ampere.N70 > 0.4 and ampere.A30 > 1.5 and chiusi.M10r and not e.K46.get("muto", false) and not e.CANc.get("muto", false)


func calcola() -> void:
	if comandi.chiave == 0:
		acceso = false
	gira = false
	_equilibrio()
	if comandi.chiave == 2 and not acceso:
		gira = ampere.A20m > AVVIA_AMPERE and v("m1", "31M") > AVVIA_VOLT
		if gira:
			_equilibrio()
			acceso = puo_andare()
	if acceso:
		if comandi.chiave == 2:  # partito: chi guida lascia la chiave
			comandi.chiave = 1
		_equilibrio()
		if not puo_andare():
			acceso = false
			_equilibrio()


func cambia_fusibili() -> void:
	bruciati.clear()
	calcola()


## Quanto fa luce una lampada: 1 = potenza di targa.
func luce(i: String) -> float:
	return ampere[i] * ampere[i] * _resistenza(i) / e[i].watt if ampere[i] != 0.0 else 0.0
