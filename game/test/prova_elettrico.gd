extends RefCounted
## Prove di gioco dell'impianto elettrico e dello schema, chiamate da esegui_test.gd.

var _t: SceneTree


func esegui(t: SceneTree) -> void:
	_t = t
	_circuito()
	_impianto()
	_schema()


func _ok(v: bool, nome: String) -> void:
	_t.verifica(v, "elettrico: " + nome)


## Stessi numeri di tests/test_circuito.py: i due calcoli devono restare uguali.
func _circuito() -> void:
	var c := Circuito.new("fusibile_pompa").comanda({"chiave": 2})
	_ok(c.gira and c.ampere.A20m > 150.0 and c.ampere.A20m < 280.0, "avviamento, %.0f A al motorino e %.1f V in batteria" % [c.ampere.A20m, c.v("30", "31")])
	c = Circuito.new().comanda({"chiave": 1}).comanda({"chiave": 2})
	_ok(c.acceso and c.v("30", "31") > 13.7 and c.ampere.A1 < -5.0, "ricarica a %.1f V" % c.v("30", "31"))
	c.comanda({"luci": 3, "freno": 1, "retro": 1, "clacson": 1, "tergi": 2, "lava": 1, "lunotto": 1, "motore_caldo": 2, "sterzo": 1, "fendinebbia": 1, "retronebbia": 1, "vetro_guida": 1, "vetro_pass": 2, "serrature": 1, "frecce": 1, "emergenza": 1, "portellone": 1, "bagagliaio": 1, "tergilunotto": 1})
	_ok(c.bruciati.is_empty() and c.acceso, "tutto acceso, nessun fusibile bruciato")
	c = Circuito.new("massa_fanale").comanda({"chiave": 1, "freno": 1})
	_ok(c.v("rd", "31") > 5.0 and c.luce("SD") < 0.3 and c.luce("PD") > 0.1, "massa del fanale ossidata, si accendono le luci sbagliate")
	for g in Circuito.dati().guasti:
		c = Circuito.new(g.id).comanda({"chiave": 1}).comanda({"chiave": 2})
		_ok(c.acceso == not g.id in ["batteria_scarica", "morsetto_ossidato", "massa_motore", "fusibile_pompa", "inerziale", "rele_iniezione", "centralina_muta", "sensore_giri", "rete_can"], "guasto %s, motore %s" % [g.id, "acceso" if c.acceso else "fermo"])
	c = Circuito.new().comanda({"chiave": 1, "luci": 1, "fendinebbia": 1, "vetro_guida": 1, "serrature": 1})
	var su: float = c.ampere.N60
	_ok(c.luce("F15") > 0.8 and c.luce("F16d") > 0.8 and su > 5.0 and c.ampere.N56 > 2.0, "fendinebbia, vetro e serrature")
	c.comanda({"vetro_guida": 2, "serrature": 2, "luci": 0})
	_ok(absf(c.ampere.N60 + su) < 0.5 and c.ampere.N56 < -2.0 and c.luce("F15") < 0.01, "corrente invertita, e senza posizioni niente fendinebbia")
	c = Circuito.new("massa_plancia").comanda({"chiave": 1, "luci": 1, "fendinebbia": 1, "vetro_guida": 1, "serrature": 1})
	_ok(absf(c.ampere.N60) < 0.01 and absf(c.ampere.N50) < 0.01 and c.luce("F15") < 0.01, "massa C20 staccata, tre circuiti morti insieme")
	c = Circuito.new().comanda({"chiave": 1, "frecce": 2, "portellone": 1})
	_ok(c.luce("LDf") > 0.85 and c.luce("LPd") > 0.85 and c.luce("F21") > 0.85 and c.luce("LSf") < 0.01 and c.ampere.N57 > 2.0, "frecce destre e serratura del portellone")
	c.comanda({"chiave": 0, "frecce": 0, "emergenza": 1})
	_ok(c.luce("LDf") > 0.85 and c.luce("F20") > 0.85, "emergenza anche a chiave tolta")
	c.comanda({"chiave": 1, "emergenza": 0, "tergi": 1, "retro": 1})
	_ok(c.ampere.N16 > 2.0 and c.comanda({"retro": 0}).ampere.N16 < 0.01, "tergilunotto in retromarcia coi tergi accesi")
	c = Circuito.new().comanda({"chiave": 1, "luci": 2, "retronebbia": 1, "freno": 1})
	_ok(c.luce("LRN") > 0.85 and c.luce("S3") > 0.85 and c.luce("LTs") > 0.85 and c.comanda({"luci": 1}).luce("LRN") < 0.01, "retronebbia solo con gli anabbaglianti, terzo stop e targa")
	c = Circuito.new().comanda({"porta": 4})
	_ok(c.luce("LPI") > 0.85 and c.comanda({"porta": 0}).luce("LPI") < 0.01 and c.comanda({"plafoniera": 2}).luce("LPI") > 0.85 and c.comanda({"plafoniera": 1, "porta": 2}).luce("LPI") < 0.01, "plafoniera con una porta, a mano e spenta")
	c = Circuito.new().comanda({"chiave": 1, "luci": 1, "accendisigari": 1})
	_ok(c.ampere.ACC > 8.0 and c.luce("LP50") > 0.85 and absf(c.comanda({"chiave": 0}).v("pb", "31D")) < 0.01, "presa accendisigari solo in MAR, anello con le posizioni")
	c = Circuito.new("presa_in_corto").comanda({"chiave": 1, "ventola": 4})
	_ok(c.bruciati.has("F44") and c.ampere.N85 > 10.0, "moneta nella presa: salta F44, la ventola va")
	c = Circuito.new("corto_clacson").comanda({"clacson": 1})
	c.cambia_fusibili()
	_ok(c.bruciati.has("F10"), "col filo a massa anche il fusibile nuovo brucia")


