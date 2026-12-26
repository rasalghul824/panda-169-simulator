class_name FoglioTester
extends SchemaElettrico
## Lo schema elettrico come foglio di lavoro del multimetro: si toccano i fili, i puntali li tiene il multimetro.

signal cambiato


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
