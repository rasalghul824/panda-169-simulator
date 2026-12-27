extends "res://test/prova_lavoro.gd"
## Officina coi clienti e Impara: salvataggio, regole, un cliente servito dalla porta alla cassa, le lezioni nei tre modi, la teoria.
## Rifa' da solo dati/smontaggi.json e dati/scuola_viti.json se le viste sono cambiate: vanno messi nel commit.
## godot --headless --path game -s res://test/prova_gioco.gd

const FILE := "user://prova_officina.json"


func _prove() -> void:
	var v: Node = await visore()
	_rifai(Smontaggi.FILE, func() -> Dictionary:
		Smontaggi.aggiorna(v, true)
		return Smontaggi.dati())
	salvataggio()
	_regole_officina()
	var g := Gioco.new()
	g.visore = v
	g.file = FILE
	root.add_child(g)
	g.scuola.ricordo = "user://prova_scuola.cfg"
	g.teoria.ricordo = "user://prova_scuola.cfg"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.scuola.ricordo))
	g.apri_menu()
	verifica(g.pagine.visible and g.pagine.pagina == "inizio", "si apre sul menu")
	g.nuova_partita()
	verifica(g.pagine.pagina == "officina" and Salvataggio.esiste(FILE), "partita nuova, gia' salvata")
	for i in PagineGioco.guida().pagine.size():
		g.pagine.mostra_guida(i)
	g.pagine.cassa()
	g.pagine.opzioni()
	for x: Dictionary in Paziente.dati().guasti:
		for a_meta: bool in [false, true]:
			var guai := servi(g, x.id, a_meta)
			for y in guai.slice(0, 6):
				print("      ", y)
			verifica(guai.is_empty(), "cliente servito: %s%s" % [x.id, ", chiudendo il gioco a meta'" if a_meta else ""])
			await process_frame
	g.officina_libera()
	v.attrezzi.button_pressed = true
	v.contenuto.set(v._passi()[0][1], v._passi()[0][2])
	v.passo = 1
	v._mostra_passo()
	g.esci()
	g.carriera = null
	g.apri_menu()
	g.officina_libera(true)
	verifica(v.vista == Catalogo.PRIMA and v.passo == 1 and v.lavoro.attivo, "officina libera ripresa dal passo 2")
	g.esci()
	_dati(g)
	_viti(v)
	g.pagine.impara()
	for c: Dictionary in Scuola.dati().corsi:
		_guarda(g, c)
		_prova(g, c)
		_fallo(g, c)
		await process_frame
	verifica(Scuola.per_pezzo("disco_freno_ant").id == "disco_prova", "dal pezzo del cliente si arriva alla lezione")
	for l: Dictionary in ScuolaTeoria.dati().lezioni:
		_teoria(g, l)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(g.scuola.ricordo))
	_pulisci()


func _ok(si: bool, nome: String) -> void:
	verifica(si, nome)


func _rifai(file: String, fai: Callable) -> void:
	var prima := FileAccess.get_file_as_string(file)
	var testo := JSON.stringify(fai.call(), "", true) + "\n"
	if prima != testo:
		var f := FileAccess.open(file, FileAccess.WRITE)
		f.store_string(testo)
		f.close()
		print("       %s rifatto: aggiungilo al commit" % file.get_file())


func _scrivi(file: String, testo: String) -> void:
	var f := FileAccess.open(file, FileAccess.WRITE)
	f.store_string(testo)
	f.close()


func _pulisci() -> void:
	for f in DirAccess.get_files_at("user://"):
		if f.begins_with("prova_officina"):
			DirAccess.remove_absolute("user://" + f)


# --- salvataggio ----------------------------------------------------------------------------------------------------

