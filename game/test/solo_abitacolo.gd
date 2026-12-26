extends "res://test/esegui_test.gd"
## Solo cellula, porte e interni, due minuti: godot --headless --path game -s res://test/solo_abitacolo.gd
func _esegui() -> void:
	_prova_abitacolo()
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	for gruppo in ["Cellula", "Porte", "Interni", "Tergi", "Rivestim."]:
		for id in v.GRUPPI[gruppo]:
			v.apri(id)
			for s in v.parte.dati.varianti:
				v.mostra(s)
				v._azione()
				verifica(v.esito.text.length() > 40, "pulsanti: %s %s" % [id, s])
		if gruppo == "Rivestim.":  # solo pezzi, la vista e' "Interni"
			continue
		v.apri(gruppo.to_lower())
		for p in v._passi():
			v._azione()
			await create_timer(1.1).timeout
			verifica(is_equal_approx(v.contenuto.get(p[1]), p[2]), "%s: %s = %s" % [gruppo, p[1], p[2]])
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
