extends SceneTree
## Test di gioco: godot --headless --path game -s res://test/esegui_test.gd

var errori := 0
var prove := 0


func verifica(ok: bool, nome: String) -> void:
	prove += 1
	if not ok:
		errori += 1
	print("  ok   " if ok else "  ERRORE ", nome)


func _initialize() -> void:
	_esegui.call_deferred()


func _esegui() -> void:
	var p := Parte.carica("disco_freno_ant")
	verifica(p != null, "la scheda si carica")
	var h := p.quota("altezza_totale") / 1000.0
	var d := p.quota("diametro_esterno") / 1000.0
	for v in p.dati.varianti:
		var m := p.modello(v)
		var mesh: MeshInstance3D = m if m is MeshInstance3D else m.find_children("*", "MeshInstance3D", true, false)[0]
		verifica(mesh.get_aabb().size.is_equal_approx(Vector3(d, h, d)), "%s: scala reale in metri" % v)
		verifica(mesh.mesh.get_surface_count() == 2, "%s: corpo e pista hanno materiali distinti" % v)
		m.free()

	var E := DiagnosiFreni.Esito
	var prova := func(mm): return DiagnosiFreni.spessore_disco(mm, 11.0, 9.2).esito
	verifica(prova.call(11.0) == E.OK, "11,0 mm: utilizzabile")
	verifica(prova.call(9.5) == E.ATTENZIONE, "9,5 mm: vicino al limite")
	verifica(prova.call(9.2) == E.ATTENZIONE, "9,2 mm: esattamente al minimo")
	verifica(prova.call(9.19) == E.SOSTITUIRE, "9,19 mm: da sostituire")

	var visore: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(visore)
	await process_frame
	visore.get_node("%Usurato").pressed.emit()
	visore.get_node("%Misura").pressed.emit()
	verifica("9,00 mm" in visore.esito.text and "sostituire" in visore.esito.text, "i pulsanti misurano il disco usurato")
	visore.get_node("%Nuovo").pressed.emit()
	visore.get_node("%Misura").pressed.emit()
	verifica("11,00 mm" in visore.esito.text and "utilizzabile" in visore.esito.text, "i pulsanti misurano il disco nuovo")

	print("Godot: %d prove, %d errori" % [prove, errori])
	quit(1 if errori else 0)
