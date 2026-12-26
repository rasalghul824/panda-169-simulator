extends "res://test/esegui_test.gd"
## Impara, come funziona: i conti dei disegni, ogni pagina coi suoi cursori e le sue domande. godot --headless --path game -s res://test/solo_teoria.gd
const FILE := "user://prova_teoria.cfg"


func _esegui() -> void:
	_conti()
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	var g := Gioco.new()
	g.visore = v
	g.file = "user://prova_teoria.json"
	root.add_child(g)
	var t := g.teoria
	t.ricordo = FILE
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	_dati()
	for c: Dictionary in ScuolaTeoria.dati().lezioni:
		await _tema(g, c)
	t.avvia("freni")
	t.avanti()
	g.esci()
	verifica(g.pagine.pagina == "impara" and not t.visible and t.segnalibro("freni") == 1 and g.modo == "menu", "teoria: uscita col segnalibro")
	t.avvia("freni", t.segnalibro("freni"))
	verifica(t.passo == 1, "teoria: si riprende da dove si era")
	g.apri_menu()
	verifica(not t.visible and g.pagine.pagina == "inizio", "teoria: dal menu si chiude")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _conti() -> void:
	var D := DisegnoTeoria
	verifica(D.discesa(0.0) < 0.001 and is_equal_approx(snappedf(D.discesa(180.0), 0.01), 78.86), "teoria: il pistone fa tutta la corsa")
	verifica(D.discesa(90.0) > 78.86 / 2.0, "teoria: a meta' giro il pistone ha gia' passato la meta'")
	var aperte := range(0, 720, 5).filter(func(gr: int) -> bool: return (gr > 610 or gr < 105) and D.alzata(gr, D.centro_aspirazione()) + D.alzata(gr, D.centro_scarico()) > 0.1)
	verifica(aperte.is_empty(), "teoria: a fine compressione e nello scoppio il cilindro e' chiuso %s" % [aperte])
	verifica(D.alzata(468.0, D.centro_aspirazione()) > 8.1 and D.tempo(468.0) == 2 and D.tempo(250.0) == 1, "teoria: valvole aperte nel loro tempo")
	verifica(D.alzata(360.0, D.centro_aspirazione()) > 0.3 and D.alzata(360.0, D.centro_scarico()) > 0.3, "teoria: incrocio delle valvole a fine scarico")
	var scoppi := range(0, 720, 180).map(func(x: int) -> int: return range(1, 5).filter(func(n: int) -> bool: return D.gradi_di(n, x + 1.0) < 10.0)[0])
	verifica(scoppi == [1, 3, 4, 2], "teoria: ordine di scoppio %s" % [scoppi])
	verifica(is_equal_approx(D.gradi_per_dente(), 15.0), "teoria: un dente, 15 gradi")
	verifica(D.termostato(86.0) == 0.0 and D.termostato(103.0) == 1.0, "teoria: termostato")
	verifica(D.olio(820.0, 0.0) >= 0.7 and D.olio(4000.0, 0.0) >= 4.0 and D.olio(820.0, 1.0) < 0.5 and D.olio(0.0, 0.0) == 0.0, "teoria: pressioni dell'olio come nella Diagnosi")
	var f := D.frenata(20.0)
	verifica(absf(f[0] - 23.5) < 0.5 and absf(f[1] / 80.0 - pow(47.9 / 20.64, 2.0)) < 0.01, "teoria: %.1f bar e %.0f kg con 20 kg di piede" % f)
	verifica(absf(D.km_h(5, 3000.0) - 106.0) < 1.0 and absf(D.km_h(3, 3070.0) - 65.7) < 0.7, "teoria: velocita' in quinta e in terza")
	for fondo in [0.2, 0.4, 0.6, 1.0]:
		var con := D.frena(true, fondo)
		var senza := D.frena(false, fondo)
		var minima := INF
		for r: Array in con.righe:
			if r[1] > 12.0:
				minima = minf(minima, r[2] / r[1])
		var bloccata: Array = senza.righe.filter(func(r: Array) -> bool: return r[1] > 40.0 and r[2] < 1.0)
		verifica(con.metri < senza.metri and minima > 0.5 and not bloccata.is_empty(), "teoria: aderenza %.1f, con ABS %.0f m senza %.0f m, ruota mai sotto il %d%%" % [fondo, con.metri, senza.metri, minima * 100])
	for x: Array in [[0.03, 3, 99], [0.3, 0, 2]]:
		var s := [60.0, 0.0]
		var picchi := 0
		for i in 3000:
			var n := D.dondola(s[0], s[1], 0.0, x[0], 0.001)
			if s[1] > 0.0 and n[1] <= 0.0 and n[0] > 6.0:
				picchi += 1
			s = n
		verifica(picchi >= x[1] and picchi <= x[2], "teoria: smorzamento %.2f, %d rimbalzi" % [x[0], picchi])
	verifica(D.alternatore(0.0) == 0.0 and D.alternatore(820.0) < 50.0 and D.alternatore(3000.0) == 70.0, "teoria: alternatore")
	verifica(D.presa(0.0) == 1.0 and D.presa(1.0) == 0.0 and absf(D.presa(0.5) - 0.5) < 0.01, "teoria: la frizione attacca a meta'")


