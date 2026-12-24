extends "res://test/esegui_test.gd"
## Solo la carrozzeria, un minuto: godot --headless --path game -s res://test/solo_carrozzeria.gd
func _esegui() -> void:
	_prova_carrozzeria()
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	for id in v.GRUPPI["Carrozz."]:
		v.apri(id)
		for s in v.parte.dati.varianti:
			v.mostra(s)
			v._azione()
			verifica(v.esito.text.length() > 40, "pulsanti: %s %s" % [id, s])
	v.apri("carrozzeria")
	for p in v._passi():
		v._azione()
		await create_timer(1.1).timeout
		verifica(is_equal_approx(v.contenuto.get(p[1]), p[2]), "carrozzeria: %s = %s" % [p[1], p[2]])
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
