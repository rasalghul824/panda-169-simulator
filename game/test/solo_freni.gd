extends "res://test/esegui_test.gd"
## Solo la vista Freni, mezzo minuto: godot --headless --path game -s res://test/solo_freni.gd
func _esegui() -> void:
	_prova_impianto_freni()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
