extends "res://test/esegui_test.gd"
## Solo l'impianto elettrico, un minuto: godot --headless --path game -s res://test/solo_elettrico.gd
func _esegui() -> void:
	load("res://test/prova_elettrico.gd").new().esegui(self)
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	for g in ["Batteria", "Elettrico", "Sensori", "Cablaggi"]:
		for id in v.GRUPPI[g]:
			v.apri(id)
			for s in v.parte.dati.varianti:
				v.mostra(s)
				v._azione()
				verifica(v.esito.text.length() > 40, "pulsanti: %s %s" % [id, s])
	for id in ["impianto_elettrico", "schema_elettrico"]:
		v.apri(id)
		for i in 3:
			v._azione()
			await create_timer(1.1).timeout
		verifica(v.passo == 3, "vista %s, tre passi coi pulsanti" % id)
	v.mostra("usurati")
	v._azione()
	v._azione()
	await create_timer(1.1).timeout
	verifica(v.contenuto.risolto and "TROVATO" in v.contenuto._nome.text, "schema: soluzione dal pulsante")
	v._azione()
	await create_timer(1.3).timeout
	verifica(not v.contenuto.risolto and "IL CLIENTE" in v.esito.text, "schema: un altro guasto")
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
