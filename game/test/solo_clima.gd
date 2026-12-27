extends "res://test/esegui_test.gd"
## Climatizzatore: fisica, vista, stazione di ricarica, diagnosi e carriera. godot --headless --path game -s res://test/solo_clima.gd


func _esegui() -> void:
	_gas()
	_stazione()
	_vista()
	_diagnosi_clima()
	await _cliente()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _x(cambia := {}) -> Dictionary:
	var x := ClimaGas.SANO.duplicate()
	x.merge(cambia, true)
	return x


## Gli stessi confronti di tests/test_clima_gas.py; i valori precisi li confronta attesi_diagnosi.json.
func _gas() -> void:
	verifica(absf(ClimaGas.p_sat(-26.0) - 1.017) < 0.02 and absf(ClimaGas.t_sat(ClimaGas.p_sat(47.0)) - 47.0) < 0.01, "gas: curva di saturazione")
	verifica(ClimaGas.fermo(_x({"gas": 250.0})) == ClimaGas.fermo(_x()) and ClimaGas.fermo(_x({"gas": 15.0})) < 1.0, "gas: a spento la pressione non dice quanto ce n'e'")
	var s := ClimaGas.regime(_x())
	verifica(s.bassa > 1.8 and s.bassa < 2.6 and s.alta > 11.0 and s.alta < 13.0 and s.bocchette < 8.0, "gas: valori sani")
	for c: Array in [[{"valvola": 0.12}, -1, -1], [{"spirali": 0.4}, 1, -1], [{"gas": 720.0}, 1, 1], [{"gas": 280.0}, -1, -1], [{"aria": 0.9}, 1, 1]]:
		var r := ClimaGas.regime(_x(c[0]))
		verifica(signf(r.bassa - s.bassa) == c[1] and signf(r.alta - s.alta) == c[2] and r.bocchette > s.bocchette + 3.0, "gas: %s, bassa %.1f alta %.1f" % [c[0], r.bassa, r.alta])


func _fatta_bene(r: RicaricaClima) -> void:
	r.attacca()
	if not r.vuota_di_gas():
		r.recupera()
	r.pompa()
	r.pompa()
	r.tenuta()
	r.metti_olio(roundf(r.da_mettere))
	r.metti_tracciante()
	r.carica(500.0)
	r.accendi()


func _stazione() -> void:
	var r := RicaricaClima.da_paziente(Paziente.new())
	_fatta_bene(r)
	verifica(r.finita and r.errori.is_empty() and absf(r.preso - 500.0) < 1.0, "stazione: auto sana, ricarica completa %s" % [r.errori])
	r = RicaricaClima.dopo_riparazione("condensatore_clima")
	verifica(absf(r.da_mettere - 55.0) < 0.01, "stazione: condensatore e filtro, 55 cm3 d'olio")
	_fatta_bene(r)
	verifica(r.finita and r.errori.is_empty(), "stazione: dopo una riparazione %s %s" % [r.detto, r.errori])
	# Gli sbagli: ognuno si vede nei manometri, non solo in una scritta.
	r = RicaricaClima.dopo_riparazione("condensatore_clima")
	r.attacca()
	r.carica(500.0)
	r.accendi()
	verifica(not r.finita and r.letture().alta > 13.5 and r.errori.size() >= 2, "stazione: senza vuoto l'alta sale")
	r = RicaricaClima.dopo_riparazione("condensatore_clima")
	r.x.acqua = 4.0
	r.attacca()
	r.pompa()
	r.tenuta()
	verifica(r.mbar > 20.0 and r.mbar <= 30.0, "stazione: vuoto corto, risale per l'acqua a %.0f mbar" % r.mbar)
	r.carica(500.0)
	r.accendi()
	verifica(not r.finita and "gelata" in r.detto, "stazione: vuoto corto, la valvola gela")
	r = RicaricaClima.da_paziente(Paziente.new())
	verifica("nell'aria" in r.pompa() or not r.attaccata, "stazione: prima si attacca")
	r.attacca()
	r.pompa()
	verifica(r.x.gas == 500.0 and "Prima recupera" in r.detto, "stazione: niente pompa col gas dentro")
	r.carica(100.0)
	verifica(r.x.gas == 500.0, "stazione: niente rabbocchi")
	r.accendi()
	r.recupera()
	verifica(r.x.gas == 500.0, "stazione: niente recupero a motore acceso")
	r.accendi()
	r.recupera()
	r.accendi()
	verifica(not r.acceso, "stazione: a circuito vuoto non si accende")
	r = RicaricaClima.da_paziente(Paziente.new("tubo_corroso"))
	_fatta_bene(r)
	verifica(not r.finita and "perde" in " ".join(r.errori) and ClimaGas.stato(r.x) == "va", "stazione: ricaricato senza riparare, oggi va ma non e' finita")
	r = RicaricaClima.da_paziente(Paziente.new("acqua_nel_gas"))
	_fatta_bene(r)
	verifica(not r.finita and "zuppo" in r.detto, "stazione: filtro zuppo da cambiare")


