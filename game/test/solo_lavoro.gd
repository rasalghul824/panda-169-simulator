extends "res://test/esegui_test.gd"
## Attrezzi e serraggi, con tutte le viste smontate e rimontate vite per vite: godot --headless --path game -s res://test/solo_lavoro.gd [-- vista ...]
func _esegui() -> void:
	var p: RefCounted = load("res://test/prova_lavoro.gd").new()
	p.esegui(self)
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	p.prove_a_mano(v)
	var viste := OS.get_cmdline_user_args() if OS.get_cmdline_user_args() else PackedStringArray(["montati", "banco", "posteriore", "sospensione_post"] + v.AUTO.keys())
	for vista in viste:
		v.apri(vista)
		if not v._lavorabile():
			continue
		var ms := Time.get_ticks_msec()
		var guai: Array = p.gioca(v, vista)
		for g in guai.slice(0, 12):
			print("      ", g)
		verifica(guai.is_empty(), "lavoro: %s smontata e rimontata, %d viti a posto, %d errori (%.0f s)" % [vista, v.lavoro.collaudo().size(), v.lavoro.errori, (Time.get_ticks_msec() - ms) / 1000.0])
	for x in [["montati", true], ["motore", false]] if OS.get_cmdline_user_args().is_empty() else []:  # auto usata, e lato sinistro
		v.sinistra = x[1]
		var guai: Array = p.gioca(v, x[0], "usurati")
		for g in guai.slice(0, 8):
			print("      ", g)
		verifica(guai.is_empty(), "lavoro: %s, auto usata%s" % [x[0], ", lato sinistro" if x[1] else ""])
	v.sinistra = false
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
