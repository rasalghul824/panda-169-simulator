extends "res://test/esegui_test.gd"
## Impara: tutte le lezioni nei tre modi. godot --headless --path game -s res://test/solo_scuola.gd [-- lezione ...]
## Rifa' da solo dati/scuola_viti.json se le viti di una vista sono cambiate: va messo nel commit.
func _esegui() -> void:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	var g := Gioco.new()
	g.visore = v
	g.file = "user://prova_scuola.json"
	root.add_child(g)
	g.scuola.ricordo = "user://prova_scuola.cfg"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.scuola.ricordo))
	g.apri_menu()
	_dati(g)
	_viti(v)
	var mani: RefCounted = load("res://test/prova_lavoro.gd").new()
	mani.t = self
	g.pagine.impara()
	verifica(g.pagine.pagina == "impara", "scuola: elenco aperto")
	var solo := OS.get_cmdline_user_args()
	for c: Dictionary in Scuola.dati().corsi:
		if solo and not c.id in solo:
			continue
		_guarda(g, c)
		_prova(g, c)
		_fallo(g, c, mani)
		await process_frame
	if solo.is_empty():
		_riprende(g)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.scuola.ricordo))
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


## Ogni passo ha la sua spiegazione, ogni lezione smonta tutto quello che serve e lo rimonta.
func _dati(g: Gioco) -> void:
	var usati := {}
	for c: Dictionary in Scuola.dati().corsi:
		var guai := []
		var p := g.scuola.passi_di(c)
		var nomi := p.map(func(x: Dictionary) -> String: return x.p[1])
		var valori := {}
		for x: Dictionary in p:
			if x.extra:
				usati[x.chiave] = true
				continue
			usati["%s.%s" % [c.vista, x.chiave]] = true
			if not Scuola.dati().passi[c.vista].has(x.chiave):
				guai.append("manca il testo di %s" % x.chiave)
			elif x.testo.fai.size() < 2:
				guai.append("%s spiegato in una riga" % x.chiave)
			valori[x.p[1]] = x.p[2]
		for q: String in c.passi:
			if not q.trim_suffix("!").get_slice("=", 0) in nomi:
				guai.append("%s non e' un passo della vista" % q)
		for q: String in valori:
			if not q in ["giri", "temperatura", "spurgo", "a_terra", "scaricata"] and valori[q] != 0.0:
				guai.append("%s non torna a posto" % q)
		if p.filter(func(x: Dictionary) -> bool: return x.extra).size() != c.extra.size():
			guai.append("una spiegazione in piu' non trova il suo posto")
		for id: String in c.pezzi:
			var t := Smontaggi.trova(id, id, g.visore) if FileAccess.file_exists("res://dati/parti/%s.json" % id) else {}
			if t.is_empty() or c.has("senza") or t.vista != c.vista:
				continue
			var tutti := Smontaggi._passi_di(t.vista, g.visore)
			for i: int in t.passi:
				if not tutti[i][1] in nomi:
					guai.append("per %s serve anche %s" % [id, tutti[i][1]])
		verifica(guai.is_empty(), "scuola: %s, %d passi %s" % [c.id, p.size(), guai if guai else ""])
	var persi := []
	for v: String in Scuola.dati().passi:
		for k: String in Scuola.dati().passi[v]:
			if not usati.has("%s.%s" % [v, k]):
				persi.append("%s.%s" % [v, k])
	for k: String in Scuola.dati().extra:
		if not usati.has(k):
			persi.append(k)
	verifica(persi.is_empty(), "scuola: nessuna spiegazione dimenticata %s" % [persi if persi else ""])


func _viti(v: Node) -> void:
	var nuovo := {}
	for c: Dictionary in Scuola.dati().corsi:
		v.apri(c.vista)
		for k: String in c.get("stato", {}):
			v.contenuto.set(k, float(c.stato[k]))
		for q: String in c.passi:
			q = q.trim_suffix("!").get_slice("=", 0)
			if not v.contenuto.get(q) is float or nuovo.get(c.vista, {}).has(q):
				continue
			var n := {}
			var t: Dictionary = v.lavoro._cerca(q)
			for k: String in t:
				n[t[k].id] = n.get(t[k].id, 0) + 1
			if n:
				nuovo.get_or_add(c.vista, {})[q] = n
	var testo := JSON.stringify(nuovo, "", true) + "\n"
	if not FileAccess.file_exists(Scuola.VITI) or FileAccess.get_file_as_string(Scuola.VITI) != testo:
		var f := FileAccess.open(Scuola.VITI, FileAccess.WRITE)
		f.store_string(testo)
		f.close()
		print("       scuola_viti.json rifatto: aggiungilo al commit")
	Scuola._viti_note = JSON.parse_string(testo)


