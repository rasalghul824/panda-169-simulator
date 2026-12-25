extends "res://test/esegui_test.gd"
## Solo le prove dei materiali realistici: godot --headless --path game -s res://test/solo_materiali.gd
func _esegui() -> void:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	await _prova_materiali(v)
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
