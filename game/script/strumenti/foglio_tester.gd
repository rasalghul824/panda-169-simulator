class_name FoglioTester
extends SchemaElettrico
## Lo schema elettrico come foglio di lavoro del multimetro: si toccano i fili, i puntali li tiene il multimetro.

signal cambiato

const GROSSI := {"30": "30, positivo della batteria", "15": "15, positivo sotto chiave", "30P": "30P, positivo in abitacolo", "87": "87, uscita del relè T09", "31": "31, la scocca", "31M": "31M, il motore", "31E": "31E, massa delle centraline", "a1": "a1, polo più della batteria", "0": "0, polo meno della batteria", "50": "50, comando del motorino"}

var ponte := []              ## I due nodi uniti da un filo volante.
var mostra_dove: Array = []  ## Nodi e pezzi da toccare adesso: li segna il tutorial.


func apparecchia(c: Circuito) -> Control:
	circuito = c
	esercizio = true  # i colori non aiutano: serve il tester
	foglio = Control.new()
	foglio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	foglio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foglio.clip_contents = true
	foglio.mouse_filter = Control.MOUSE_FILTER_STOP
	foglio.draw.connect(_disegna)
	foglio.gui_input.connect(_tocco)
	foglio.resized.connect(func() -> void:
		_impagina()
		foglio.queue_redraw())
	return foglio


func _disegna() -> void:
	super()
	if ponte and _nodi.has(ponte[0]) and _nodi.has(ponte[1]):
		var a := _punto_del_nodo(ponte[0], false)
		var b := _punto_del_nodo(ponte[1], true)
		foglio.draw_polyline(PackedVector2Array([a, a.lerp(b, 0.3) + Vector2(26, -14), a.lerp(b, 0.7) + Vector2(26, 14), b]), Color("7ce0ff"), 3.0, true)
	for x: String in mostra_dove:
		if _nodi.has(x):
			var n: Array = _nodi[x]
			var q := Rect2(n[1] - 9.0, n[0] - 9.0, n[2] - n[1] + 18.0, 18.0)
			foglio.draw_rect(q, Color("ffb340", 0.16))
			foglio.draw_rect(q, Color("ffb340"), false, 2.0)
		for s: Array in _simboli:
			if s[0] == x:
				foglio.draw_rect((s[1] as Rect2).grow(6.0), Color("ffb340"), false, 2.5)


## Un nodo detto a parole: "tra F22 e N40", o il suo nome se e' uno dei fili grossi.
static func nome_nodo(n: String) -> String:
	if GROSSI.has(n):
		return GROSSI[n]
	for t: Dictionary in Circuito.dati().tavole:
		for r: String in t.rami:
			var p := r.split(" ")
			var i := p.find(n)
			if i > 0 and i < p.size() - 1:
				return "%s, tra %s e %s" % [n, p[i - 1], p[i + 1]]
	return n


func mostra_tavola(i: int) -> void:
	_pagina = i
	_impagina()
	foglio.queue_redraw()


func _aggiorna() -> void:
	foglio.queue_redraw()
	cambiato.emit()


## I comandi dell'auto che hanno effetto sui pezzi di questa tavola.
func comandi() -> Array:
	var out := ["chiave"]
	for r: String in Circuito.dati().tavole[_pagina].rami:
		var p := r.split(" ")
		for i in range(1, p.size(), 2):
			for k: String in circuito.e[p[i]].get("quando", {}):
				if not k in out:
					out.append(k)
	return Circuito.dati().comandi.filter(func(c: Dictionary) -> bool: return c.id in out)


func tocca(nodo: String, col_nero := false) -> void:
	if col_nero:
		nero = nodo
	else:
		rosso = nodo
	_aggiorna()