func _dati() -> void:
	var tutte: Array = ScuolaTeoria.dati().lezioni
	for c: Dictionary in tutte:
		var guai := []
		if not (DisegnoTeoria as Script).get_script_method_list().any(func(m: Dictionary) -> bool: return m.name == "_" + c.disegno):
			guai.append("disegno " + c.disegno)
		if c.ricorda.size() < 3 or c.numeri.length() < 20 or c.poi.is_empty():
			guai.append("scheda")
		for x: Array in c.poi:
			if (Scuola.corso(x[1]) if x[0] == "pratica" else ScuolaElettrica.corso(x[1])).is_empty():
				guai.append(x[1])
		var domande := 0
		for x: Dictionary in c.pagine:
			for q: Array in x.cursori:
				if not x.par.has(q[0]) or x.par[q[0]] < q[2] or x.par[q[0]] > q[3]:
					guai.append("%s: cursore %s" % [x.titolo, q[0]])
			for k: String in x.get("vuole", {}):
				var q: Array = x.cursori.filter(func(y: Array) -> bool: return y[0] == k)
				if q.is_empty() or x.vuole[k][0] < q[0][2] - 0.001 or x.vuole[k][1] > q[0][3] + 0.001:
					guai.append("%s: non si arriva a %s" % [x.titolo, k])
			if x.has("vuole") and x.vuole.keys().all(func(k: String) -> bool: return x.par[k] >= x.vuole[k][0] and x.par[k] <= x.vuole[k][1]):
				guai.append("%s: gia' fatto" % x.titolo)
			domande += int(x.has("domanda"))
			if x.has("domanda") and (x.risposte.size() != 3 or x.dopo.length() < 30):
				guai.append(x.titolo)
		verifica(guai.is_empty() and domande > 0, "teoria: %s completa %s" % [c.id, guai])


func _tema(g: Gioco, c: Dictionary) -> void:
	var t := g.teoria
	t.avvia(c.id)
	var bene: bool = t.visible and g.modo == "teoria" and t.disegno.tipo == c.disegno
	for i in c.pagine.size():
		var x: Dictionary = c.pagine[i]
		for k in 3:
			t.disegno.avanza(0.3)
		await process_frame
		if x.has("domanda"):
			var b := Button.new()
			bene = bene and not t.fatta
			t.rispondi(1, b)
			bene = bene and not t.fatta and b.disabled
			b.free()
			t.rispondi(0, null)
		elif x.has("vuole"):
			bene = bene and not t.fatta
			for riga in t._comandi.get_children():  # coi cursori veri, come il dito
				for n in riga.get_children():
					var qui: int = riga.get_index()
					if qui >= x.cursori.size() or not x.vuole.has(x.cursori[qui][0]):
						continue
					var w: Array = x.vuole[x.cursori[qui][0]]
					if n is HSlider:
						n.value = (w[0] + w[1]) / 2.0
					elif n is Button and n.toggle_mode:
						n.button_pressed = w[0] >= 0.5
		if not t.fatta:
			verifica(false, "teoria: %s «%s» non si finisce" % [c.id, x.titolo])
			t.fatta = true
		t.avanti()
	verifica(bene and not t.visible and g.pagine.pagina == "fine_teoria" and t.fatto(c.id) == 1, "teoria: %s, %d pagine" % [c.id, c.pagine.size()])