func _stato(g: Gioco) -> Dictionary:
	var s := {}
	for x: Dictionary in g.scuola.passi:
		if not x.extra:
			s[x.p[1]] = g.visore.contenuto.get(x.p[1])
	return s


func _guarda(g: Gioco, c: Dictionary) -> void:
	var s := g.scuola
	g.pagine.corso(c.id)
	s.avvia(c.id, "guarda")
	var aperta := s.visible and not g.pagine.visible and s.passi.size() == s.passi_di(c).size()
	var prima := _stato(g)
	var n := s.passi.size()
	for i in mini(3, n - 1):  # avanti e indietro: tutto torna com'era
		s.fai_vedere()
		s.avanti()
	for i in mini(3, n - 1):
		s.indietro()
	var torna: bool = _stato(g) == prima and g.visore.passo == 0
	for i in n:
		if not s.passi[i].extra:
			s.fai_vedere()
		s.avanti()
	verifica(aperta and torna and g.pagine.pagina == "fine_corso" and s.fatto(c.id, "guarda") == 1 and not s.visible, "scuola: %s guardata, avanti e indietro" % c.id)


func _prova(g: Gioco, c: Dictionary) -> void:
	var s := g.scuola
	s.avvia(c.id, "prova")
	var n := s.passi.size()
	var bene := true
	for i in n:
		if s._si_chiede(i):
			bene = bene and s._corpo.get_children().filter(func(x: Node) -> bool: return x is Button).size() == 3
			s.rispondi(s.passi[i].p[0])
			bene = bene and s.mostrato_ora
		s.avanti()
	verifica(bene and s.fatto(c.id, "prova") == 1, "scuola: %s, prova superata" % c.id)


## Con gli attrezzi, sempre quelli che da' "Dammi l'attrezzo".
func _fallo(g: Gioco, c: Dictionary, _mani: RefCounted) -> void:
	var s := g.scuola
	var v: Node = g.visore
	var l: Lavoro = v.lavoro
	s.avvia(c.id, "fallo")
	var guai := []
	var n := s.passi.size()
	for i in n:
		if v.passo != i or not s.visible:
			guai.append("fermo al passo %d" % i)
			break
		var p: Array = s.passi[i].p
		guai += _svita(l, p[0])
		if l.speciale(p):
			l.dammi_attrezzo()
		if not l.premi():
			guai.append("%s non parte: %s" % [p[0], l.messaggio])
			break
		v.contenuto.set(p[1], p[2])
		v.passo = (v.passo + 1) % n
		if l.in_sospeso():
			l.dopo_il_movimento()
			guai += _svita(l, p[0])
			l.premi()
		else:
			v._mostra_passo()
	verifica(guai.is_empty() and s.fatto(c.id, "fallo") == 1, "scuola: %s fatta con gli attrezzi %s" % [c.id, guai.slice(0, 4) if guai else ""])
	if s.visible:
		s.spegni()


func _svita(l: Lavoro, passo: String) -> Array:
	for i in l.viti.size():
		for giro in 7:
			if l.viti[i].fatta:
				break
			l._mirata = i
			if not l.dammi_attrezzo():
				return ["%s: nessun attrezzo per %s" % [passo, l.viti[i].id]]
			l.lavora(i)
		if not l.viti[i].fatta:
			return ["%s: %s non finita, %s" % [passo, l.viti[i].id, l.messaggio]]
	return []


func _riprende(g: Gioco) -> void:
	var s := g.scuola
	s.avvia("pastiglie", "guarda")
	for i in 5:
		s.avanti()
	g.esci()
	verifica(g.pagine.pagina == "corso" and s.segnalibro("pastiglie").get("passo", 0) == 5, "scuola: uscendo resta il segnalibro")
	s.avvia("pastiglie", "guarda", s.segnalibro("pastiglie"))
	verifica(g.visore.passo == 5 and g.visore.contenuto.ruota_tolta == 1.0, "scuola: si riprende dal passo 6")
	s.avvia("pastiglie", "prova")
	while not s._si_chiede(g.visore.passo):
		s.avanti()
	s.rispondi("sbagliato")
	s.rispondi(s._p()[0])
	verifica(s.sbagli == 1, "scuola: la risposta sbagliata si conta")
	g.apri_menu()
	verifica(not s.visible and g.visore.get_node("UI/Pannello").visible and g.passi().is_empty(), "scuola: tornando al menu il Visore e' come prima")
	verifica(Scuola.per_pezzo("pastiglia_freno_ant").id == "pastiglie", "scuola: dal pezzo del cliente si arriva alla lezione")
