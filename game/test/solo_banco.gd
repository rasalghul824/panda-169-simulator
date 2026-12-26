extends "res://test/esegui_test.gd"
## Solo il banco da lavoro: godot --headless --path game -s res://test/solo_banco.gd
func _esegui() -> void:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	_prova_sul_banco(v)
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
