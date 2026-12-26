extends "res://test/esegui_test.gd"
## Strumenti elettronici della Diagnosi: segnali, multimetro, oscilloscopio, scanner. godot --headless --path game -s res://test/solo_strumenti.gd
var _d: DiagnosiAuto


func _esegui() -> void:
	_dati()
	_segnali()
	_ohm()
	_d = DiagnosiAuto.new()
	root.add_child(_d)
	_d.monta(true)
	await process_frame
	_multimetro()
	_oscilloscopio()
	_scanner()
	_ogni_guasto()
	_d.free()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _dati() -> void:
	var d := Segnali.dati()
	var ids: Array = d.punti.map(func(p: Dictionary) -> String: return p.id)
	verifica(ids.size() == 27 and ids.all(func(i: String) -> bool: return ids.count(i) == 1), "strumenti: 27 punti, nessun doppione")
	verifica(d.punti.all(func(p: Dictionary) -> bool: return p.dove.length() > 8 and p.cerca.length() > 15 and p.buono.length() > 10 and p.stato.length() > 5 and p.vdiv in Oscilloscopio.VOLT and p.tdiv in Oscilloscopio.TEMPI), "strumenti: ogni punto dice dove, che cosa guardare, quanto e' buono e da dove viene il numero")
	verifica(Paziente.dati().codici.keys().all(func(k: String) -> bool: return d.codici.has(k)), "strumenti: ogni codice dice da dove cominciare")
	var g: Node = load("res://modelli/attrezzi.glb").instantiate()
	verifica(["multimetro", "multimetro_manopola", "oscilloscopio", "scanner", "tester", "pinza_amperometrica"].all(func(n: String) -> bool: return g.get_node_or_null(n) != null), "strumenti: ci sono i modelli")
	g.free()


func _onda(guasto: String, stato: String, id: String, da := 0.0, quanto := 400.0, passo := 0.05) -> Array:
	var s := Segnali.new().prepara(Paziente.new(guasto), stato)
	var a := INF
	var b := -INF
	var t := da
	while t < da + quanto:
		var x := s.valore(id, t, passo)
		a = minf(a, x)
		b = maxf(b, x)
		t += passo
	return [a, b]


