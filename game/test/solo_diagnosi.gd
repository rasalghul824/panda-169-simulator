extends "res://test/esegui_test.gd"
## Solo la diagnosi: godot --headless --path game -s res://test/solo_diagnosi.gd
func _esegui() -> void:
	load("res://test/prova_diagnosi.gd").new().esegui(self)
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	v.apri("diagnosi")
	for i in v._passi().size():
		v._azione()
	verifica(v.passo == 0 and v.contenuto.quaderno.size() == 2, "diagnosi: giro guidato coi pulsanti")
	v.mostra("usurati")
	v.contenuto.dove = "Freni"
	v.contenuto.scegli_guasto()
	verifica(DiagnosiAuto.area_di(v.contenuto.paziente.guasto.colpevole) == "Freni", "diagnosi: guasto dal gruppo scelto")
	v._azione()
	v._azione()
	verifica(v.contenuto.risolto, "diagnosi: soluzione dal pulsante")
	(v.contenuto._corpo.get_child(-1) as Button).pressed.emit()
	verifica(v.parte != null and v.vista == v.parte.dati.id, "diagnosi: si apre il pezzo rovinato, %s" % v.vista)
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
