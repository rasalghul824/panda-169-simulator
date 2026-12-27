extends "res://test/esegui_test.gd"
## Officina coi clienti: godot --headless --path game -s res://test/solo_gioco.gd [-- tutti | guasto ...]
## Se le viste o i pezzi sono cambiati rifa' da solo dati/smontaggi.json: va messo nel commit.
func _esegui() -> void:
	var p: RefCounted = load("res://test/prova_gioco.gd").new()
	p.t = self
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	var prima := FileAccess.get_file_as_string(Smontaggi.FILE)
	Smontaggi.aggiorna(v, true)
	if prima != JSON.stringify(Smontaggi.dati(), "", true) + "\n":
		var f := FileAccess.open(Smontaggi.FILE, FileAccess.WRITE)
		f.store_string(JSON.stringify(Smontaggi.dati(), "", true) + "\n")
		f.close()
		print("       smontaggi.json rifatto: aggiungilo al commit")
	p.salvataggio()
	p.regole()
	p.difficili()
	p.prestazioni()
	var g := Gioco.new()
	g.visore = v
	g.file = p.FILE
	root.add_child(g)
	g.apri_menu()
	verifica(g.pagine.visible and g.pagine.pagina == "inizio", "gioco: si apre sul menu")
	g.nuova_partita()
	verifica(g.pagine.pagina == "officina" and Salvataggio.esiste(p.FILE), "gioco: partita nuova, gia' salvata")
	for i in PagineGioco.guida().pagine.size():
		g.pagine.mostra_guida(i)
	g.pagine.cassa()
	g.pagine.opzioni()
	# un guasto per ogni strada diversa; con "tutti" ogni guasto
	var scelti := []
	var strade := {}
	var senza := []
	var viste := {}
	for x in Paziente.dati().guasti:
		var s := Carriera.strada(x.colpevole)
		if s.is_empty():
			senza.append(x.colpevole)
		var chiave := "%s %s" % [s.get("vista", ""), s.get("passi", [])]
		if "tutti" in OS.get_cmdline_user_args() or x.id in OS.get_cmdline_user_args() or OS.get_cmdline_user_args().is_empty() and not viste.has(s.get("vista", "")):
			if not strade.has(chiave) or "tutti" in OS.get_cmdline_user_args():
				scelti.append(x.id)
		strade[chiave] = true
		viste[s.get("vista", "")] = true
	print("       %d strade diverse; senza smontaggio, si ripara a tempo: %s" % [strade.size(), ", ".join(senza)])
	verifica(senza.size() <= Paziente.dati().guasti.size() / 4, "gioco: quasi ogni guasto si ripara con gli attrezzi, %d no" % senza.size())
	var n := 0
	for id: String in scelti:
		var ms := Time.get_ticks_msec()
		var guai: Array = p.servi(g, id, n % 2 == 1, "clacson" if n == 0 else "")
		for x in guai.slice(0, 6):
			print("      ", x)
		verifica(guai.is_empty(), "gioco: %s servito%s, %s (%.0f s, %d MB)" % [id, ", chiudendo a meta'" if n % 2 == 1 else "", Carriera.strada(Carriera.guasto(id).colpevole).get("vista", "a tempo"), (Time.get_ticks_msec() - ms) / 1000.0, OS.get_static_memory_usage() >> 20])
		n += 1
		await process_frame  # butta via le viste chiuse: senza, la memoria cresce
	for x: Dictionary in DiagnosiAuto.casi().casi:
		var guai: Array = p.servi_caso(g, x.id)
		verifica(guai.is_empty(), "gioco: caso difficile %s servito %s" % [x.id, guai])
		await process_frame
	# officina libera: si lascia a meta' e si riprende
	g.officina_libera()
	v.apri("posteriore")
	v.attrezzi.button_pressed = true
	p.mani.t = self
	for i in 3:
		v.contenuto.set(v._passi()[v.passo][1], v._passi()[v.passo][2])
		v.passo += 1
		v._mostra_passo()
	g.esci()
	g.carriera = null
	g.apri_menu()
	g.officina_libera(true)
	verifica(v.vista == "posteriore" and v.passo == 3 and v.lavoro.attivo and v.contenuto.ruota_tolta == 1.0, "gioco: officina libera ripresa dal passo %d" % (v.passo + 1))
	p._pulisci()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)
