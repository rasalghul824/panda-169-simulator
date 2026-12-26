extends "res://test/esegui_test.gd"
## Solo le viste coi pulsanti e le animazioni, un quarto d'ora: godot --headless --path game -s res://test/solo_viste.gd
func _esegui() -> void:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	await _prova_viste(v)
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
