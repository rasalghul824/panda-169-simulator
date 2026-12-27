extends "res://test/esegui_test.gd"
## Impara, diagnosi elettronica: ogni lezione dall'inizio alla fine, con le misure vere. godot --headless --path game -s res://test/solo_elettrica.gd [-- lezione ...]
const FILE := "user://prova_elettrica.cfg"
var g: Gioco
var e: ScuolaElettrica


func _esegui() -> void:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	g = Gioco.new()
	g.visore = v
	g.file = "user://prova_elettrica.json"
	root.add_child(g)
	e = g.elettrica
	e.ricordo = FILE
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	_dati()
	var solo := OS.get_cmdline_user_args()
	for c: Dictionary in ScuolaElettrica.dati().lezioni:
		if solo.is_empty() or c.id in solo:
			_lezione(c)
			_da_solo(c)
			await process_frame
	if solo.is_empty():
		_pannello()
		_spina()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _dati() -> void:
	var guasti: Array = Paziente.dati().guasti.map(func(x: Dictionary) -> String: return x.id) + DiagnosiAuto.casi().casi.map(func(x: Dictionary) -> String: return "caso:" + x.id)
	var ids: Array = ScuolaElettrica.dati().lezioni.map(func(c: Dictionary) -> String: return c.id)
	verifica(ids.all(func(i: String) -> bool: return ids.count(i) == 1), "elettrica: %d lezioni" % ids.size())
	for c: Dictionary in ScuolaElettrica.dati().lezioni:
		var guai := c.guasti.filter(func(x: String) -> bool: return not x in guasti) as Array
		if c.guasti.size() < 2 or c.sicurezza.length() < 20 or c.capire.length() < 60:
			guai.append("scheda")
		var viste := {}
		for x: Dictionary in c.passi:
			if x.has("auto") and x.auto and not x.auto in guasti:
				guai.append(x.auto)
			if x.has("domanda") and (x.risposte.size() != 3 or x.dopo.length() < 30):
				guai.append(x.titolo)
			if not x.has("domanda") and not x.has("vuole"):
				guai.append(x.titolo)
			if x.has("segui") and x.vuole.has("tavola"):
				var c1: String = " ".join(Circuito.dati().tavole.filter(func(t: Dictionary) -> bool: return t.id == x.vuole.tavola)[0].rami)
				for r: Array in x.segui:
					for k: String in r[0].split(" "):
						if not k in c1.split(" "):
							guai.append("%s non e' sulla tavola" % k)
			viste["domanda" if x.has("domanda") else "misura"] = true
			if x.has("vuole") and x.vuole.has("prova") and Paziente.scheda_prova(x.vuole.prova).is_empty():
				guai.append(x.vuole.prova)
		verifica(guai.is_empty() and viste.size() == 2, "elettrica: %s completa %s" % [c.id, guai])


func _lezione(c: Dictionary) -> void:
	g.pagine.corso_elettrico(c.id)
	e.avvia(c.id)
	verifica(e.visible and g.modo == "schema" and not g.pagine.visible, "elettrica: %s aperta" % c.id)
	for i in c.passi.size():
		var x: Dictionary = c.passi[i]
		var dove := "elettrica: %s %d «%s»" % [c.id, i + 1, x.titolo]
		if x.has("domanda"):
			verifica(not e.fatto_ora(), dove + ", non si salta")
			var b := Button.new()
			e.rispondi(1, b)
			verifica(not e.risposto and b.disabled, dove + ", sbagliata")
			b.free()
			e.rispondi(0, null)
		else:
			e.fallo_per_me()
			var manca := e.condizioni(x).filter(func(q: Array) -> bool: return not q[1].call()).map(func(q: Array) -> String: return q[0])
			verifica(manca.is_empty() and int(e.diagnosi.pagina) == DiagnosiAuto.PAGINE.find(x.vuole.get("pagina", "Auto")), "%s, «Fallo per me» %s" % [dove, manca])
			if x.get("sente"):
				var ora := SuoniAuto.livelli(e.diagnosi.paziente, e.diagnosi.ascolto.suoni.stato)
				var chi: String = x.sente.trim_prefix("!")
				verifica(ora.has(chi) != x.sente.begins_with("!") and ora.get(chi, [1.0])[0] > 0.1, "%s: si sente %s" % [dove, ora])
			if x.has("dice"):
				verifica(x.dice in e.lettura(), "%s: «%s»" % [dove, e.lettura()])
			if x.has("atteso") or x.has("basso"):
				_misura(x, dove)
			if x.has("segui"):
				for k in x.segui.size() - 1:
					verifica(not e.fatto_ora(), dove + ", percorso a pezzi")
					e.avanti()
				if x.vuole.has("tavola"):
					verifica(e.diagnosi.multimetro.foglio.mostra_dove.size() > 0 and not e.diagnosi.multimetro.foglio.esercizio, dove + ", segnato e a colori")
		verifica(e.fatto_ora(), dove + ", finito")
		if i < c.passi.size() - 1:
			e.avanti()
	e.avanti()
	verifica(not e.visible and g.pagine.pagina == "fine_elettrica" and e.fatto(c.id, "guidata") == 1, "elettrica: %s finita" % c.id)


