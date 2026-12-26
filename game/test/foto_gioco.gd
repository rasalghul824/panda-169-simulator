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
	g.pagine.mostra_guida(3)
	await _scatta("guida")
	g.carriera = Carriera.nuova(4)
	g.apri_officina()
	await _scatta("officina")
	var c := g.carriera
	c.clienti[0].guasto = "pastiglie_finite" if Carriera.guasto("pastiglie_finite") else Paziente.dati().guasti.filter(func(x: Dictionary) -> bool: return x.colpevole == "pastiglia_freno_ant")[0].id
	c.clienti[0].standard = Carriera.tempario(Carriera.guasto(c.clienti[0].guasto))
	c.accetta(c.clienti[0].id)
	var l := c.lavori[0]
	g.apri_lavoro(l)
	await _scatta("lavoro_nuovo")
	g.inizia_diagnosi(l)
	await _scatta("diagnosi")
	var d: DiagnosiCliente = v.contenuto
	d.prova(Carriera.guasto(l.guasto).chiave[0])
	await _scatta("diagnosi_prova")
	d.mostra_pagina(1)
	await _scatta("diagnosi_strumento")
	d.area_pezzi = "Elettrico"
	d.scelta = "alternatore"
	d.mostra_pagina(4)
	await _scatta("diagnosi_elettrico")
	d.area_pezzi = "Freni"
	d.scelta = "pastiglia_freno_ant"
	d.mostra_pagina(4)
	await _scatta("diagnosi_ordina")
	d.accusa("pastiglia_freno_ant")
	await _scatta("lavoro_ordinato")
	c.aspetta(l)
	g.inizia_riparazione(l)
	await _scatta("ripara", 2.0)
	v.lavoro.apri_cassetta(true)
	await _scatta("ripara_cassetta")
	v.lavoro.apri_cassetta(false)
	l.officina.passo = g._strada.giro
	g.inizia_riparazione(l)
	await _scatta("ripara_pezzo", 1.0)
	c.monta(l)
	c.rimontata(l, [["Vite del supporto pinza", "lenta"]])
	g.apri_lavoro(l)
	await _scatta("collaudo")
	c.collauda(l)
	g.pagine.lavoro(l)
	await _scatta("conto")
	c.rifai_viti(l)
	g.pagine.consegnata(l, c.consegna(l))
	await _scatta("consegnata")
	g.pagine.cassa()
	await _scatta("cassa")
	Salvataggio.cancella(g.file)
	quit()
