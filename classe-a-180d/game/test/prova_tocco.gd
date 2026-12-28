extends SceneTree
## Dita vere sull'interfaccia: tocchi e trascinamenti dalla finestra ai pulsanti e alle viti. godot --headless --path game -s res://test/prova_tocco.gd

var errori := 0


func _init() -> void:
	_vai()


func _ok(si: bool, nome: String) -> void:
	print("  ok   " if si else "  ERRORE ", nome)
	errori += 0 if si else 1


func _tasto(p: Vector2, giu: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = giu
	e.position = p
	e.global_position = p
	root.push_input(e, true)
	await process_frame


func _clic(p: Vector2) -> void:
	await _tasto(p, true)
	await _tasto(p, false)
	await process_frame


func _premi(c: Control) -> void:
	await _clic(c.get_global_rect().get_center())


func _trascina(da: Vector2, a: Vector2) -> void:
	await _tasto(da, true)
	for i in 10:
		var m := InputEventMouseMotion.new()
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		m.position = da.lerp(a, (i + 1) / 10.0)
		m.relative = (a - da) / 10.0
		root.push_input(m, true)
		await process_frame
	await _tasto(a, false)


func _vai() -> void:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.size = Vector2i(1280, 720)
	root.add_child(v)
	await process_frame
	v.apri("freno_anteriore")
	await process_frame
	var l: Lavoro = v.lavoro
	await _premi(v.attrezzi)
	_ok(l.attivo, "il pulsante Lavora accende la modalita'")
	var viti: int = v._passi().find_custom(func(p: Array) -> bool: return p[1] == "viti_pinza_tolte")
	for i in viti:  # ruota e spia sono gia' via: qui si provano le viti della pinza
		v.contenuto.set(v._passi()[i][1], 1.0)
	v.passo = viti
	v._mostra_passo()
	await create_timer(1.0).timeout
	_ok(l.fase == "svita", "passo delle viti")
	await _premi(l._in_mano)
	_ok(l._cassetta.visible, "si apre la cassetta")
	await _premi(l._schede.get_child(1))
	await _premi(l._attacchi.get_child(2))
	await process_frame
	for b in l._griglia.get_children():
		if b.get_meta("attrezzo") == "bussola_12_13":
			await _premi(b)
	_ok(l.presa.bussola == "bussola_12_13" and l.presa.leva == "cricchetto_12", "bussola presa col dito")
	l.prendi("snodato_12")
	l.presa.altra = "chiave_15"
	await _premi(l._in_mano)
	await _clic(l._schermo(l.viti[0]))
	_ok(l.viti[0].fatta, "un tocco sulla vite la svita: " + l.messaggio)
	await _premi(l._bottoni.mano)
	await _clic(l._schermo(l.viti[1]))
	_ok(l.agganciata(), "a mano: " + l.messaggio)
	var ferma: Vector2 = v.rotazione
	var c := l._schermo(l.viti[1])
	for q in 80:  # poco spazio: un quarto avanti, un quarto indietro a vuoto, come col cricchetto vero
		if l.agganciata():
			var a := c + Vector2.from_angle(0.0) * 90.0
			var b := c + Vector2.from_angle(-PI / 2.0) * 90.0
			await _trascina(a if q % 2 == 0 else b, b if q % 2 == 0 else a)
	_ok(l.viti[1].fatta and v.rotazione == ferma, "trascinando in tondo la svita, e la camera sta ferma: " + l.messaggio)
	await _trascina(Vector2(700, 120), Vector2(800, 120))
	_ok(v.rotazione != ferma, "senza chiave agganciata il dito gira la camera")
	quit(1 if errori else 0)