## Il guasto si vede nell'onda, e solo in quella giusta.
func _segnali() -> void:
	var sano := Segnali.new().prepara(Paziente.new(), "minimo")
	verifica(absf(sano.giri - 820.0) < 1.0 and sano.acceso, "segnali: auto sana al minimo")
	var x := sano.misura("giri")
	verifica(absf(x[2] - 820.0 / 60.0 * 58.5) < 60.0, "segnali: %d denti al secondo" % x[2])
	verifica(absf(Segnali.new().prepara(Paziente.new(), "avvio").misura("giri")[1] - 1.9) < 0.25, "segnali: in avviamento gli stessi volt della prova a mano")
	var t := 0.0
	var aperto := 0.0
	while t < 146.34:  # due giri a 820
		aperto += 0.02 if sano.valore("iniettore1", t) < 3.0 else 0.0
		t += 0.02
	verifica(absf(aperto - sano.m.tempo) < 0.1, "segnali: iniettore aperto %.2f ms, la centralina ne ordina %.2f" % [aperto, sano.m.tempo])
	for q: Array in [
		["iniettore_interrotto", "minimo", "iniettore3", 0.0, 1.0], ["", "minimo", "iniettore3", 50.0, 80.0], ["iniettore_interrotto", "minimo", "iniettore1", 50.0, 80.0],
		["bobina", "minimo", "bobina14", 0.0, 1.0], ["bobina", "minimo", "bobina23", 300.0, 340.0], ["candela_crepata", "minimo", "bobina14", 100.0, 160.0], ["candele", "minimo", "bobina14", 380.0, 420.0],
		["sensore_giri", "avvio", "giri", 0.0, 0.1], ["giri_debole", "avvio", "giri", 0.2, 1.0], ["", "avvio", "giri", 2.2, 3.6],
		["sensore_fase", "minimo", "fase", 0.0, 0.1], ["", "minimo", "fase", 4.5, 5.0], ["cinghia_rotta", "avvio", "fase", 0.0, 0.5],
		["detonazione", "minimo", "detonazione", 0.0, 2.0], ["", "minimo", "detonazione", 25.0, 60.0],
		["diodo_alternatore", "minimo", "ondulazione", 0.05, 0.4], ["batteria_scarica", "avvio", "avvio", 0.0, 400.0],
		["rete_can", "mar", "can_h", 2.4, 2.7], ["", "mar", "can_h", 3.4, 3.6], ["", "fermo", "can_h", 0.0, 0.2]]:
		var e := _onda(q[0], q[1], q[2], 0.0, 200.0, 0.01 if q[2] in ["bobina14", "bobina23", "can_h"] else 0.04)
		verifica(e[1] >= q[3] - 0.06 and e[1] <= q[4], "segnali: %s, %s in %s arriva a %.2f" % [q[0] if q[0] else "auto sana", q[2], q[1], e[1]])
	var diodo := _onda("diodo_alternatore", "minimo", "ondulazione", 0.0, 50.0, 0.02)
	var buono := _onda("", "minimo", "ondulazione", 0.0, 50.0, 0.02)
	verifica(diodo[1] - diodo[0] > 5.0 * (buono[1] - buono[0]), "segnali: il diodo bruciato scava un pozzo")
	# Cinghia avanti di un dente: la fase si sposta di 18 gradi rispetto ai denti.
	var fronti := ["", "cinghia_saltata"].map(func(g: String) -> float:
		var s := Segnali.new().prepara(Paziente.new(g), "avvio")
		var k := 10.0
		while s.valore("fase", k) < 2.5:
			k += 0.05
		return fposmod(k * s._grado, 720.0))
	verifica(absf(fronti[1] - fronti[0] - 18.0) < 0.5, "segnali: cinghia saltata, fase spostata di %.1f gradi" % (fronti[1] - fronti[0]))
	# Compressione relativa: quattro gobbe, bassa quella del cilindro 3.
	var s := Segnali.new().prepara(Paziente.new("valvola_bruciata"), "avvio")
	var gobbe := [1, 3, 4, 2].map(func(c: int) -> float: return s._sforzo((Segnali.SCOPPIO[c] + 720.0) / s._grado))
	verifica(gobbe[1] < 0.2 and gobbe[0] > 0.9 and gobbe[2] > 0.9, "segnali: valvola bruciata, manca la gobba del 3 %s" % [gobbe])
	var lenta := _onda("sonda_lenta", "minimo", "sonda_monte", 0.0, 3000.0, 5.0)
	verifica(lenta[1] < 0.65 and _onda("", "minimo", "sonda_monte", 0.0, 3000.0, 5.0)[1] > 0.75 and _onda("sonda_monte", "minimo", "sonda_monte", 0.0, 3000.0, 5.0)[1] < 0.5, "segnali: sonda lenta, buona, ferma")
	var gas := Segnali.new()
	gas.gas_mosso = true
	gas.prepara(Paziente.new("sensore_farfalla"), "mar")
	verifica(range(0, 2000, 5).any(func(k: int) -> bool: return k > 100 and gas.valore("farfalla", k) < 0.3) and not range(0, 2000, 5).any(func(k: int) -> bool:
		return sano.valore("farfalla", k) < 0.3), "segnali: il buco nella pista della farfalla")


func _ohm() -> void:
	var c := Circuito.new()
	verifica(absf(c.ohm("j1", "j2", Segnali.dati().ohm_veri) - 3.6) < 0.1, "ohm: quattro iniettori in parallelo")
	verifica(c.ohm("30", "30P") < 0.01 and Circuito.new("fusibile_pompa").ohm("87", "p1") > 100.0, "ohm: fusibile buono e bruciato")
	verifica(is_inf(Circuito.new("fusibile_pompa").ohm("p1", "87")) or Circuito.new("fusibile_pompa").ohm("p1", "87") > 1000.0, "ohm: interrotto")
	var volt := c.volt.duplicate()
	c.ohm("30", "31")
	verifica(volt == c.volt, "ohm: misurare non cambia il circuito")


