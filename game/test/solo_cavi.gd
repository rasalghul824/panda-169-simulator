extends "res://test/esegui_test.gd"
## Cavi: caduta di tensione, taglio e giunta, ponte volante, carriera. godot --headless --path game -s res://test/solo_cavi.gd
var _d: DiagnosiAuto


func _esegui() -> void:
	_dati()
	_ogni_filo()
	_errori()
	_d = DiagnosiAuto.new()
	root.add_child(_d)
	_d.monta(true)
	await process_frame
	_banco()
	_ponte()
	_d.free()
	_carriera()
	_cassetta()
	print("prove %d errori %d" % [prove, errori])
	quit(1 if errori else 0)


func _dati() -> void:
	var d := RiparaFilo.dati()
	for c: Dictionary in d.cavi:
		var e: Dictionary = Circuito.dati().elementi.get(c.id, {})
		verifica(c.id == "A54" or e.tipo == "filo", "cavi: %s e' un filo dello schema" % c.id)
		if String(c.id).begins_with("W"):
			verifica(absf(e.r - c.lunghezza * RiparaFilo.mohm(c.sezione) / 1000.0) < 0.0002, "cavi: %s, %.4f ohm da lunghezza e sezione" % [c.id, e.r])
		verifica(c.sospetti.all(func(s: String) -> bool: return Paziente.dati().sospetti.has(s)) and c.dove.length() > 30, "cavi: %s spiegato" % c.id)


func _guasto_di(id: String) -> String:
	for g: Dictionary in Paziente.dati().guasti:
		if RiparaFilo.malato(id, Paziente.new(g.id)):
			return g.id
	return ""


func _fai(id: String, g: String) -> RiparaFilo:
	var r := RiparaFilo.new(id, Paziente.new(g))
	for f: String in RiparaFilo.FASI:
		r.fase = RiparaFilo.FASI.find(f)
		r.fai_bene(f)
	return r


## Sano perde poco, malato tanto (o niente passa), giuntato bene torna sotto il limite.
func _ogni_filo() -> void:
	for c: Dictionary in RiparaFilo.dati().cavi:
		var sano := RiparaFilo.new(c.id, Paziente.new()).caduta("", {})
		verifica(sano > 0.0 and sano <= 0.2, "cavi: %s sano, caduta %.3f" % [c.id, sano])
		var g := _guasto_di(c.id)
		if c.id == "W40":
			continue
		verifica(g != "", "cavi: %s ha un guasto suo (%s)" % [c.id, g])
		var paz := Paziente.new(g)
		var r := _fai(c.id, g)
		var dopo := r.caduta(paz.guasto.get("circuito", ""), {})
		verifica(r.difetti().is_empty() and dopo > 0.0 and dopo <= 0.2, "cavi: %s giuntato, caduta %.3f %s" % [c.id, dopo, r.difetti()])
		if c.nodi:
			var k := Circuito.new(paz.guasto.circuito)
			k.comanda(c.comandi)
			var prima := absf(k.v(c.nodi[0], c.nodi[1]))
			verifica(prima > 2.0 or not k.bruciati.is_empty(), "cavi: %s malato, %.2f volt, fusibili %s" % [c.id, prima, k.bruciati.keys()])


## Ogni scorciatoia si paga.
func _errori() -> void:
	var nuovo := func() -> RiparaFilo: return _fai("W22", "filo_pompa")
	var r: RiparaFilo = RiparaFilo.new("W22", Paziente.new("filo_pompa"))
	verifica("scintilla" in r.taglia(10.0) and not r.tagliato, "giunta: con la batteria attaccata non si taglia")
	r.batteria = false
	r.taglia(10.0)
	verifica(r.ohm() >= 1e9 and not r.rame_lucido(), "giunta: tagliato = aperto, e a 10 mm il rame e' verde")
	r.taglia(30.0)
	verifica(r.rame_lucido(), "giunta: a 30 mm e' lucido")
	r.scegli(4.0)
	verifica("Non entra" in r.unisci("blu", "blu") and r.giunto == "", "giunta: il 4 non entra nel blu")
	verifica("scivola" in r.spellato(8.0, 6.0) and r.spela == 0.0, "giunta: tacca larga, non spela")
	for x: Array in [["giunto", "attorcigliato", "attorcigliati"], ["sede", "gialla", "sfila"], ["tacca", 1.0, "Trefoli"], ["guaina", false, "scoperta"], ["scaldato", 3.0, "sigillata"], ["scaldato", 22.0, "bruciata"], ["fissato", "libero", "libero"], ["tolto", 12.0, "verde"], ["spela", 4.0, "sfila"], ["sezione", 1.0, "sottile"]]:
		r = nuovo.call()
		r.set(x[0], x[1])
		verifica(r.difetti().any(func(d: String) -> bool: return x[2] in d), "giunta: %s = %s si vede: %s" % [x[0], x[1], r.difetti()])
	r = nuovo.call()
	r.tolto = 12.0
	verifica(r.caduta("filo_pompa", {}) > 1.0, "giunta: sul rame verde la caduta resta")
	r = nuovo.call()
	r.intero = true
	verifica(r.difetti().is_empty() and r.minuti() > 60, "giunta: filo nuovo da capo a capo")
	r = _fai("D30", "filo_soffietto")
	r.giunto = "stagno"
	verifica(r.difetti().any(func(d: String) -> bool: return "soffietto" in d), "giunta: niente stagno nel soffietto")


