extends SceneTree
## Foto delle pagine dell'officina a misura di telefono: xvfb-run godot --path game --rendering-method gl_compatibility --rendering-driver opengl3 --resolution 2400x1080 -s res://test/foto_gioco.gd -- /cartella [pagina ...]

var g: Gioco
var dove := ""


func _initialize() -> void:
	_vai.call_deferred()


func _scatta(nome: String, attesa := 0.3) -> void:
	if quali and not nome in quali:
		return
	print(nome, " ", Time.get_ticks_msec())
	await create_timer(attesa).timeout
	for i in 3:
		await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [dove, nome])
	print(nome)


var quali := []


func _vai() -> void:
	var a := OS.get_cmdline_user_args()
	dove = a[0]
	quali = Array(a.slice(1))
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	g = Gioco.new()
	g.visore = v
	g.file = "user://foto_officina.json"
	Salvataggio.cancella(g.file)
	root.add_child(g)
	g.pagine._applica_testo(true)
	g.prestazioni.set_process(false)  # le foto vogliono ogni fotogramma
	OS.low_processor_usage_mode = false
	v.officina.leggera = true
	g.apri_menu()
	await _scatta("menu", 1.5)
	g.pagine.impara()
	await _scatta("impara")
	g.carriera = Carriera.nuova(4)
	g.apri_officina()
	await _scatta("officina")
	var c := g.carriera
	c.accetta(c.clienti[0].id)
	var l := c.lavori[0]
	g.inizia_diagnosi(l)
	var d: DiagnosiCliente = v.contenuto
	d.prova(Carriera.guasto(l.guasto).chiave[0])
	await _scatta("diagnosi")
	d.mostra_pagina(5)
	await _scatta("multimetro")
	d.mostra_pagina(6)
	await _scatta("oscilloscopio", 1.0)
	d.accusa(Carriera.guasto(l.guasto).colpevole)
	c.aspetta(l)
	g.pagine.lavoro(l)
	await _scatta("lavoro")
	g.scuola.avvia("disco_prova", "guarda")
	await _scatta("lezione", 1.5)
	g.scuola.spegni()
	g.teoria.avvia("fusibile", 1)
	await _scatta("teoria", 1.0)
	Salvataggio.cancella(g.file)
	quit()