func _multimetro() -> void:
	_d.scegli_guasto("fusibile_pompa")
	_d.mostra_pagina(5)
	var m := _d.multimetro
	var prima := _d.minuti
	verifica(m.modo == "OFF" and is_nan(m.valore), "multimetro: si apre spento e non costa")
	m.mostra_tavola(1)
	m.gira("V")
	m.foglio.tocca("87")
	verifica(m.valore > 12.0 and _d.minuti == prima + 1, "multimetro: prima di F22 ci sono %s" % m.scritto())
	m.foglio.tocca("p1")
	verifica(absf(m.valore) < 0.1, "multimetro: dopo F22 %s" % m.scritto())
	m.foglio.tocca("87")
	verifica(_d.minuti == prima + 2, "multimetro: la stessa misura si paga una volta")
	m.segna()
	verifica(_d.appunti.size() == 1, "multimetro: segnato sul quaderno")
	m.gira("ohm")
	verifica(is_nan(m.valore) and "tensione" in m.avviso, "multimetro: niente ohm con la tensione")
	m.batteria = false
	m.foglio.tocca("p1", true)
	m.leggi()
	verifica(m.valore > 1000.0, "multimetro: F22 aperto, %s" % m.scritto())
	m.batteria = true
	m.gira("A")
	m.foglio.scelto = "A20m"
	m.circuito.comanda({"chiave": 2})
	m.leggi()
	verifica(m.bruciato and "PAF" in m.avviso, "multimetro: il motorino di avviamento gli brucia il fusibile")
	m.leggi()
	verifica(not m.bruciato, "multimetro: fusibile cambiato")
	m.mostra_tavola(Circuito.dati().tavole.find_custom(func(t: Dictionary) -> bool: return t.id == "airbag"))
	m.batteria = false
	m.gira("ohm")
	m.foglio.tocca("ag1")
	verifica(is_nan(m.valore) and "FERMO" in m.avviso, "multimetro: mai gli ohm sull'airbag")
	m.scegli_sensore("iniettore2")
	verifica(absf(m.valore - 14.5) < 0.01, "multimetro: ohm dell'iniettore")
	m.scegli_sensore("abs_ad")
	verifica("elettronica" in m.avviso, "multimetro: il sensore attivo non si misura in ohm")
	verifica(Multimetro.cifre(12.534) == ["12.53", ""] and Multimetro.cifre(1260.0) == ["1260", ""] and Multimetro.cifre(5975.0) == ["5.97", "k"] and Multimetro.cifre(INF)[0] == "OL" and Multimetro.cifre(-0.0001)[0] == "0.000", "multimetro: cifre come su un display vero")
	for p: String in m.apparecchio.d.giro:
		var a := deg_to_rad(m.apparecchio.d.giro[p])
		m.apparecchio.size = Vector2(260, 540)
		var dove := m.apparecchio.size / 2.0 + Vector2(m.apparecchio.d.manopola[0] + sin(a) * 34.0, -(m.apparecchio.d.manopola[1] + cos(a) * 34.0)) * m.apparecchio.scala
		verifica(m.apparecchio.posizione_a(dove) == p, "multimetro: toccando %s si gira li'" % p)


