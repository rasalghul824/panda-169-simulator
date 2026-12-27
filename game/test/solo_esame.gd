extends "res://test/esegui_test.gd"
## Esame finale: domande, voti, interruzioni, auto da riparare. godot --headless --path game -s res://test/solo_esame.gd
var g: Gioco


func _esame() -> Esame:
	return g.pagine._corpo.get_child(0)


func _esegui() -> void:
	Esame.ricordo = "user://prova_esame.cfg"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Esame.ricordo))
	_dati()
	_voti()
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	g = Gioco.new()
	g.visore = v
	g.file = "user://prova_esame.json"
	root.add_child(g)
	g.elettrica.ricordo = Esame.ricordo
	await _giro(true)
	verifica(Esame.risultato().promosso and is_equal_approx(Esame.risultato().totale, 1.0), "esame: tutto giusto, superato")
	g.pagine._gruppo = ""
	g.pagine.impara()
	verifica(g.pagine._corpo.find_children("*", "Button", true, false).any(func(b: Button) -> bool: return b.text == "Esame finale: superato"), "esame: si vede in Impara")
	await _giro(false)
	verifica(not Esame.risultato().promosso and Esame.risultato().auto == 0 and Esame._leggi_carta("superato").totale == 1.0, "esame: tutto sbagliato, ma quello superato resta")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Esame.ricordo))
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _dati() -> void:
	var d := Esame.dati()
	for a in ["teoria", "meccanica", "elettronica", "sicurezza", "procedure"]:
		var tutte: Array = d[a] if d.has(a) else Esame.domande(a)
		var male := tutte.filter(func(x: Dictionary) -> bool: return x.risposte.size() != 3 or int(x.giusta) != 0 or x.dopo.length() < 30 or x.risposte[0] == x.risposte[1])
		verifica(male.is_empty() and tutte.size() >= 2 * int(d.quante[a]), "esame: %s, %d domande tra cui pescare" % [a, tutte.size()])
	var chiavi := []
	for l: Dictionary in ScuolaTeoria.dati().lezioni + ScuolaElettrica.dati().lezioni:
		for x: Dictionary in l.get("pagine", l.get("passi", [])):
			chiavi.append("%s|%s" % [l.id, x.titolo])
	verifica(d.fuori.all(func(k: String) -> bool: return k in chiavi), "esame: le domande tolte esistono")
	var guai := []
	for gruppo: Array in d.casi:
		for x: String in gruppo:
			if (DiagnosiAuto.scheda_caso(x.trim_prefix("caso:")) if x.begins_with("caso:") else Paziente.scheda_guasto(x)).is_empty():
				guai.append(x)
	verifica(guai.is_empty() and d.casi.size() == 3, "esame: le auto esistono %s" % [guai])
	var diversi := {}
	for i in 20:
		var p := Esame.sorteggia()
		diversi[str(p)] = true
		if p.size() != 26 or p.slice(23).any(func(x: Dictionary) -> bool: return x.area != "casi") or p.slice(0, 23).any(func(x: Dictionary) -> bool: return not x.giusta in x.risposte or x.risposte.size() != 3):
			guai.append(i)
	verifica(guai.is_empty() and diversi.size() == 20, "esame: ogni volta diverso, 23 domande e 3 auto")


func _voti() -> void:
	var minuti := Esame.minuti_giusti("alternatore")
	verifica(Esame.voto_caso({"trovato": true, "minuti": minuti, "sbagliati": 0}, "alternatore") == 1.0 and Esame.voto_caso({"trovato": true, "minuti": minuti, "sbagliati": 2}, "alternatore") == 0.5
		and Esame.voto_caso({"trovato": true, "minuti": 900, "sbagliati": 9}, "alternatore") == 0.25 and Esame.voto_caso({"trovato": false, "minuti": 0, "sbagliati": 0}, "alternatore") == 0.0, "esame: voto di un'auto")
	var p := Esame.sorteggia()
	var e := p.map(func(_x: Dictionary) -> float: return 1.0)
	verifica(Esame.giudizio(p, e).promosso, "esame: tutto giusto passa")
	e[p.find_custom(func(x: Dictionary) -> bool: return x.area == "sicurezza")] = 0.0
	var s := Esame.giudizio(p, e)
	verifica(not s.promosso and s.totale > 0.9 and not s.sicurezza, "esame: un errore di sicurezza boccia")
	e = p.map(func(_x: Dictionary) -> float: return 1.0)
	e[23] = 0.0
	verifica(Esame.giudizio(p, e).promosso, "esame: due auto su tre bastano")
	e[24] = 0.0
	verifica(not Esame.giudizio(p, e).promosso, "esame: una sola no")


func _giro(bene: bool) -> void:
	g.pagine.esame()
	_esame().comincia()
	for i in 23:
		var x: Dictionary = _esame().prove[i]
		var t: String = x.giusta if bene else x.risposte.filter(func(r: String) -> bool: return r != x.giusta)[0]
		if i == 7:  # si esce a meta' domanda, dopo aver risposto: la risposta resta quella
			_esame().rispondi(t)
			g.pagine.impara()
			verifica(Esame.a_meta() == 8, "esame: uscendo la risposta data resta")
			g.pagine.esame()
			continue
		if i == 12:
			g.pagine.impara()
			g.pagine.esame()
			verifica(_esame().esiti.size() == 12 and _esame().prove[12].domanda == x.domanda, "esame: si riprende da dove si era")
		_esame().rispondi(t)
		_esame().avanti()
	for i in 3:
		_esame().apri_caso()
		var e := g.elettrica
		verifica(e.visible and e.da_solo and e._esame.is_valid() and not e._piede.get_children().any(func(n: Node) -> bool: return n.text == "Dammi un indizio"), "esame: auto %d sul ponte, senza indizi" % (i + 1))
		if i == 1:
			g.esci()
			verifica(g.pagine.pagina == "esame" and _esame().esiti.size() == 24 and not e.visible, "esame: uscendo il caso resta da fare")
			_esame().apri_caso()
		if bene:
			for k: String in e.diagnosi.resta.duplicate():
				e.diagnosi.accusa(Paziente.scheda_guasto(k).colpevole)
			e._process(0.0)
			verifica(e._titolo.text == "Trovato!", "esame: auto %d riparata" % (i + 1))
		e._esame_finito(bene)
		await process_frame
	verifica(g.pagine.pagina == "esame" and Esame.a_meta() == 0 and Esame.risultato().aree.size() == 7, "esame: finito, competenze in sette aree")