func _banco() -> void:
	_d.scegli_guasto("filo_pompa")
	_d.mostra_pagina(7)
	var b := _d.banco
	b.scegli("W22")
	b.misura()
	var m := _d.multimetro
	verifica(int(_d.pagina) == 5 and m.foglio.mostra_dove == ["p1", "p3"], "banco: porta al circuito giusto")
	m.gira("V")
	m.foglio.tocca("p1")
	m.foglio.tocca("p3", true)
	verifica(m.valore > 3.5, "banco: prima %s" % m.scritto())
	_d.mostra_pagina(7)
	b.apri()
	b.fai_bene("taglio")
	m.leggi()
	verifica(_d.riparati.W22 >= 1e9 and m.valore > 12.0, "banco: col filo tagliato %s" % m.scritto())
	for f: String in RiparaFilo.FASI.slice(2):
		b.fai_bene(f)
		verifica(b.arrivato(f) and b.get_child_count() == 2, "banco: fase " + f)
	m.leggi()
	verifica(m.valore < 0.2 and b.buono(), "banco: dopo %s" % m.scritto())
	verifica(_d.paziente.p.pressione == Paziente.dati().sano.pressione, "banco: la pompa torna in pressione")
	b.finito()
	verifica(_d.risolto, "banco: guasto trovato e riparato")
	_d.scegli_guasto("filo_faro")
	verifica(_d.riparati.is_empty(), "banco: altra auto, fili interi")
	_d.mostra_pagina(7)
	b.scegli("W03")
	b.fai_bene("collauda")
	b.finito()
	verifica(not _d.risolto and _d.sbagliati == ["filo_clacson"], "banco: giuntare un filo sano non serve")
	b.scegli("W12")
	b.fai_bene("giunto")
	b.r.sede = "blu"
	b.avanti()
	b.r.tira()
	b._scrivi()
	b.rifai()
	verifica(b.fase() == "taglio" and b.r.giunto == "" and b.r.tagliato, "banco: giunta sfilata, si ricomincia")
	b.fai_bene("collauda")
	b.finito()
	verifica(_d.risolto, "banco: al secondo giro va")


func _ponte() -> void:
	_d.scegli_guasto("filo_faro")
	_d.mostra_pagina(5)
	var m := _d.multimetro
	m.mostra_tavola(2)
	m.circuito.comanda({"chiave": 1, "luci": 2})
	m.foglio.tocca("ld")
	m.foglio.tocca("lq", true)
	m.ponte()
	verifica(m.circuito.luce("LDa") > 0.8 and m.foglio.ponte == ["ld", "lq"], "ponte: scavalca il filo rotto e il faro si accende")
	m.ponte()
	verifica(m.circuito.luce("LDa") < 0.1 and m.foglio.ponte.is_empty(), "ponte: tolto")
	m.foglio.tocca("30")
	m.foglio.tocca("31", true)
	m.ponte()
	verifica("PAF" in m._messaggio.text and m.foglio.ponte.is_empty(), "ponte: tra positivo e massa salta il suo fusibile")


## Ogni attrezzo ha un posto, e nei cassetti ci sta.
func _cassetta() -> void:
	var c := Cassetta.new()
	root.add_child(c)
	c.monta(false)
	var fuori := []
	for k in c.cassetti:
		var vano: AABB = (k.get_child(0) as MeshInstance3D).mesh.get_aabb()
		for n: MeshInstance3D in k.get_children().slice(1):
			var b: AABB = n.transform * n.mesh.get_aabb()
			if b.position.z < vano.position.z or b.end.z > vano.end.z or b.position.x < vano.position.x or b.end.x > vano.end.x:
				fuori.append(n.get_meta("attrezzo"))
	verifica(fuori.is_empty(), "cassetta: niente esce dai cassetti %s" % [fuori])
	verifica(Serraggio.attrezzi().keys().all(func(a: String) -> bool: return a == "mani" or c.posti.has(a)), "cassetta: ogni attrezzo ha il suo posto")
	c.free()


func _carriera() -> void:
	var c := Carriera.nuova()
	var l := Carriera._bianco("filo_pompa")
	l.nome = "Prova"
	c.lavori.append(l)
	c.giunta(l, 4.0)
	verifica(c.collauda(l) == "sparito" and c.conto(l)[1][0].begins_with("Filo rifatto") and c.conto(l)[1][1] < 20.0, "carriera: filo rifatto, sul conto c'e' solo il materiale")
	verifica(Carriera._lavoro(JSON.parse_string(JSON.stringify(l))).giuntato == 4.0, "carriera: si salva")