func salvataggio() -> void:
	_pulisci()
	var S := Salvataggio
	_ok(S.carica(FILE).esito == "vuoto" and not S.esiste(FILE), "nessun file: partita nuova")
	_ok(S.salva({"soldi": 10.5, "nome": "è così"}, FILE) and S.carica(FILE).stato == {"soldi": 10.5, "nome": "è così"}, "scritto e riletto uguale")
	_ok(S.salva({"soldi": 20.0}, FILE) and S.carica(FILE).stato.soldi == 20.0 and FileAccess.file_exists("user://prova_officina.copia.json"), "la volta dopo resta la copia")
	var buono := FileAccess.get_file_as_string(FILE)
	for x in [["troncato", buono.left(buono.length() / 2)], ["vuoto", ""], ["a caso", "\u0001\u0002 non sono json"], ["ritoccato a mano", buono.replace("20.0", "99999.0")], ["di un altro gioco", "{\"gioco\":\"altro\"}"], ["una lista", "[1,2]"]]:
		_scrivi(FILE, x[1])
		var r := S.carica(FILE)
		_ok(r.esito == "recuperato" and r.stato.soldi == 10.5 and "copia" in r.testo and FileAccess.file_exists("user://prova_officina.rovinato.json"), "file %s: si riparte dalla copia" % x[0])
	_scrivi(FILE, "rotto")
	S.salva({"soldi": 30.0}, FILE)
	_scrivi(FILE, "rotto")
	_ok(S.carica(FILE).stato.soldi == 10.5, "salvare sopra un file rovinato non butta la copia buona")
	S.salva({"soldi": 30.0}, FILE)
	DirAccess.rename_absolute(FILE, "user://prova_officina.nuovo.json")
	_ok(S.carica(FILE).stato.soldi == 30.0, "spento a meta' del salvataggio: vale il file nuovo")
	_scrivi(FILE, buono.replace("\"versione\": 1", "\"versione\": 9"))
	var f := S.carica(FILE)
	_ok(f.esito == "futuro" and f.stato.is_empty(), "file di un gioco piu' nuovo: non si tocca")
	S.salva({"soldi": 1.0}, FILE)
	_ok(FileAccess.file_exists("user://prova_officina.versione_9.json") and S.carica(FILE).stato.soldi == 1.0, "ricominciando, il file piu' nuovo resta da parte")
	_pulisci()
	_scrivi(FILE, "rotto")
	_ok(S.carica(FILE).esito == "rovinato", "rovinato e senza copia: lo dice")
	_pulisci()


# --- regole ---------------------------------------------------------------------------------------------------------

func _regole_officina() -> void:
	var c := Carriera.nuova(5)
	verifica(c.clienti.size() == mini(3, Paziente.dati().guasti.size()) and c.soldi == Listino.stimato("soldi_inizio") and c.ora() == "8:00", "si apre con i clienti che il gioco sa dare: %d" % c.clienti.size())
	for g: Dictionary in Paziente.dati().guasti:
		var l := Carriera._bianco(g.id)
		verifica(Carriera.sintomo(l) != "" and Paziente.dati().sospetti.has(g.colpevole) and Listino.prezzo(Paziente.dati().sospetti[g.colpevole].pezzo).euro > 0.0, "guasto %s: sintomo, colpevole e prezzo" % g.id)
	c.passa(90)
	verifica(c.ora() == "9:30" and c.giorno == 1, "novanta minuti")
	c.passa(9 * 60)
	verifica(c.giorno == 2 and c.ora() == "8:30", "la sera si chiude, si riprende la mattina")
	var d := Carriera.da_dati(JSON.parse_string(JSON.stringify(c.in_dati())))
	verifica(d.giorno == c.giorno and d.soldi == c.soldi and d.clienti.size() == c.clienti.size(), "la partita torna com'era")
	verifica(Carriera.da_dati({"soldi": "tanti", "lavori": ["non un lavoro"]}).soldi == Listino.stimato("soldi_inizio"), "dati strani: si tiene il buono, senza fermarsi")


# --- un cliente dalla porta alla cassa ------------------------------------------------------------------------------

