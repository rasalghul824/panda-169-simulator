extends "res://test/esegui_test.gd"
## Suoni dell'auto: regole, pagina «Ascolta» e «Allena l'orecchio». godot --headless --path game -s res://test/solo_suoni.gd
var g: Gioco


func _st(x: Dictionary) -> Dictionary:
	var s := SuoniAuto.FERMO.duplicate()
	s.merge(x, true)
	return s


func _sente(guasto: String, x: Dictionary) -> Dictionary:
	return SuoniAuto.livelli(Paziente.new(guasto), _st(x))


func _esegui() -> void:
	_regole()
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	g = Gioco.new()
	g.visore = v
	g.file = "user://prova_suoni.json"
	root.add_child(g)
	await _pagina()
	_orecchio()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _regole() -> void:
	var guasti: Array = Paziente.dati().guasti.map(func(x: Dictionary) -> String: return x.id)
	var mancano := []
	for r: Dictionary in SuoniAuto.dati().regole:
		for x: String in r.guasti:
			if not x in guasti:
				mancano.append(x)
		if not ResourceLoader.exists("res://suoni/%s.ogg" % r.suono):
			mancano.append(r.suono)
		for k: String in r.dove:
			if not SuoniAuto.dati().posti.has(k):
				mancano.append(k)
	for k: String in SuoniAuto.dati().prove:
		if Paziente.scheda_prova(k).is_empty():
			mancano.append(k)
	verifica(mancano.is_empty(), "suoni: %d regole, tutto esiste %s" % [SuoniAuto.dati().regole.size(), mancano])
	var fermo := {"motore": 0}
	verifica(guasti.all(func(x: String) -> bool: return _sente(x, fermo).is_empty()), "suoni: auto ferma e spenta, silenzio con ogni guasto")
	var muti := []  # ogni regola si sente almeno in un modo
	for r: Dictionary in SuoniAuto.dati().regole:
		for x: String in r.guasti:
			var trovato := false
			for giri in [0.0, 820.0, 2000.0]:
				for kmh in [0.0, 12.0, 50.0, 100.0]:
					for n in 24:
						if not trovato and _sente(x, {"motore": int(giri > 0), "giri": giri, "kmh": kmh, "frizione": n & 1, "freno": n >> 1 & 1, "freddo": n >> 2 & 1, "buche": 1, "sterzo": n / 8 - 1}).has(r.suono):
							trovato = true
			if not trovato:
				for p: String in r.dove:
					trovato = trovato or _sente(x, {"motore": 1, "giri": 820.0, "dove": p, "sterzo": 1}).has(r.suono)
			if not trovato:
				muti.append([x, r.suono])
	verifica(muti.is_empty(), "suoni: ogni guasto che fa rumore si puo' sentire %s" % [muti])
	var sano := _sente("", {"motore": 1, "giri": 820.0, "kmh": 60.0, "buche": 1})
	verifica(sano.keys() == ["minimo", "rotolamento", "vento", "strada_rotta"], "suoni: auto sana %s" % [sano.keys()])
	# chi segue che cosa
	var a: Array = _sente("cuscinetto", {"motore": 1, "giri": 820.0, "kmh": 60.0}).cuscinetto
	var b: Array = _sente("cuscinetto", {"motore": 1, "giri": 3000.0, "kmh": 60.0}).cuscinetto
	var c: Array = _sente("cuscinetto", {"kmh": 30.0}).cuscinetto
	verifica(a == b and is_equal_approx(c[1], a[1] / 2.0) and c[0] < a[0], "suoni: il cuscinetto segue la velocita', non i giri")
	verifica(_sente("cuscinetto", {"kmh": 60.0, "sterzo": -1}).cuscinetto[0] > 3.0 * _sente("cuscinetto", {"kmh": 60.0, "sterzo": 1}).cuscinetto[0], "suoni: carico a sinistra, ruota destra piu' forte")
	verifica(_sente("cuscinetto", {"kmh": 60.0, "dove": "ruota_dx"}).cuscinetto[0] > 5.0 * _sente("cuscinetto", {"kmh": 60.0, "dove": "ruota_sx"}).cuscinetto[0], "suoni: sul ponte si trova il lato")
	var t: Array = _sente("tenditore", {"motore": 1, "giri": 1640.0, "dove": "cofano"}).tenditore
	verifica(is_equal_approx(t[1], 2.0) and _sente("tenditore", {"kmh": 60.0}).get("tenditore", []).is_empty(), "suoni: il tenditore segue i giri")
	verifica(_sente("cinghia_servizi", {"motore": 1, "giri": 820.0, "dove": "cofano", "freddo": 1}).has("cinghia") and not _sente("cinghia_servizi", {"motore": 1, "giri": 820.0, "dove": "cofano"}).has("cinghia"), "suoni: la cinghia fischia solo a freddo")
	verifica(_sente("semiasse", {"kmh": 12.0, "sterzo": 1}).has("semiasse") and not _sente("semiasse", {"kmh": 12.0}).has("semiasse"), "suoni: il giunto batte solo sterzando")
	verifica(_sente("reggispinta", {"motore": 1, "giri": 820.0, "frizione": 1}).has("reggispinta") and not _sente("reggispinta", {"motore": 1, "giri": 820.0}).has("reggispinta"), "suoni: il reggispinta solo col pedale giu'")
	verifica(_sente("bielletta", {"kmh": 20.0, "buche": 1, "dove": "cofano"}).size() == 0, "suoni: sul ponte niente buche")
	verifica(_sente("valvola_bruciata", {"motore": 1, "giri": 820.0}).has("minimo_tre") and _sente("bobina", {"motore": 1, "giri": 3000.0}).has("alto_due"), "suoni: a tre e a due")
	# la chiave: il rumore dice la stessa cosa della prova
	for x: Array in [["", "avvia", true], ["cinghia_rotta", "gira_a_vuoto", false], ["fusibile_pompa", "non_parte", false], ["massa_motore", "non_ce_la_fa", false], ["iniettore_perde", "avvia_lungo", true]]:
		verifica(SuoniAuto.avviamento(Paziente.new(x[0])) == [x[1], x[2]], "suoni: avviamento con %s, %s" % [x[0] if x[0] else "auto sana", SuoniAuto.avviamento(Paziente.new(x[0]))])
	var storti := []
	for x: String in guasti:
		var p := Paziente.new(x)
		p.metti("minimo")
		if SuoniAuto.avviamento(Paziente.new(x))[1] != p.acceso:
			storti.append(x)
	verifica(storti.is_empty(), "suoni: chiave e motore d'accordo su %d guasti %s" % [guasti.size(), storti])
	verifica(SuoniAuto.grattano(Paziente.new("rulli_sincro")) == [3, 4] and SuoniAuto.grattano(Paziente.new()).is_empty(), "suoni: marce che grattano")


