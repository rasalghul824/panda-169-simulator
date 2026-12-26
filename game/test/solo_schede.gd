extends "res://test/esegui_test.gd"
## Solo modelli in scala e testi delle ispezioni, due minuti: godot --headless --path game -s res://test/solo_schede.gd
func _esegui() -> void:
	_prova_schede()
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	_prova_testi(v)
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