func servi(g: Gioco, id: String, a_meta: bool) -> Array:
	var guai := []
	g.carriera = Carriera.nuova(3)
	var c := g.carriera
	c.clienti = [c.clienti[0]]
	c.clienti[0].merge({"guasto": id, "standard": Carriera.tempario(Carriera.guasto(id))}, true)
	if a_meta:
		c.clienti[0].auto.km = 180000  # auto vecchia: viti arrugginite
	var n: int = c.clienti[0].id
	c.accetta(n)
	var l := c.lavoro(n)
	g.apri_lavoro(l)
	g.inizia_diagnosi(l)
	var d: DiagnosiCliente = g.visore.contenuto
	for i in DiagnosiAuto.PAGINE.size():
		d.mostra_pagina(i)
	for p: String in Carriera.guasto(id).chiave:
		d.prova(p)
	if l.prove.is_empty() or l.minuti == 0:
		guai.append("le prove non finiscono nel lavoro")
	d.accusa(Carriera.guasto(id).colpevole)
	if l.ordine.is_empty():
		return guai + ["il pezzo non e' ordinato"]
	c.aspetta(l)
	if g.strada(l).is_empty():
		return guai + ["nessuno smontaggio porta al pezzo"]
	g.inizia_riparazione(l)
	guai += _smonta(g, g._strada.giro if a_meta else -1)
	if a_meta:
		g.salva()
		g.carriera = null
		g.apri_menu()
		l = g.carriera.lavoro(n)
		c = g.carriera
		g.inizia_riparazione(l)
		if g.visore.passo != g._strada.giro:
			guai.append("riaprendo si e' perso il passo: %d" % g.visore.passo)
		guai += _smonta(g, -1)
	if l.montato == "" or l.viti_male:
		guai.append("rimontata male: %s %s" % [l.montato, l.viti_male])
	g.pagine.lavoro(l)
	g.pagine._collauda(l, true)
	if not l.collaudato:
		return guai + ["il collaudo dice che il difetto resta"]
	var fine := c.consegna(l)
	g.pagine.consegnata(l, fine)
	if fine.utile <= 0.0:
		guai.append("ci si rimette: %s" % Listino.euro(fine.utile))
	return guai


func _smonta(g: Gioco, ferma: int) -> Array:
	var guai := []
	var v: Node = g.visore
	var l: Lavoro = v.lavoro
	var volte := 0
	while g.modo == "ripara" and v.passo != ferma and volte < 80:
		volte += 1
		var p: Array = v._passi()[v.passo]
		if not g.si_puo():
			return guai + ["il pezzo non e' arrivato"]
		if l.fase in ["svita", "allenta"]:
			if v.variante == "usurati":  # auto vecchia: prima lo sbloccante
				l.presa = _presa("sbloccante")
				for i in l.viti.size():
					if not l.viti[i].fatta:
						l.lavora(i)
			guai += _finisci(l, v.vista, p[1])
		var s := l.speciale(p)
		if s and l.presa.leva != s:
			l.prendi(s)
		if not l.premi():
			return guai + ["%s.%s: il passo non parte, %s" % [v.vista, p[1], l.messaggio]]
		v.contenuto.set(p[1], p[2])
		v.passo = (v.passo + 1) % v._passi().size()
		if l.in_sospeso():
			l.dopo_il_movimento()
			guai += _finisci(l, v.vista, p[1])
			l.premi()
		else:
			v._mostra_passo()
	return guai


# --- Impara ---------------------------------------------------------------------------------------------------------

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
func _fallo(g: Gioco, c: Dictionary) -> void:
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


## Ogni pagina: si portano i cursori dove chiede, si risponde giusto, si va avanti.
func _teoria(g: Gioco, l: Dictionary) -> void:
	var t := g.teoria
	t.avvia(l.id)
	var guai := []
	for i in l.pagine.size():
		if t.passo != i:
			guai.append("fermo a pagina %d" % t.passo)
			break
		var p: Dictionary = l.pagine[i]
		for k: String in p.get("vuole", {}):
			t.muovi(k, (p.vuole[k][0] + p.vuole[k][1]) / 2.0)
		if p.has("domanda"):
			t.rispondi(int(p.giusta), null)
		t.avanti()
	verifica(guai.is_empty() and t.fatto(l.id) == 1 and g.pagine.pagina == "fine_teoria", "teoria: %s %s" % [l.id, guai])
