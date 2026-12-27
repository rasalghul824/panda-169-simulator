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
var guasto := {}         ## Il primo, se sono piu' d'uno.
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
		if not g.id in id_guasto.split("+"):  # due guasti insieme: "batteria_scarica+alternatore"
			continue
		if guasto.is_empty():
			guasto = g
		var f: Dictionary = g.effetto
		if f.has("corto"):
			e["corto"] = {"nome": "Filo a massa", "tipo": "filo", "r": 0.02}
			rami.append(["corto", f.corto[0], f.corto[1]])
		for i in f.get("cambia", [g.colpevole]):
			for k in f:
				if not k in ["corto", "cambia"]:
					e[i][k] = f[k]
	var tutti := {}
	for r in rami:
		tutti[r[1]] = true
		tutti[r[2]] = true
	tutti.erase("0")
	_nodi = tutti.keys()
	var fili := {}
	for r in rami:
		for n in [r[1], r[2]]:
			fili[n] = fili.get(n, 0) + 1
	_nodi.sort_custom(func(a: String, b: String) -> bool: return fili[a] < fili[b] if fili[a] != fili[b] else a < b)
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
			if d.has("ohm_riposo") and comandi.chiave == 0:  # a chiave tolta le centraline dormono
				return d.ohm_riposo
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
	var x := _gauss(g)
	volt = {"0": 0.0}
	for i in n:
		volt[_nodi[i]] = x[i]
	ampere = {}
	for r in rami:
		var o := _resistenza(r[0])
		ampere[r[0]] = (volt[r[1]] - volt[r[2]] + _spinta(r[0])) / o if o < APERTO else 0.0


## Sistema lineare: ogni riga ha i coefficienti e, in fondo, il termine noto.
static func _gauss(g: Array) -> PackedFloat64Array:
	var n := g.size()
	# Eliminazione di Gauss: la diagonale domina, non serve scambiare righe. Se una riga ha un numero in una colonna, anche la simmetrica ce l'ha:
	# si guardano solo quelle. I nodi con pochi fili vengono prima (vedi _init), cosi' la matrice resta quasi vuota.
	var colonne := []
	for k in n:
		var pk: PackedFloat64Array = g[k]
		var usati := PackedInt32Array()
		for c in range(k + 1, n):
			if pk[c] != 0.0:
				usati.append(c)
		colonne.append(usati)
		var perno := pk[k]
		var noto := pk[n]
		for i in usati:
			var ri: PackedFloat64Array = g[i]
			g[i] = null  # senza un secondo proprietario la riga non viene copiata a ogni scrittura
			var m := ri[k] / perno
			for c in usati:
				ri[c] -= m * pk[c]
			ri[n] -= m * noto
			g[i] = ri
	var x := PackedFloat64Array()
	x.resize(n)
	for k in range(n - 1, -1, -1):
		var pk: PackedFloat64Array = g[k]
		var somma := pk[n]
		for c: int in colonne[k]:
			somma -= pk[c] * x[c]
		x[k] = somma / pk[k]
	return x


## Ohm tra due punti a batteria staccata: comandi elettronici e rele' sono aperti, le altre strade in parallelo contano, come nella realta'.
## `veri` corregge gli elementi che il circuito tratta con un valore medio. INF = interrotto. Solo per il multimetro: tests/circuito.py non l'ha.
func ohm(a: String, b: String, veri := {}) -> float:
	if a == b:
		return 0.0
	var n := _nodi.size()
	var g := []
	for i in n:
		var riga := PackedFloat64Array()
		riga.resize(n + 1)
		riga[i] = PERDITA * 0.01
		g.append(riga)
	for r in rami:
		var d: Dictionary = e[r[0]]
		var o := APERTO
		if d.tipo in ["filo", "interruttore", "fusibile", "carico"] and d.get("r", 0.0) < APERTO:
			o = _resistenza(r[0])
			if d.tipo == "carico" and o < APERTO:
				o = veri.get(r[0], d.ohm if d.has("ohm") else 144.0 / d.watt * (veri.get("lampada", 1.0) if d.get("lampada", false) else 1.0))
		for q in [[r[1], r[2]], [r[2], r[1]]]:
			if q[0] != "0":
				g[_indice[q[0]]][_indice[q[0]]] += 1.0 / o
				if q[1] != "0":
					g[_indice[q[0]]][_indice[q[1]]] -= 1.0 / o
	for q in [[a, 1.0], [b, -1.0]]:
		if q[0] != "0":
			g[_indice[q[0]]][n] += q[1]
	var x := _gauss(g)
	var o := absf((x[_indice[a]] if a != "0" else 0.0) - (x[_indice[b]] if b != "0" else 0.0))
	return o if o < 4e7 else INF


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
