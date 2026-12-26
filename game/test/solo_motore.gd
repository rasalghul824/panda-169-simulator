extends "res://test/esegui_test.gd"
## Solo la vista Motore: godot --headless --path game -s res://test/solo_motore.gd
func _esegui() -> void:
	_prova_motore()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