func _impianto() -> void:
	for usato in [false, true]:
		var e := ImpiantoElettrico.new()
		_t.root.add_child(e)
		e.monta(usato)
		var prima := {}
		for v in e.voci:
			prima[v.nome] = v.nodo.transform
		_ok(e.voci.all(func(v: Dictionary) -> bool: return v.nodo.visible and v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5), "%d parti in sede" % e.voci.size())
		for k in range(1, Circuito.dati().tavole.size() + 1):
			e.circuito = k
			var accesi := e.voci.filter(func(v: Dictionary) -> bool: return v.nodo.material_overlay == e._acceso)
			var pezzi := e.voci.filter(func(v: Dictionary) -> bool: return v.nodo.material_overlay != null)
			_ok(accesi.size() > 2 and pezzi.size() > 3, "tavola %d, %d tratti di cavo e %d parti in evidenza" % [k, accesi.size(), pezzi.size()])
		e.circuito = 0.0
		_ok(e.voci.all(func(v: Dictionary) -> bool: return v.nodo.material_override == null and v.nodo.material_overlay == v.colore), "colori ripristinati")
		var fatti := []
		for p in ImpiantoElettrico.PASSI:
			if ImpiantoElettrico.MOSSE.has(p[1]):
				# Il negativo e' il primo a staccarsi e l'ultimo ad attaccarsi.
				if p[1] != "negativo_staccato":
					_ok(e.get("negativo_staccato") == 1.0, "%s a negativo staccato" % p[0])
				e.set(p[1], p[2])
				fatti.append(p[1])
				if p[1] == "negativo_staccato" and p[2] == 1.0:
					var cavo: Array = e.voci.filter(func(v: Dictionary) -> bool: return v.id == "cavo_massa" and v.nodo.mesh != e._pieghe[v.nodo].maglia)
					_ok(not cavo.is_empty(), "il cavo segue il morsetto")
				if p[1] == "sensori_staccati" and p[2] == 1.0:
					var restano: Array = e.voci.filter(func(v: Dictionary) -> bool: return v.nodo.visible and v.id in ["batteria", "sensore_giri", "sensore_temperatura", "sonda_lambda", "sonda_valle"])
					_ok(restano.is_empty() and e.voci.any(func(v: Dictionary) -> bool: return v.id == "cablaggio_motore" and v.nodo.visible), "smontato, restano i cavi")
		_ok(ImpiantoElettrico.MOSSE.keys().all(func(k: String) -> bool: return fatti.count(k) == 2), "ogni passo si smonta e si rimonta una volta")
		_ok(e.voci.all(func(v: Dictionary) -> bool: return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "rimontato, ogni pezzo e' in sede")
		e.free()


func _schema() -> void:
	var s := SchemaElettrico.new()
	_t.root.add_child(s)
	s.monta(false)
	for p in SchemaElettrico.PASSI:
		s.set(p[1], p[2])
		if p[1] == "luci" and p[2] == 2.0:
			_ok(s.circuito.luce("LDa") > 0.9 and s.circuito.luce("LSa") > 0.9, "schema, anabbaglianti accesi")
	_ok(s.circuito.comandi.chiave == 0 and not s.circuito.acceso and s.circuito.bruciati.is_empty(), "schema, alla fine tutto spento")
	s.foglio.size = Vector2(780, 540)
	for i in Circuito.dati().tavole.size():
		s.mostra_tavola(i)
		s._impagina()
		var dentro: bool = s._simboli.all(func(x: Array) -> bool: return Rect2(Vector2.ZERO, s.foglio.size).encloses(x[1]))
		var liberi := true
		for a in s._simboli.size():
			for b in a:
				liberi = liberi and not (s._simboli[a][1] as Rect2).intersects(s._simboli[b][1])
		_ok(dentro and liberi and s._simboli.size() > 5, "schema, tavola %d: %d simboli nel foglio e separati" % [i + 1, s._simboli.size()])
	s.free()
	for g in Circuito.dati().guasti:
		s = SchemaElettrico.new()
		_t.root.add_child(s)
		s.monta(true)
		s.scegli_guasto(g.id)
		var sbagliato: bool = s.accusa("E50")
		var trovato: bool = s.accusa(g.colpevole)
		_ok(not sbagliato and trovato and s.risolto and g.sintomo in s.passi[0][3], "schema, guasto %s trovato" % g.id)
		s.free()