func _misura(x: Dictionary, dove: String) -> void:
	if x.vuole.pagina == "Oscilloscopio":
		var o := e.diagnosi.oscilloscopio
		var alto := -INF
		var basso := INF
		for k in 12:  # i segnali che vanno e vengono si vedono in piu' schermate
			o._process(1.0)
			alto = maxf(alto, Oscilloscopio._estremi(o.tracce[0])[1])
			basso = minf(basso, Oscilloscopio._estremi(o.tracce[0])[0])
		if x.has("basso"):
			verifica(basso >= x.basso[0] and basso <= x.basso[1], "%s: scende a %.3f, atteso %s" % [dove, basso, x.basso])
			return
		verifica(alto >= x.atteso[0] and alto <= x.atteso[1], "%s: arriva a %.3f, atteso %s" % [dove, alto, x.atteso])
		return
	if x.vuole.pagina == "Cavi":
		var c := e.diagnosi.banco.caduta()
		verifica(c >= x.atteso[0] and c <= x.atteso[1] and e.diagnosi.banco.buono(), "%s: caduta %.3f, atteso %s" % [dove, c, x.atteso])
		return
	var m := e.diagnosi.multimetro
	if x.atteso is String:
		verifica(is_inf(m.valore), "%s: %s" % [dove, m.scritto()])
	else:
		verifica(is_finite(m.valore) and m.valore >= x.atteso[0] and m.valore <= x.atteso[1], "%s: %s, atteso %s" % [dove, m.scritto(), x.atteso])
	verifica(e.lettura() != "", dove + ", si legge nel pannello")


func _da_solo(c: Dictionary) -> void:
	e.avvia(c.id, true)
	verifica(e.diagnosi.esercizio and ("caso:" + e.diagnosi.caso.id if e.diagnosi.caso else e.diagnosi.paziente.guasto.id) in c.guasti, "elettrica: %s da solo" % c.id)
	e.indizio()
	e.indizio()
	e._scrivi()
	for i: String in e.diagnosi.resta.duplicate():
		verifica(e._titolo.text != "Trovato!", "elettrica: %s, non ancora" % c.id)
		e.diagnosi.accusa(Paziente.scheda_guasto(i).colpevole)
		e._process(0.0)
	verifica(e._titolo.text == "Trovato!", "elettrica: %s, trovato" % c.id)
	e._solo_finito()
	verifica(e.fatto(c.id, "solo") == 1 and e.fatto(c.id) == 2 and g.pagine.pagina == "fine_elettrica", "elettrica: %s fatta in due modi" % c.id)


func _pannello() -> void:
	e.avvia("pompa")
	for i in 3:
		e.fallo_per_me()
		while e.riga < e._p().get("segui", []).size() - 1:
			e.avanti()
		e.avanti()
	verifica(e.passo == 3, "elettrica: al quarto passo")
	g.esci()
	verifica(g.pagine.pagina == "corso_elettrico" and e.segnalibro("pompa") == 3 and not e.visible and e.diagnosi == null, "elettrica: uscita col segnalibro")
	e.avvia("pompa", false, 9)
	verifica(e.diagnosi.paziente.guasto.id == "fusibile_pompa", "elettrica: riprendendo c'e' l'auto giusta sul ponte")
	e.avvia("va_e_viene", false, 3)
	verifica(e.diagnosi.compare == "caldo" and e.diagnosi.paziente.guasto.get("id", "") == "sensore_giri", "elettrica: riprendendo, il difetto e' gia' comparso")
	e.avvia("due_guasti", false, 3)
	verifica(e.diagnosi.resta == ["alternatore"], "elettrica: riprendendo, la batteria e' gia' cambiata")
	e.avvia("pompa", false, 9)
	e.indietro()
	e.indietro()
	verifica(e.diagnosi.paziente.guasto.id == "inerziale", "elettrica: tornando indietro torna l'auto di prima")
	g.apri_menu()
	verifica(not e.visible and g.pagine.pagina == "inizio", "elettrica: dal menu si chiude")
	for gruppo in [ScuolaElettrica.MECCANICA, ScuolaElettrica.GRUPPO]:
		g.pagine._gruppo = gruppo
		g.pagine.impara()
		verifica(ScuolaElettrica.del_gruppo(gruppo).size() >= 12, "elettrica: gruppo %s" % gruppo)
	g.pagine._gruppo = ScuolaElettrica.GRUPPO
	g.pagine.impara()
	verifica(g.pagine.pagina == "impara" and g.modo == "menu", "elettrica: elenco in Impara")


## Toccando un filo della spina il puntale ci va davvero.
func _spina() -> void:
	e.avvia("fase")
	e.diagnosi.mostra_pagina(5)
	var m := e.diagnosi.multimetro
	for p: Dictionary in Segnali.dati().punti:
		if not p.has("fili"):
			continue
		m.scegli_sensore(p.id)
		m.gira("V")
		m.spina.size = Vector2(560, m.spina.custom_minimum_size.y)
		var bene := true
		for i: int in range(p.fili.size()) + [-2]:
			var tocco := InputEventMouseButton.new()
			tocco.button_index = MOUSE_BUTTON_LEFT
			tocco.pressed = true
			tocco.position = Vector2(200, m.spina.y_del_filo(i))
			m.spina._tocco(tocco)
			bene = bene and m.puntali()[0] == i and is_finite(m.valore)
		verifica(bene and SchemaSensore.COMPITI.has(p.fili[0][3]), "spina: %s, %d fili" % [p.id, p.fili.size()])
	e.spegni()
