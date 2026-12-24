extends "res://test/esegui_test.gd"
## Motore, scarico, cambio e freni senza i pulsanti: godot --headless --path game -s res://test/solo_gruppi.gd -- motore scarico
func _esegui() -> void:
	for n in OS.get_cmdline_user_args():
		call("_prova_" + n)
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