func _vista() -> void:
	var e := Clima.new()
	root.add_child(e)
	e.monta(false)
	verifica(not e.motore.pezzi.keys().any(func(n: String) -> bool: return Clima.AL_POSTO_DI.any(func(k: String) -> bool: return n.begins_with(k))), "clima: via i pezzi della versione senza clima")
	var prima := {}
	for v in e.voci.filter(func(x: Dictionary) -> bool: return not "lancetta" in x.nome):
		prima[v.nome] = v.nodo.transform
		verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5, "clima: %s in sede" % v.nome)
	e.spaccato = 1.0
	e.avanza(0.5)
	verifica(e.angolo_compressore == 0.0 and e.angolo > 0.0, "clima: spento, la puleggia gira e il compressore no")
	e.acceso = 1.0
	e.avanza(0.5)
	verifica(absf(e.angolo_compressore - Clima.GIRI * 0.5 * 1.5) < 0.01, "clima: acceso, gira a 1,5 volte l'albero motore")
	verifica(e.palline.all(func(b: Node3D) -> bool: return b.visible), "clima: il gas gira")
	var mobile: Node3D = e.pezzi["compressore_clima spirale_mobile"]
	verifica(mobile.transform.basis.is_equal_approx(Basis()) and mobile.position.length() < 0.0091, "clima: la spirale mobile orbita, non gira")
	var disco: Node3D = e.pezzi["piattello_clima disco"]
	var asse := Vector3(-e.moti.asse_compressore[0], 0, e.moti.asse_compressore[1]) / 1000.0
	verifica(absf((disco.transform * asse).y + e.moti.traferro / 1000.0) < 1e-6, "clima: il piattello si e' attaccato alla puleggia")
	for q in [1, 2, 3]:
		e.fili = float(q)
		var accesi := e.voci.filter(func(v: Dictionary) -> bool: return v.id == "cablaggio_clima" and v.nodo.material_override == e._tinta_filo(q))
		verifica(accesi.size() >= 3 and accesi.size() < 12, "clima: il giro %d accende %d tratti" % [q, accesi.size()])
	e.fili = 0.0
	verifica(e.voci.all(func(v: Dictionary) -> bool: return v.id != "cablaggio_clima" or v.nodo.material_override == null), "clima: fili di nuovo neri")
	verifica(e.pezzi.has("rele T05 base") and not e.pezzi.keys().any(func(n: String) -> bool: return n.begins_with("fusibile F12")), "clima: della scatola solo F19 e T05")
	e.collegata = 1.0
	verifica(e.quadro.visible and absf(e.quadro.valori.alta - 12.1) < 0.2, "clima: la stazione legge 12 bar")
	e.acceso = 0.0
	verifica(e.quadro.valori.alta == e.quadro.valori.bassa, "clima: spento, le due pressioni sono uguali")
	e.vuotato = 1.0
	verifica(e.quadro.valori.alta == 0.0, "clima: recuperato, lancette a zero")
	e.vuotato = 0.0
	e.collegata = 0.0
	e.spaccato = 0.0
	e.angolo = 0.0
	e.angolo_compressore = 0.0
	var fatti := []
	for p in Clima.PASSI:
		e.set(p[1], p[2])
		if Clima.MOSSE.has(p[1]):
			fatti.append(p[1])
			if p[2] == 1.0:
				var restano := e.voci.filter(func(v: Dictionary) -> bool: return v.mosse.any(func(m: Array) -> bool: return m[0] == p[1]) and v.nodo.visible)
				verifica(restano.is_empty(), "clima: %s, tutto tolto" % p[1])
	verifica(Clima.MOSSE.keys().all(func(k: String) -> bool: return fatti.count(k) == 2) and Clima.MOSSE.keys().all(func(k: String) -> bool: return Clima.SGUARDI.has(k)), "clima: ogni passo si smonta e si rimonta una volta, con la sua inquadratura")
	e.angolo = 0.0
	e.angolo_compressore = 0.0
	e._posa()
	verifica(e.voci.all(func(v: Dictionary) -> bool: return not prima.has(v.nome) or (v.nodo.visible or v.id == "stazione_clima") and v.nodo.transform.is_equal_approx(prima[v.nome])), "clima: rimontato, ogni pezzo e' in sede")
	e.free()