func _pagina() -> void:
	var d := DiagnosiAuto.new()
	d.a_lezione = true
	root.add_child(d)
	d.monta(false)
	d.scegli_guasto("cuscinetto")
	d.mostra_pagina(8)
	var a := d.ascolto
	verifica(a.suoni.parte and not a.suoni.stato.motore, "ascolta: si apre a motore spento")
	a.fai("avvia")
	verifica(d.minuti == 5 and a.suoni.sta_avviando > 0.5, "ascolta: cinque minuti, una volta sola")
	for i in 200:
		a.suoni._process(0.02)
	verifica(a.suoni.stato.motore == 1 and a.suoni._voci.minimo.playing and absf(a.suoni.stato.giri - 820.0) < 1.0, "ascolta: il motore prende e resta al minimo")
	a.metti("kmh", 60.0)
	for i in 60:
		a.suoni._process(0.02)
	verifica(a.suoni._voci.cuscinetto.playing and d.minuti == 5, "ascolta: a 60 si sente il cuscinetto")
	a.metti("kmh", 0.0)
	for i in 80:
		a.suoni._process(0.02)
	verifica(not a.suoni._voci.cuscinetto.playing, "ascolta: fermi, tace")
	a.metti("dove", "abitacolo")
	a.fai("avvia")
	a.suoni.accendi()
	a.scrivi()
	for i in 4:
		await process_frame
	var alta: float = a.global_position.y + a.get_combined_minimum_size().y  # senza schermo la finestra e' quadrata: conta il minimo
	verifica(alta <= 706.0 and a.get_global_rect().end.x <= 1280.0, "ascolta: sta in 720 punti, ne vuole %d" % alta)
	d.mostra_pagina(2)
	await process_frame
	verifica(not a.suoni._voci.minimo.playing, "ascolta: cambiando pagina tace")
	d.prova("ronzio")
	d.ascolta("ronzio")
	verifica(int(d.pagina) == 8 and a.suoni.stato.dove == "ruota_dx" and a.suoni.stato.kmh == 40.0, "ascolta: dalla prova all'orecchio")
	d.scegli_guasto("sincronizzatore")
	d.mostra_pagina(8)
	verifica(a.suoni.stato.kmh == 0.0 and a.fatti.is_empty(), "ascolta: auto nuova, tutto fermo")
	a.fai("marce")
	var suonate := []
	for i in 420:
		var prima := a._marcia
		a._process(0.02)
		if a._marcia != prima and prima:
			suonate.append(a.suoni._colpo.stream == SuoniAuto.suono("grattata"))
	verifica(suonate.slice(0, 5) == [false, true, false, false, false], "ascolta: gratta solo la seconda %s" % [suonate])
	d.queue_free()
	await process_frame


func _orecchio() -> void:
	var quiz: Array = SuoniAuto.dati().quiz
	var guai := []
	for x: Dictionary in quiz:
		var s: Dictionary = x.stato.duplicate()
		if s.get("motore", 0) and not s.has("giri"):
			s.giri = 820.0
		var ora := _sente(x.guasto, s)
		var suo := ora.keys().filter(func(k: String) -> bool: return not k in ["minimo", "alto", "rotolamento", "vento", "strada_rotta"])
		if suo.size() != 1 or ora[suo[0]][0] < 0.25:
			guai.append([x.guasto, ora])
	verifica(guai.is_empty() and quiz.size() >= 15, "orecchio: %d rumori, uno per volta e ben forti %s" % [quiz.size(), guai])
	Orecchio.ricordo = "user://prova_orecchio.cfg"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Orecchio.ricordo))
	g.pagine._gruppo = ScuolaElettrica.MECCANICA
	g.pagine.impara()
	g.pagine.orecchio()
	var o: Orecchio = g.pagine._corpo.get_child(0)
	var bene := true
	for i in 10:
		var r := o.risposte()
		bene = bene and r.size() == 3 and o.domande[i].giusta in r and r[0] != r[1] and r[1] != r[2] and r[0] != r[2]
		if i == 0:
			var b := Button.new()
			o.rispondi("no", b)
			bene = bene and b.disabled and not o.risposto
			b.free()
		o.rispondi(o.domande[i].giusta, null)
		bene = bene and o.risposto
		o.avanti()
	verifica(bene and o.giuste == 9 and Orecchio.massimo() == 9, "orecchio: dieci domande, nove al primo colpo")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Orecchio.ricordo))
	verifica(PagineGioco.suoni_accesi(), "suoni: di serie accesi")