func _oscilloscopio() -> void:
	_d.scegli_guasto("candela_crepata")
	_d.mostra_pagina(6)
	var o := _d.oscilloscopio
	var prima := _d.minuti
	for p: Dictionary in Segnali.dati().punti:
		o.collega(0, p.id)
		o.accendi("avvio" if p.id == "avvio" else "minimo")
		o.tasto("auto")
		var x := Oscilloscopio._estremi(o.tracce[0])
		var dentro: bool = o._y(0, x[1], 800.0) > -2.5 and o._y(0, x[0], 800.0) < 802.5
		verifica(o.tracce[0].size() == Oscilloscopio.COLONNE and is_finite(x[0]) and (dentro or x[1] / Oscilloscopio.VOLT[-1] > 7.0) and o.letture[0] != "", "oscilloscopio: %s, %s" % [p.id, o.letture[0]])
	verifica(_d.minuti == prima + 27 * 4, "oscilloscopio: ogni sonda spostata costa, %d minuti" % (_d.minuti - prima))
	o.collega(0, "bobina14")
	o.collega(1, "bobina23")
	o.accendi("minimo")
	verifica(o._agganciato and Oscilloscopio._estremi(o.tracce[0])[1] < 200.0, "oscilloscopio: si vede il picco basso della coppia 1-4")
	o.tasto("buona")
	verifica(Oscilloscopio._estremi(o.confronto[0])[1] > 300.0, "oscilloscopio: l'auto sana in grigio")
	o.tasto("ferma")
	var era: PackedVector2Array = o.tracce[0].duplicate()
	o._process(1.0)
	verifica(o.tracce[0] == era, "oscilloscopio: fermo e' fermo")
	var v: float = o.vdiv[0]
	o.tasto("ch1")
	o.tasto("v_piu")
	o.tasto("t_piu")
	verifica(o.vdiv[0] > v and o.tdiv == 5.0, "oscilloscopio: volt e tempo")
	o.tasto("cursori")
	o.tasto("foto")
	verifica(_d.appunti.size() == 2, "oscilloscopio: foto sul quaderno")
	o.collega(0, "giri")
	o.accendi("minimo")
	var via := Time.get_ticks_usec()
	for i in 10:
		o.cattura()
	print("       una schermata: %.1f ms" % ((Time.get_ticks_usec() - via) / 10000.0))


func _scanner() -> void:
	_d.scegli_guasto("iniettore_interrotto")
	_d.mostra_pagina(1)
	var s := _d.scanner
	for p in ["casa", "scansione", "errori", "valori", "grafico", "comandi", "monitor", "scheda"]:
		s.vai(p)
		s._process(0.3)
		verifica(s._dentro.get_child_count() > 1, "scanner: pagina " + p)
	verifica(s.scansione()[0][1] == "2 errori" and s.scansione()[2][1] == "a posto", "scanner: scansione %s" % [s.scansione().map(func(x: Array) -> String: return x[1])])
	verifica("Nessun calo" in s.comanda("iniettore3") and "Cala" in s.comanda("iniettore1") and s.comanda("pompa") == "Ronza", "scanner: spegnendo un cilindro alla volta si trova quello morto")
	s.scelto = "P0203"
	s.vai("errore")
	verifica("giri" in s.momento() and _d.letti, "scanner: quadro del momento")
	_d.cancella_errori()
	verifica(s.scansione()[0][1] == "a posto", "scanner: errori cancellati")
	_d.giro_di_prova()
	verifica(s.scansione()[0][1] == "2 errori", "scanner: dopo il giro tornano")
	_d.scegli_guasto("fusibile_presa")
	_d.mostra_pagina(1)
	verifica(s._dentro.get_child_count() == 2 and "Schermo nero" in s._dentro.get_child(0).text, "scanner: senza F39 resta spento")
	_d.scegli_guasto("centralina_muta")
	_d.mostra_pagina(1)
	verifica(s.scansione()[0][1] == "non risponde" and s.comanda("pompa") == "La centralina non risponde", "scanner: centralina muta")


## Con qualunque guasto i segnali restano numeri veri, e gli strumenti si aprono.
func _ogni_guasto() -> void:
	var guai := []
	for g: Dictionary in Paziente.dati().guasti:
		var paz := Paziente.new(g.id)
		for stato: String in ["mar", "avvio", "minimo"]:
			var s := Segnali.new().prepara(paz, stato)
			for p: Dictionary in Segnali.dati().punti:
				for t: float in [0.0, 13.7, 421.3]:
					if not is_finite(s.valore(p.id, t, 0.1)):
						guai.append("%s %s %s" % [g.id, stato, p.id])
		if paz.stato != "fermo" or paz.circuito.comandi.chiave != 0:
			guai.append(g.id + " lasciato acceso")
	verifica(guai.is_empty(), "strumenti: %d guasti, tutti i segnali calcolabili %s" % [Paziente.dati().guasti.size(), guai.slice(0, 5)])