func _diagnosi_clima() -> void:
	var d := DiagnosiAuto.new()
	root.add_child(d)
	d.monta(true)
	d.scegli_guasto("gas_di_troppo")
	d.mostra_pagina(9)
	verifica(d.stazione.lavoro.x.gas == 720.0, "diagnosi: la stazione vede il gas di quest'auto")
	for c: Array in [["attacca", 0.0], ["recupera", 0.0], ["pompa", 0.0], ["pompa", 0.0], ["tenuta", 0.0], ["olio", 10.0], ["carica", 0.0], ["accendi", 0.0]]:
		d.stazione.fai(c[0], c[1])
	verifica(d.risolto and d.sbagliati.is_empty() and d.minuti > 60, "diagnosi: carica rifatta a peso, auto guarita in %d minuti" % d.minuti)
	d.scegli_guasto("condensatore_bucato")
	d.mostra_pagina(9)
	verifica(not d.stazione.lavoro.attaccata and d.stazione.lavoro.errori.is_empty(), "diagnosi: auto nuova, stazione azzerata")
	d.accusa("condensatore_clima")
	verifica(d.risolto and d._corpo.find_children("*", "Button", true, false).any(func(b: Button) -> bool: return "ricarica" in b.text), "diagnosi: cambiato il condensatore, c'e' da ricaricare")
	d.ricarica_dopo()
	verifica(int(d.pagina) == 9 and d.stazione.lavoro.vuota_di_gas() and d.stazione.lavoro.x.aria > 0.5, "diagnosi: circuito riaperto, pieno d'aria")
	d.free()


func _cliente() -> void:
	var v: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(v)
	await process_frame
	var g := Gioco.new()
	g.visore = v
	g.file = "user://prova_clima.json"
	root.add_child(g)
	g.nuova() if g.has_method("nuova") else g.apri_menu()
	verifica(Carriera.riparazione("condensatore_clima") >= Carriera.GAS + 12 and Carriera.gas("filtro_abitacolo") == 0, "carriera: chi apre il circuito paga anche la stazione")
	for s: String in Paziente.dati().sospetti:
		if Paziente.dati().sospetti[s].area == "Clima":
			var t := Carriera.strada(s)
			verifica(not t.is_empty() or s in ["carica_gas", "F19", "T05", "filo_clima"], "carriera: %s, %d minuti" % [s, Carriera.riparazione(s)])
			if s in RicaricaClima.APRONO:
				var p := Smontaggi._passi_di("clima", v)
				verifica("vuotato" in t.passi.map(func(i: int) -> String: return p[i][1]), "carriera: %s, prima si recupera il gas" % s)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://prova_clima.json"))
