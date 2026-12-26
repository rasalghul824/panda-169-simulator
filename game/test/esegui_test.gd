extends SceneTree
## Test di gioco: godot --headless --path game -s res://test/esegui_test.gd

var errori := 0
var prove := 0
var _triangoli := {}  ## Mesh gia' convertite in mm.


func verifica(ok: bool, nome: String) -> void:
	prove += 1
	if not ok:
		errori += 1
	print("  ok   " if ok else "  ERRORE ", nome)


func _initialize() -> void:
	_esegui.call_deferred()


func _esegui() -> void:
	_prova_schede()
	_prova_banco()
	var disco := Parte.carica("disco_freno_ant")
	var past := Parte.carica("pastiglia_freno_ant")
	_prova_abitacolo()
	_prova_aria()
	_prova_plancia()
	_prova_carrozzeria()
	_prova_scocca()
	_prova_alimentazione()
	_prova_raffreddamento()
	_prova_comandi()
	load("res://test/prova_elettrico.gd").new().esegui(self)
	load("res://test/prova_diagnosi.gd").new().esegui(self)
	_prova_sterzo()
	_prova_impianto_freni()
	_prova_motore()
	_prova_scarico()
	_prova_cambio()
	_prova_posteriore()
	_prova_sospensione_posteriore()
	_prova_a_terra()
	_prova_lato_sinistro()

	var E := Diagnosi.Esito
	var d := func(mm): return Diagnosi.usura(mm, 11.0, 9.2)
	verifica(d.call(11.0) == E.OK and d.call(9.5) == E.ATTENZIONE, "disco: 11,0 utilizzabile, 9,5 vicino al limite")
	verifica(d.call(9.2) == E.ATTENZIONE and d.call(9.19) == E.SOSTITUIRE, "disco: 9,2 ancora ammesso, 9,19 da sostituire")
	var esiti: Array = past.dati.varianti.keys().map(func(v): return past.controlla(v).esito)
	verifica(esiti == [E.OK, E.ATTENZIONE, E.SOSTITUIRE], "pastiglia: un esito diverso per ogni stato")

	var tam := Parte.carica("tamburo_post")
	verifica(tam.controlla("nuovo").esito == E.OK and tam.controlla("usurato").esito == E.SOSTITUIRE, "tamburo: 180,0 utilizzabile, 181,5 oltre il massimo")
	verifica(Diagnosi.usura(-181.3, -180.0, -181.3) == E.ATTENZIONE and Diagnosi.usura(-181.31, -180.0, -181.3) == E.SOSTITUIRE, "tamburo: 181,3 ancora ammesso")

	for stato in [["nuovo", "nuova"], ["usurato", "usurata"], ["nuovo", "usurata"], ["usurato", "nuova"]]:
		var f := FrenoAnteriore.new()
		root.add_child(f)
		f.monta(stato[0], stato[1])
		var s: float = disco.dati.varianti[stato[0]].spessore / 1000.0
		var gola: float = _faccia(f.esterna, true) - _faccia(f.interna, false)
		verifica(absf(gola - s) < 0.00002, "disco %s, pastiglie %s: contatto senza gioco ne' compenetrazione" % stato)
		var pist: float = _faccia(f.cerniera.get_node("Pistoncino"), false)
		verifica(absf(pist - f.interna.global_position.y) < 0.00002, "  il pistoncino tocca la pastiglia interna")
		var dita: float = f.cerniera.get_node("Pinza").global_position.y + f.pinza.quota("apertura_gola") / 1000.0
		verifica(absf(dita - f.esterna.global_position.y) < 0.00002, "  le dita toccano la pastiglia esterna")
		var attesa: float = {"nuovonuova": 2.4, "usuratousurata": 24.4}.get(stato[0] + stato[1], f.sporgenza)
		verifica(absf(f.sporgenza - attesa) < 0.01, "  sporgenza del pistoncino %.1f mm" % f.sporgenza)
		f.scostamento = 0.5
		verifica(absf(f.esterna.position.y - f._esterna_sede.y - 0.05) < 0.00002 and is_equal_approx(f.esterna.position.z, f._esterna_sede.z), "  la pastiglia esterna esce dritta di 5 cm")
		var inf: Vector3 = f.spina.position * 1000.0
		verifica(inf.distance_to(Vector3(60.5, 26.9, -122)) < 0.01 and absf(f.molletta.position.y * 1000.0 - 25.3) < 0.01, "  perno inferiore e coppiglia in sede")
		var h: float = f.get_node("Mozzo").position.y
		verifica(absf(h - 0.033) < 0.00001 and absf(f.viti_disco[0].position.y - 0.04) < 0.00001, "  mozzo contro il disco, viti in sede")
		_prova_sospensione(f)
		f.viti_tolte = 1.0
		verifica(absf(f.viti[0].rotation.y + TAU * 9.2) < 0.01, "  la vite si svita in senso antiorario, 9,2 giri")
		f.queue_free()

	for stato in [["nuovo", "nuova", "nuova"], ["usurato", "usurata", "usata"]]:
		await _prova_tubo(stato)

	var visore: Node = load("res://scene/visore.tscn").instantiate()
	root.add_child(visore)
	await process_frame
	_prova_testi(visore)
	_prova_sul_banco(visore)
	await _prova_viste(visore)
	await _prova_materiali(visore)
	print("Godot: %d prove, %d errori" % [prove, errori])
	quit(1 if errori else 0)


## Materiali realistici: nomi giusti, geometria intatta, altri gruppi non toccati, due livelli di grafica.
func _prova_materiali(visore: Node) -> void:
	var mancano := []
	for id in LibreriaMateriali.PEZZI:
		var p := Parte.carica(id)
		for v in p.dati.varianti:
			var m := _mesh(p.modello(v))
			for i in m.mesh.get_surface_count():
				if LibreriaMateriali.ricetta(id, m.mesh.surface_get_material(i).resource_name).is_empty():
					mancano.append([id, v, m.mesh.surface_get_material(i).resource_name])
	verifica(mancano.is_empty(), "ogni materiale dei pezzi rifatti ha la sua ricetta %s" % [mancano])
	for leggera in [false, true]:
		visore.officina.leggera = leggera
		_premi_vista(visore, "montati")
		var f: FrenoAnteriore = visore.contenuto
		var disco := _mesh(f.corpo)
		var vestito := disco.get_surface_override_material(0) as ShaderMaterial
		verifica(vestito != null and vestito.shader.resource_path.contains("leggera") == leggera, "disco vestito, grafica leggera: %s" % leggera)
		verifica(disco.mesh.surface_get_material(0).resource_name == "ghisa_tornita", "il nome del materiale nel GLB resta quello")
		verifica(vestito.get_shader_parameter("ruggine") == null, "il disco nuovo non ha ruggine")
		for vista in LibreriaMateriali.VISTE:
			_premi_vista(visore, vista)
			for stato in ["nuovi", "usurati"]:
				visore.mostra(stato)
				verifica(_nudi(visore.contenuto).is_empty(), "vista %s, %s: tutto rifatto %s" % [vista, stato, _nudi(visore.contenuto)])
		_premi_vista(visore, "montati")
		f = visore.contenuto
		var tubo := f.flessibile.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
		verifica(tubo.mesh.has_meta("riposo") and (tubo.get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("riposo"), "sul tubo piegato la grana segue la gomma")
		disco = _mesh(f.corpo)
		verifica(visore.officina.visible and not visore.get_node("Luce").visible, "vista Davanti: luci dell'officina")
		var a_terra: float = visore.officina.pavimento.position.y
		f.a_terra = 0.0
		await process_frame
		await process_frame
		verifica(absf(a_terra - visore.officina.pavimento.position.y - 0.1) < 0.001, "alzando l'auto il pavimento scende di 10 cm")
		visore.mostra("usurati")
		vestito = _mesh(visore.contenuto.corpo).get_surface_override_material(0)
		verifica(vestito.get_shader_parameter("ruggine") > 0.5, "il disco usurato e' arrugginito")
		_prova_motore_realistico(visore)
		_prova_cambio_realistico(visore)
		_prova_acqua_e_aria_realistiche(visore)
		_prova_elettrico_realistico(visore)
		_prova_carrozzeria_realistica(visore)
		_prova_attrezzi_realistici(visore)
		_prova_benzina_realistica(visore)
		_premi_vista(visore, "schema_elettrico")
		verifica(not visore.officina.visible and visore.get_node("Luce").visible, "lo schema e' un foglio: tiene la luce di prima")
	visore.officina.leggera = false
	var alti := []
	for g in visore.GRUPPI:  # anche la scelta del pezzo deve stare nello schermo
		visore._apri_menu(true)
		visore._mostra_gruppo(g)
		await process_frame
		var p := visore.get_node("UI/Pannello") as Control
		if p.position.y + p.get_combined_minimum_size().y > 720.0 or p.get_combined_minimum_size().x > 420.0:
			alti.append([g, p.get_combined_minimum_size()])
	verifica(alti.is_empty(), "il menu dei pezzi sta nello schermo %s" % [alti])
	visore._apri_menu(false)


## Carrozzeria: vernice col trasparente, campo delle lamiere sottili, targa col suo disegno, vetri che si vedono attraverso.
func _prova_carrozzeria_realistica(visore: Node) -> void:
	_premi_vista(visore, "carrozzeria")
	visore.mostra("nuovi")
	var trovati := {}
	for v in visore.contenuto.voci:
		if v.id in ["cofano_ant", "targa_ant"]:
			trovati[v.id] = _mesh(v.nodo).get_surface_override_material(0)
	var cofano: ShaderMaterial = trovati.cofano_ant
	verifica(cofano.shader.resource_path.contains("carrozzeria") and cofano.get_shader_parameter("lacca") == 1.0 and cofano.get_shader_parameter("guscio"), "cofano: vernice metallizzata, trasparente e campo da lamiera sottile")
	verifica(trovati.targa_ant.get_shader_parameter("t_figura") is Texture2D, "la targa tiene il disegno del suo modello")
	verifica(not visore.officina.sonda.visible and visore.officina.luci[0].light_specular == 0.0, "sulla vernice si specchiano i neon, non le lampade")
	_premi_vista(visore, "parabrezza")
	verifica((_mesh(visore.contenuto).get_surface_override_material(0) as ShaderMaterial).shader.resource_path.contains("trasparente"), "il parabrezza e' di vetro")
	_premi_vista(visore, "motore")
	verifica(visore.officina.luci[0].light_specular == 0.5, "nelle altre viste le lampade si specchiano ancora")


## Attrezzi: uno shader per ogni superficie, la bussola da avvitatore resta nera, quella in mano e' vestita come nella cassetta.
func _prova_attrezzi_realistici(visore: Node) -> void:
	_premi_vista(visore, "cassetta")
	var c: Cassetta = visore.contenuto
	var cromata: ShaderMaterial = c.posti["bussola_12_17"].get_surface_override_material(0)
	var nera: ShaderMaterial = c.posti["impatto_12_17"].get_surface_override_material(0)
	verifica(cromata.get_shader_parameter("tinta").v > 0.8 and nera.get_shader_parameter("tinta").v < 0.4, "bussole cromate chiare, da avvitatore nere")
	verifica(cromata.get_shader_parameter("ha_campo"), "gli attrezzi hanno il loro campo: spigoli smussati")
	visore.mostra("usurati")
	verifica((visore.contenuto.posti["bussola_12_17"].get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("grasso") != null, "attrezzi usati: unti")


## Benzina: il livello si rifa' a ogni litro e tiene il materiale; in trasparenza niente materiali vecchi.
func _prova_benzina_realistica(visore: Node) -> void:
	_premi_vista(visore, "alimentazione")
	var a: Alimentazione = visore.contenuto
	a.litri = 12.0
	verifica(a._benzina.material_override is ShaderMaterial and a._benzina.mesh.surface_get_material(0).resource_name == "benzina", "la benzina resta vestita quando cambia il livello")
	a.spaccato = 1.0
	verifica(a.pezzi["serbatoio_benzina plastica"].material_override is ShaderMaterial and _nudi(a).is_empty(), "serbatoio di vetro in trasparenza %s" % [_nudi(a)])
	a.spaccato = 0.0
	verifica(a.pezzi["serbatoio_benzina plastica"].material_override == null, "serbatoio richiuso")


## Impianto elettrico: fasci neri col colore sommato, fusibili del colore dei loro ampere, cavo che si piega con la sua grana.
func _prova_elettrico_realistico(visore: Node) -> void:
	_premi_vista(visore, "impianto_elettrico")
	visore.mostra("nuovi")
	var e: ImpiantoElettrico = visore.contenuto
	var fascio: MeshInstance3D = e.pezzi["cablaggio_motore tratto_0"]
	verifica(fascio.get_surface_override_material(0) is ShaderMaterial and fascio.material_overlay != null, "il fascio e' di nastro nero, col suo colore sopra")
	var colori := {}
	for v in e.voci:
		if v.ampere:
			colori[float(v.ampere)] = (v.nodo.get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("tinta")
	verifica(colori.size() > 5 and colori.keys().all(func(a: float) -> bool: return colori[a] == ImpiantoElettrico.COLORI_FUSIBILI[a]), "fusibili: un colore per ogni taglia, %d taglie" % colori.size())
	e.circuito = 1.0
	verifica(fascio.material_overlay == null or fascio.material_overlay == e._acceso, "seguendo un circuito gli altri fasci restano neri")
	e.circuito = 0.0
	e.negativo_staccato = 1.0
	var cavo: MeshInstance3D = e.pezzi["cavo_massa tratto_0"]
	verifica(cavo.mesh.has_meta("riposo") and cavo.get_surface_override_material(0) is ShaderMaterial, "il cavo di massa si piega e resta vestito")
	verifica(LibreriaMateriali.ricetta("cablaggio_motore", "tratto_12") == LibreriaMateriali.NASTRO and LibreriaMateriali.ricetta("cablaggio_motore", "boh").is_empty(), "un nome solo vale per tutti i tratti")
	e.negativo_staccato = 0.0


## Raffreddamento e aria: alette dallo shader, manicotti che prendono il colore dell'acqua, sportelli neri segnati in ocra.
func _prova_acqua_e_aria_realistiche(visore: Node) -> void:
	_premi_vista(visore, "raffreddamento")
	visore.mostra("nuovi")
	var r: Raffreddamento = visore.contenuto
	var alette: MeshInstance3D = r.pezzi["radiatore alette"]
	verifica(is_equal_approx((alette.get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("lamelle_mm"), 1.25), "una lamella ogni 1,25 mm")
	verifica((r.pezzi["vaschetta_acqua plastica"] as MeshInstance3D).get_surface_override_material(0).shader.resource_path.contains("trasparente"), "vaschetta trasparente")
	var alto: MeshInstance3D = r.pezzi["manicotto_superiore gomma"]
	r.spaccato = 1.0
	r.temperatura = 60.0
	var fredda: Color = (alto.material_override as ShaderMaterial).get_shader_parameter("tinta")
	r.temperatura = 98.0
	var calda: Color = (alto.material_override as ShaderMaterial).get_shader_parameter("tinta")
	verifica(fredda.b > fredda.r and calda.r > calda.b, "il manicotto alto diventa rosso quando il termostato apre")
	verifica(_nudi(r).is_empty(), "raffreddamento in trasparenza: niente materiali vecchi %s" % [_nudi(r)])
	r.spaccato = 0.0
	verifica(alto.material_override == null and _mesh(r.motore.pezzi["blocco_motore"]).get_surface_override_material(0).shader.resource_path.contains("superficie"), "richiuso, tornano gomma e ghisa")
	_premi_vista(visore, "aria")
	var a: Aria = visore.contenuto
	var sportello: MeshInstance3D = a.pezzi["sportello_miscela plastica"]
	verifica(sportello.material_overlay == null, "sportelli neri da chiuso")
	a.spaccato = 1.0
	verifica(sportello.material_overlay != null and _nudi(a).is_empty(), "in trasparenza gli sportelli si vedono %s" % [_nudi(a)])
	a.spaccato = 0.0


## Il motore in trasparenza: i getti diventano vetro, poi riprendono i materiali di prima; la cinghia porta con se' la grana.
func _prova_motore_realistico(visore: Node) -> void:
	_premi_vista(visore, "motore")
	visore.mostra("usurati")
	var m: Motore = visore.contenuto
	var blocco := _mesh(m.pezzi["blocco_motore"])
	var prima := blocco.get_surface_override_material(0) as ShaderMaterial
	verifica(prima.get_shader_parameter("ruggine") > 0.3, "il basamento usurato e' arrugginito")
	verifica(_mesh(m.pezzi["blocco_motore"]).get_surface_override_material(0).shader.resource_path.contains("superficie"), "basamento vestito")
	verifica(is_equal_approx(visore._suolo(), -0.559), "le gomme toccano terra")
	m.spaccato = 1.0
	verifica((blocco.get_surface_override_material(0) as ShaderMaterial).shader.resource_path.ends_with("velo.gdshader"), "in trasparenza il basamento e' vetro")
	visore._ambienta()  # cambiare grafica durante la trasparenza non deve richiudere il motore
	verifica((blocco.get_surface_override_material(0) as ShaderMaterial).shader.resource_path.ends_with("velo.gdshader"), "resta vetro cambiando grafica")
	verifica(_nudi(m).is_empty(), "in trasparenza niente materiali vecchi %s" % [_nudi(m)])
	m.spaccato = 0.0
	verifica(blocco.get_surface_override_material(0) == prima, "richiuso, il basamento riprende il suo materiale")
	m.giri = 0.7
	var cinghia := _mesh(m.pezzi["cinghia_distribuzione"])
	var a := cinghia.mesh.surface_get_arrays(0)
	verifica(cinghia.mesh.has_meta("riposo") and a[Mesh.ARRAY_CUSTOM0].size() == a[Mesh.ARRAY_VERTEX].size() * 3, "la cinghia che corre porta con se' la grana")
	verifica((cinghia.get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("riposo"), "cinghia vestita anche mentre gira")
	m.estratto = 1.0
	verifica(visore._suolo() < -1.1, "motore fuori: il pavimento e' piu' in basso")


## Cambio e comandi: scatola di vetro e ritorno, diaframma che si piega con la sua grana, guaine colorate, ponte che si alza.
func _prova_cambio_realistico(visore: Node) -> void:
	_premi_vista(visore, "cambio")
	visore.mostra("usurati")
	var c: Cambio = visore.contenuto
	var scatola := _mesh(c.pezzi["scatola_cambio"])
	var prima := scatola.get_surface_override_material(0)
	c.spaccato = 1.0
	verifica((scatola.get_surface_override_material(0) as ShaderMaterial).shader.resource_path.ends_with("velo.gdshader"), "in trasparenza la scatola del cambio e' vetro")
	verifica(_nudi(c).is_empty(), "cambio in trasparenza: niente materiali vecchi %s" % [_nudi(c)])
	c.pedale = 1.0
	var d: MeshInstance3D = c.pezzi["spingidisco diaframma"]
	verifica(d.mesh.has_meta("riposo") and (d.get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("riposo"), "il diaframma si piega con la sua grana")
	c.pedale = 0.0
	c.spaccato = 0.0
	verifica(scatola.get_surface_override_material(0) == prima, "richiusa, la scatola riprende il suo materiale")
	var basso: float = visore._suolo()
	c.set("semiassi_tolte", 1.0)
	verifica(visore._suolo() < basso - 0.5, "il ponte si alza prima di calare il cambio")
	_premi_vista(visore, "comandi")
	for id in Comandi.TINTE:
		var g: MeshInstance3D = visore.contenuto.pezzi[id + " guaina"]
		verifica(g.material_override == null and (g.get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("tinta") == Comandi.TINTE[id], "guaina colorata, plastica vera: %s" % id)
	verifica(visore.contenuto.cambio.pezzi.has("scatola_cambio"), "nei comandi c'e' il cambio")


## Pezzi rimasti coi materiali vecchi in una vista rifatta.
func _nudi(radice: Node) -> Array:
	var out := []
	for m: MeshInstance3D in radice.find_children("*", "MeshInstance3D", true, false):
		if m.layers == 0 or m.mesh == null or m.material_override != null:  # veli e tubetti di spiegazione
			continue
		for i in m.mesh.get_surface_count():
			if not m.get_surface_override_material(i) is ShaderMaterial:
				out.append("%s %d" % [radice.get_path_to(m), i])
	return out


## Tutto il testo deve stare nello schermo, in ogni vista, stato e passo.
func _prova_pannello(visore: Node) -> void:
	var fuori := []
	var pannello := visore.get_node("UI/Pannello") as Control
	for id in visore.PEZZI:
		_premi_vista(visore, id)
		if visore._passi():
			for i in visore._passi().size():
				visore.passo = i
				visore._mostra_passo()
				pannello.reset_size()
				await process_frame
				if pannello.position.y + pannello.get_combined_minimum_size().y > 720.0:
					fuori.append([id, i])
			continue
		for b in visore.get_node("%Varianti").get_children():
			b.pressed.emit()
			visore.get_node("%Azione").pressed.emit()
			await process_frame
			await process_frame
			if pannello.position.y + pannello.get_combined_minimum_size().y > 720.0:
				fuori.append([id, b.text, pannello.get_combined_minimum_size().y])
	verifica(fuori.is_empty(), "il testo del pannello sta sempre nello schermo %s" % [fuori])


## Auto a terra: la scocca scende, le lunghezze restano vere, tubo e cavo non tirano e non toccano.
func _prova_a_terra() -> void:
	for usato in [false, true]:
		var f := FrenoAnteriore.new()
		root.add_child(f)
		f.monta("usurato" if usato else "nuovo", "usurata" if usato else "nuova", "usata" if usato else "nuova")
		var a := f.avantreno
		var chi := "a terra, %s: " % ("usurati" if usato else "nuovi")
		var peggio := {"bielletta": 0.0, "plunge": 0.0, "tubo": 0.0, "cavo": 0.0, "raggio": INF, "raggio_tubo": INF}
		var urti := {}
		for i in 9:
			f.a_terra = i / 8.0
			peggio.bielletta = maxf(peggio.bielletta, absf(a.bielletta_reale - 313.0))
			peggio.plunge = maxf(peggio.plunge, a.plunge)
			peggio.tubo = maxf(peggio.tubo, f.flessibile.tensione)
			peggio.cavo = maxf(peggio.cavo, a.cavo.tensione)
			peggio.raggio = minf(peggio.raggio, a.cavo.raggio_minimo())
			peggio.raggio_tubo = minf(peggio.raggio_tubo, f.flessibile.raggio_minimo())
			for n: Node3D in [f.get_node("Montante"), f.gamba, f.attacco, f.ruota.get_node("Cerchio"), f.ruota.get_node("Pneumatico")]:
				if _tocca(f.flessibile, n):
					urti["tubo " + n.name] = i
				if _cavo_tocca(a.cavo, n):
					urti["cavo " + n.name] = i
			for n in a.nodi:
				if n.begins_with("semiasse gomma"):
					continue
				if _tocca(f.flessibile, a.nodi[n]):
					urti["tubo " + n] = i
				if n != "vite sensore" and _cavo_tocca(a.cavo, a.nodi[n]):
					urti["cavo " + n] = i
		verifica(peggio.bielletta < 0.05, chi + "la bielletta resta lunga 313 mm")
		verifica(peggio.plunge < 12.0, chi + "il giunto lato cambio scorre di %.1f mm" % peggio.plunge)
		verifica(absf(a.inclinazione + 0.80) < 0.03, chi + "la scocca si inclina di %.2f gradi, come in tests/avantreno.py" % a.inclinazione)
		verifica(peggio.tubo < 0.95 and peggio.raggio_tubo >= f.tubo.quota("raggio_minimo_curva"), chi + "tubo freno mai teso (%.2f), curva %.0f mm" % [peggio.tubo, peggio.raggio_tubo])
		verifica(peggio.cavo < 0.95 and peggio.raggio >= 20.0, chi + "cavo ABS mai teso (%.2f), curva %.0f mm" % [peggio.cavo, peggio.raggio])
		verifica(urti.is_empty(), chi + "tubo e cavo non toccano nulla %s" % urti)
		var m := f.gamba
		verifica(absf(m.lunghezza_molla() - 225.5) < 0.1 and (usato or absf(_alta(m) - 225.5) < 0.4), chi + "molla compressa a %.1f mm" % _alta(m))
		verifica(m.spinta() > 2000 and m.spinta() < 2300, chi + "la molla spinge %.0f N" % m.spinta())
		verifica(absf(m.stelo.position.y + 0.039) < 0.00001 and m.pezzi.Cuffia.scale.y < 0.95, chi + "stelo rientrato, cuffia chiusa")
		var fondo: float = (m.pezzi.Cuffia.transform * _mesh(m.pezzi.Cuffia).get_aabb()).position.y
		verifica(fondo > m.appoggio + 0.007, chi + "la cuffia non attraversa il piattello")
		f.a_terra = 0.0
		verifica(a.scocca.is_equal_approx(Transform3D()) and m.pezzi.Cuffia.scale.y == 1.0, chi + "rialzata, tutto torna in sede")
		# Smontaggio: il cavo non deve impigliarsi.
		urti.clear()
		f.ruota_tolta = 1.0
		for i in 41:
			var t := i / 10.0
			f.sensore_tolto = clampf(t, 0, 1)
			f.bielletta_tolta = clampf(t - 1, 0, 1)
			f.ammortizzatore_tolto = clampf(t - 2, 0, 1)
			f.montante_tolto = clampf(t - 3, 0, 1)
			f.testina_tolta = 1.0 if t > 3 else 0.0
			for n: Node3D in [f.get_node("Montante"), f.get_node("Mozzo"), a.nodi["bielletta vernice"], a.nodi["testina fusione"], a.nodi["semiasse giunto"]] + ([f.gamba] if f.gamba.visible else []):
				if _cavo_tocca(a.cavo, n):
					urti[n.name] = urti.get(n.name, []) + [i]
			peggio.bielletta = maxf(peggio.bielletta, absf(a.bielletta_reale - 313.0))
			peggio.cavo = maxf(peggio.cavo, a.cavo.tensione)
		verifica(urti.is_empty() and peggio.cavo < 0.97, chi + "il cavo segue lo smontaggio senza toccare %s, tensione %.2f" % [urti, peggio.cavo])
		verifica(peggio.bielletta < 0.05, chi + "la bielletta staccata non si allunga")
		verifica(f.get_node("Mozzo").position.y > 0.25 and not f.corpo.visible, chi + "montante fuori dalla semiasse, disco sul banco")
		f.free()


## Il gruppo sinistro e' specchiato, ma viti e molla no: svitare resta antiorario e le spire girano dallo stesso verso.
func _prova_lato_sinistro() -> void:
	var segni := []
	var lunghezze := []
	for sinistra in [false, true]:
		var f := FrenoAnteriore.new()
		f.monta("nuovo", "nuova", "nuova", sinistra)
		f.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.RIGHT if sinistra else Vector3.LEFT)
		root.add_child(f)
		var verso := []
		for p in [["viti_tolte", f.viti[0]], ["bulloni_tolti", f.bulloni[0]], ["viti_disco_tolte", f.viti_disco[0]], ["bulloni_montante_tolti", f.dadi_montante[0]], ["dado_duomo_tolto", f.attacco.get_node("Dado")],
				["dado_semiasse_allentato", f.avantreno.nodi["dado semiasse"]], ["sensore_tolto", f.avantreno.nodi["vite sensore"]], ["bielletta_tolta", f.avantreno.nodi["dado bielletta alto"]],
				["testina_tolta", f.avantreno.nodi["dado testina"]], ["bullone_sfera_tolto", f.avantreno.nodi["dado sfera"]]]:
			var n: Node3D = p[1]
			var prima := n.global_basis.orthonormalized()
			f.set(p[0], 0.004)
			var giro := (n.global_basis.orthonormalized() * prima.inverse()).get_rotation_quaternion()
			f.set(p[0], 0.0)
			verso.append(signf(Vector3(giro.x, giro.y, giro.z).dot(n.global_basis.y)))
		segni.append(verso)
		verifica((f.ruota.get_node("Pneumatico") as Node3D).global_basis.determinant() > 0, "gomma %s: non specchiata, le scritte si leggono" % ("sinistra" if sinistra else "destra"))
		verifica(f.gamba.pezzi.Molla.global_basis.determinant() > 0, "molla %s: non specchiata, e' lo stesso ricambio" % ("sinistra" if sinistra else "destra"))
		var s: Array = f.avantreno.nodi.keys().filter(func(k): return k in ["semiasse giunto", "semiasse interno"]).map(func(k): return f.avantreno.nodi[k].transform * _mesh(f.avantreno.nodi[k]).get_aabb())
		lunghezze.append((s[0].merge(s[1]) as AABB).size.y * 1000.0)
		f.free()
	verifica(not 0.0 in segni[0] and segni[0] == segni[1], "sinistra: ogni vite si svita nello stesso verso della destra %s %s" % segni)
	verifica(lunghezze[0] > 820 and lunghezze[0] < 830 and lunghezze[1] > 588 and lunghezze[1] < 600, "semiassi montate: destra %.0f mm, sinistra %.0f mm" % lunghezze)


## Cavo ABS contro una mesh, dall'uscita del sensore al passacavo. Il fermaglio si salta: tocca la linguetta di proposito.
func _cavo_tocca(t: TuboFlessibile, n: Node3D) -> bool:
	for m: MeshInstance3D in _tutte(n):
		var inv := m.global_transform.affine_inverse()
		inv.origin *= 1000.0
		for i in range(4, 82):
			if absf((i + 0.5) * TuboFlessibile.PASSO - t._g) < 11.0:
				continue
			if _cilindro_tocca(_in_mm(m), inv, t.punti[i], t.punti[i + 1], 3.0):
				return true
	return false


## Il tubo segue la pinza in tutta la sequenza: lunghezza costante, mai teso, mai troppo piegato, senza toccare nulla.
func _prova_tubo(stato: Array) -> void:
	var f := FrenoAnteriore.new()
	root.add_child(f)
	f.monta(stato[0], stato[1], stato[2])
	var t := f.flessibile
	var pinza := f.cerniera.get_node("Pinza") as Node3D
	var peggio := {"lunghezza": 0.0, "tensione": 0.0, "raggio": INF, "attacco": 0.0}
	var urti := {}
	for i in 81:  # stesso ordine del gioco: apri la pinza, sgancia il tubo, appendi la pinza, togli il supporto e l'ammortizzatore
		f.apertura = clampf(i / 20.0, 0.0, 1.0)
		f.tubo_sganciato = clampf(i / 20.0 - 1.0, 0.0, 1.0)
		f.guida_tolta = clampf(i / 10.0 - 4.0, 0.0, 1.0)
		f.pinza_tolta = clampf(i / 10.0 - 5.0, 0.0, 1.0)
		f.supporto_tolto = f.pinza_tolta if i > 60 else 0.0
		f.disco_tolto = 1.0 if i > 60 else 0.0
		f.bulloni_montante_tolti = f.disco_tolto
		f.dado_duomo_tolto = f.disco_tolto
		f.ammortizzatore_tolto = clampf(i / 20.0 - 3.0, 0.0, 1.0)
		peggio.lunghezza = maxf(peggio.lunghezza, absf(t.lunghezza() - 465.0))
		peggio.tensione = maxf(peggio.tensione, t.tensione)
		peggio.raggio = minf(peggio.raggio, t.raggio_minimo())
		peggio.attacco = maxf(peggio.attacco, (pinza.global_transform * (FrenoAnteriore.ATTACCO / 1000.0)).distance_to(t.punti[0] / 1000.0) * 1000.0)
		for n: Node3D in [pinza, f.gruppo.get_node("Supporto"), f.gruppo.get_node("Perno"), f.corpo, f.get_node("Montante"), f.gamba, f.attacco]:
			if _tocca(t, n):
				urti[n.name] = urti.get(n.name, []) + [i]
	var chi := "tubo %s: " % stato[0]
	verifica(peggio.lunghezza < 1.0, chi + "lunghezza costante, scarto %.2f mm" % peggio.lunghezza)
	verifica(peggio.tensione < 0.95, chi + "mai teso, massimo %.2f" % peggio.tensione)
	verifica(peggio.raggio >= f.tubo.quota("raggio_minimo_curva"), chi + "curva piu' stretta %.0f mm" % peggio.raggio)
	verifica(peggio.attacco < 0.01, chi + "resta avvitato alla pinza")
	for p in ["apertura", "tubo_sganciato", "guida_tolta", "pinza_tolta", "supporto_tolto", "disco_tolto", "bulloni_montante_tolti", "dado_duomo_tolto", "ammortizzatore_tolto"]:
		f.set(p, 0.0)
	verifica(_tocca(t, f.gamba, 0.0, 2.5, true), chi + "la prova dei contatti funziona: il gommino sta davvero nella staffa")
	verifica(not _tocca(t, f.ruota.get_node("Cerchio")) and not _tocca(t, f.ruota.get_node("Pneumatico")), chi + "non tocca la ruota montata")
	verifica(not _raccordo_tocca(f), chi + "il tubo rigido verso la scocca non tocca molla e duomo")
	verifica(urti.is_empty(), chi + "non tocca pinza, supporto, perno, disco, montante e ammortizzatore %s" % urti)
	f.queue_free()
	await process_frame


## Vero se la superficie del tubo, dal raccordo in poi, attraversa la mesh. Tutto in mm: in metri i segmenti sono
## troppo corti e TriangleMesh non vede nessun contatto. Il gommino si salta, perche' tocca la staffa di proposito.
func _tocca(t: TuboFlessibile, n: Node3D, aria := 0.0, mezzo_gommino := 8.0, solo_gommino := false) -> bool:
	for m: MeshInstance3D in _tutte(n):
		var tri := _in_mm(m)
		var inv := m.global_transform.affine_inverse()
		inv.origin *= 1000.0
		for i in range(3, t.punti.size() - 1):
			var s := (i + 0.5) * TuboFlessibile.PASSO
			if (absf(s - t._g) < mezzo_gommino) != solo_gommino:
				continue
			var r := aria + (12.0 if solo_gommino else 9.0 if s < 40 or s > 336 else 6.0)
			if _cilindro_tocca(tri, inv, t.punti[i], t.punti[i + 1], r):
				return true
	return false


## Raccordo e tubo rigido dopo il flessibile: 60 mm nel verso della scocca.
func _raccordo_tocca(f: FrenoAnteriore) -> bool:
	var v := FrenoAnteriore.VERSO_SCOCCA.normalized()
	for m: MeshInstance3D in _tutte(f.gamba) + _tutte(f.attacco):
		var inv := m.global_transform.affine_inverse()
		inv.origin *= 1000.0
		for i in 12:
			if _cilindro_tocca(_in_mm(m), inv, FrenoAnteriore.SCOCCA + v * i * 5.0, FrenoAnteriore.SCOCCA + v * (i + 1) * 5.0, 8.0):
				return true
	return false


func _cilindro_tocca(tri: TriangleMesh, inv: Transform3D, a: Vector3, b: Vector3, r: float) -> bool:
	var y := (b - a).normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.9 else Vector3.RIGHT).normalized()
	for k in 12:
		var fuori := x.rotated(y, TAU * k / 12.0) * r
		if not tri.intersect_segment(inv * (a + fuori), inv * (b + fuori)).is_empty():
			return true
	return false


func _tutte(n: Node3D) -> Array:
	return n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else [])


## Triangoli in mm, con la forma chiave applicata (la molla nel file e' libera, sull'auto e' compressa).
func _in_mm(m: MeshInstance3D) -> TriangleMesh:
	var peso := m.get_blend_shape_value(0) if m.get_blend_shape_count() else 0.0
	var chiave := [m.mesh, peso]
	if not _triangoli.has(chiave):
		var facce := PackedVector3Array()
		for sup in m.mesh.get_surface_count():
			var dati: Array = m.mesh.surface_get_arrays(sup)
			var punti: PackedVector3Array = dati[Mesh.ARRAY_VERTEX]
			if peso:
				var forma: PackedVector3Array = m.mesh.surface_get_blend_shape_arrays(sup)[0][Mesh.ARRAY_VERTEX]
				var relativa: bool = m.mesh.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_RELATIVE
				for i in punti.size():
					punti[i] += (forma[i] if relativa else forma[i] - punti[i]) * peso
			for i in dati[Mesh.ARRAY_INDEX]:
				facce.append(punti[i] * 1000.0)
		_triangoli[chiave] = TriangleMesh.new()
		_triangoli[chiave].create_from_faces(facce)
	return _triangoli[chiave]


## L'assale gira sulle boccole: molla e ammortizzatore lo seguono con lunghezze vere, sui due lati.
func _prova_sospensione_posteriore() -> void:
	var segni := []
	var passi := ["bulloni_tolti", "ruota_tolta", "vite_alta_tolta", "bullone_basso_tolto", "ammortizzatore_tolto", "assale_abbassato", "molla_tolta", "tampone_tolto", "staffa_svitata", "assale_calato", "staffa_tolta"]
	for sinistra in [false, true]:
		for usato in [false, true]:
			var f := SospensionePosteriore.new()
			f.monta(usato, sinistra)
			f.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.RIGHT if sinistra else Vector3.LEFT)
			root.add_child(f)
			var chi := "assale %s, %s: " % ["sinistro" if sinistra else "destro", "usurato" if usato else "nuovo"]
			verifica(absf(f.lunghezza_molla() - 296.0) < 0.05 and absf(f.lunghezza_ammortizzatore() - 381.0) < 0.01, chi + "sollevato, molla 296 e ammortizzatore 381 mm")
			f.a_terra = 1.0
			verifica(absf(f.lunghezza_molla() - 267.0) < 0.05 and absf(f.lunghezza_ammortizzatore() - 351.6) < 0.1, chi + "a terra, molla 267 e ammortizzatore 352 mm, come in tests/sospensione_post.py")
			verifica(f.spinta() > 1200.0 and f.spinta() < 1400.0, chi + "la molla spinge %.0f N" % f.spinta())
			if not usato:
				verifica(absf(_alta_mesh(f._filo) - 267.0) < 0.4, chi + "anche il modello e' lungo %.1f mm" % _alta_mesh(f._filo))
			var g: Transform3D = f.global_transform.affine_inverse() * f.freno.pezzi.Pneumatico.global_transform
			var tocca: float = (g * Vector3(0, -0.028, 0)).x + 0.289
			verifica(absf(tocca - (f._terra.position.x - 0.01)) < 0.001, chi + "la gomma poggia a terra")
			verifica(f.pezzi.Molla.global_basis.determinant() > 0.0, chi + "molla non specchiata, e' lo stesso ricambio")
			f.a_terra = 0.0
			var prima := {}
			for n in f.pezzi:
				prima[n] = f.pezzi[n].transform
			var verso := []
			for p in [["vite_alta_tolta", "Vite alta"], ["bullone_basso_tolto", "Dado basso"], ["staffa_svitata", "Vite staffa 0"], ["staffa_tolta", "Dado boccola"]]:
				var n: Node3D = f.pezzi[p[1]]
				var inizio := n.global_basis.orthonormalized()
				f.set(p[0], 0.002)
				var giro := (n.global_basis.orthonormalized() * inizio.inverse()).get_rotation_quaternion()
				f.set(p[0], 0.0)
				verso.append(signf(Vector3(giro.x, giro.y, giro.z).dot(n.global_basis.y)) * (-1.0 if "Dado" in p[1] else 1.0))
			segni.append(verso)
			for p in passi:
				f.set(p, 1.0)
			var restano: Array = f.pezzi.keys().filter(func(n): return f.pezzi[n].is_visible_in_tree())
			restano.sort()
			verifica(restano == ["Boccola anello", "Boccola canotto", "Boccola gomma", "Scocca", "Staffa"], chi + "smontato, restano scocca, boccola e staffa %s" % [restano])
			for p in passi:
				f.set(p, 0.0)
			verifica(f.pezzi.keys().all(func(n): return f.pezzi[n].visible and f.pezzi[n].transform.is_equal_approx(prima[n])), chi + "rimontato, ogni pezzo e' in sede")
			f.free()
	verifica(segni.all(func(v): return v == [1.0, 1.0, 1.0, 1.0]), "assale: ogni vite e ogni dado si svita in senso antiorario %s" % [segni])


## Volante, pignone, cremagliera e ruote legati con le misure vere.
func _prova_sterzo() -> void:
	for usato in [false, true]:
		var s := Sterzo.new()
		root.add_child(s)
		s.monta(usato)
		var prima := {}
		for n in s.pezzi:
			prima[n] = s.pezzi[n].transform
		verifica(absf(s.gradi[0]) < 0.05 and absf(s.gradi[1]) < 0.05, "sterzo: volante dritto, ruote dritte")
		s.volante_giro = 1.0
		verifica(is_equal_approx(s.corsa, 76.0) and absf(s.angoli()[0]) / TAU > 1.49, "sterzo: un giro e mezzo di pignone, 76 mm")
		verifica(s.gradi[0] > 28 and s.gradi[1] > s.gradi[0], "sterzo: tutto a sinistra, interna %.1f gradi, esterna %.1f" % [s.gradi[1], s.gradi[0]])
		var davanti: Vector3 = s._ruotano[0].global_basis * Vector3(0, 0, -1)
		verifica(davanti.y < 0, "sterzo: la ruota destra punta a sinistra")
		verifica(absf(absf(s.angoli()[2]) - PI) < 0.05, "sterzo: a fondo corsa il volante e' capovolto, un giro e mezzo")
		verifica(s.cuffie[0].lunghezza > 260 and s.cuffie[1].lunghezza < 140, "sterzo: una cuffia si allunga (%.0f mm), l'altra si schiaccia (%.0f)" % [s.cuffie[0].lunghezza, s.cuffie[1].lunghezza])
		var snodo: Vector3 = s._nodi[0]["tirante snodo"].global_position * 1000.0 - Vector3(0, s._quota("tirante_sterzo_ant", "lunghezza"), 0)
		var sfera: Vector3 = s._nodi[0]["testina perno"].global_position * 1000.0
		verifica(absf(snodo.distance_to(sfera) - s._tirante) < 0.05 and sfera.distance_to(s._ruotano[0].global_transform * (s._testina / 1000.0) * 1000.0) < 0.05, "sterzo: tirante lungo uguale e testina nel suo foro anche a ruote girate")
		s.volante_giro = 0.0
		var passi := ["ruote_tolte", "testine_tolte", "bullone_snodo_tolto", "volante_tolto", "piantone_tolto", "viti_scatola_tolte", "scatola_tolta", "testine_svitate", "cuffie_tolte", "tiranti_tolti"]
		for p in passi:
			s.set(p, 1.0)
		var a: Vector3 = s.pezzi["scatola alluminio"].global_position - s._nodi[0].fuori.global_position
		var b: Vector3 = s.pezzi["scatola alluminio"].global_position - Montaggio.specchio(s._mezzeria).affine_inverse() * s._nodi[1].fuori.global_position
		verifica(a.length() < 0.0001 and b.length() < 0.0001, "sterzo: tolta la scatola, i due tiranti la seguono")
		passi.reverse()
		for p in passi:
			s.set(p, 0.0)
		verifica(s.pezzi.keys().all(func(n): return s.pezzi[n].visible and s.pezzi[n].transform.is_equal_approx(prima[n])), "sterzo: rimontato, ogni pezzo e' in sede")
		s.free()


## Pressione nei due circuiti, freno a mano che allarga davvero le ganasce, spurgo e smontaggio.
func _prova_impianto_freni() -> void:
	var f := ImpiantoFreni.new()
	root.add_child(f)
	f.monta(false)
	var prima := {}
	for n in f.pezzi:
		prima[n] = f.pezzi[n].transform
	f.pedale = 1.0
	verifica(is_equal_approx(f.corsa_pedale(), 48.0) and f.pressione.a == 1.0 and f.pressione.b == 1.0, "freni: pedale giu' di 48 mm, due circuiti in pressione")
	f.pedale = 0.0
	f.guasto = 1.0
	verifica(f.corsa_pedale() > 100.0 and f.pressione.a == 1.0 and f.pressione.b == 0.0, "freni: circuito rotto, pedale lungo %.0f mm ma l'altro frena" % f.corsa_pedale())
	f.guasto = 0.0
	verifica(f.dietro.all(func(d): return d.freno.freno_a_mano_rilasciato == 1.0), "freni: leva giu', ganasce libere")
	f.servo_aperto = 1.0
	f.pedale_da_vicino = 1.0
	var bordo := func(vicino: bool) -> float:   # quanto si e' mossa la membrana al centro o al bordo
		var su := 0.0
		var punti: PackedVector3Array = f._membrana.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var asse := Punti.punto("servofreno")
		for i in punti.size():
			var raggio := Vector2(punti[i].x * 1000.0 - asse.x, punti[i].y * 1000.0 - asse.y).length()
			if (raggio < 80.0) if vicino else (raggio > 113.0):
				su = maxf(su, (f._arrays[Mesh.ARRAY_VERTEX][i].z - punti[i].z) * 1000.0)
		return su
	verifica(absf(bordo.call(true) - 12.0) < 0.01 and bordo.call(false) < 0.01, "freni: membrana avanti di 12 mm al centro, ferma al bordo")
	verifica(absf(f.pezzi["servo piatto"].position.z + 0.012) < 1e-5 and f.pezzi["servo molla"].scale.z < 0.9 and f._aria.multimesh.visible_instance_count > 50, "freni: il piatto segue, la molla si accorcia, entra aria")
	f.pedale_da_vicino = 0.0
	f.servo_aperto = 0.0
	verifica(f._aria.multimesh.visible_instance_count == 0 and f.pezzi["servo guscio"].material_override == null, "freni: servofreno richiuso")
	f.leva_tirata = 1.0
	verifica(f.dietro.all(func(d): return absf(d.freno.angolo_leva()) > 0.05) and f.pezzi["leva bilanciere"].position.z < -0.01, "freni: leva su, il bilanciere tira e le ganasce si allargano")
	f.leva_tirata = 0.0
	for t in f.flessibili:
		verifica(t.tensione < 0.95 and absf(t.lunghezza() - 185.0) < 2.0 and t.raggio_minimo() > 20.0, "freni: flessibile posteriore lungo %.0f mm, non tira" % t.lunghezza())
	for i in [1, 2, 3, 4]:
		f.spurgo = float(i)
		var dove: Vector3 = f.bottiglia.position
		verifica(f.bottiglia.visible and (dove.y < -0.678) == (i in [2, 3]) and (dove.z > 1.0) == (i in [1, 3]), "freni: bottiglia alla ruota " + f.RUOTE[i - 1])
	f.spurgo = 5.0
	verifica(not f.bottiglia.visible and f.spurgo == 0.0 and f.pedale == 0.0, "freni: spurgo finito")
	var passi := ["serbatoio_svuotato", "tubi_pompa_staccati", "pompa_tolta", "pedale_sganciato", "tubo_staccato", "servofreno_tolto"]
	for p in passi:
		f.set(p, 1.0)
	verifica(not f.pezzi["pompa alluminio"].visible and not f.pezzi["servo guscio"].visible and f.pezzi["abs alluminio"].visible, "freni: pompa e servofreno tolti, l'ABS resta")
	f.abs_tolto = 1.0
	verifica(not f.pezzi["abs alluminio"].visible, "freni: gruppo ABS tolto")
	f.abs_tolto = 0.0
	passi.reverse()
	for p in passi:
		f.set(p, 0.0)
	verifica(f.pezzi.keys().all(func(n): return f.pezzi[n].visible and f.pezzi[n].transform.is_equal_approx(prima[n])), "freni: rimontato, ogni pezzo e' in sede")
	f.free()


## Motore: due giri fanno un ciclo, le valvole seguono le camme, la cinghia corre, ogni pezzo si smonta e torna in sede.
func _prova_motore() -> void:
	var f := FileAccess.get_file_as_string("res://dati/motore.json")
	for id in ["blocco_motore", "albero_motore", "pistone", "testata", "albero_camme", "cinghia_distribuzione", "collettore_scarico"]:
		var p := Parte.carica(id)
		verifica(p.dati.gruppo == "motore" and f.contains('"id": "%s"' % id), "motore: %s ha scheda e posizione" % id)
	for m in [["pistone", Vector3(48, 0, 0)], ["guarnizione_testata", Vector3(0.49, 335, 135)], ["cinghia_distribuzione", Vector3(0, 22, 0)], ["valvola_aspirazione", Vector3(98, 31.9, 31.9)]]:
		var a: AABB = _mesh(Parte.carica(m[0]).modello(Parte.carica(m[0]).dati.varianti.keys()[0])).get_aabb()
		verifica(range(3).all(func(i: int) -> bool: return m[1][i] == 0 or absf(a.size[i] * 1000.0 - m[1][i]) < 0.1), "motore: %s in scala reale" % m[0])
	var e := Motore.new()
	root.add_child(e)
	e.monta(false, false)
	verifica(e.voci.size() > 215, "motore: %d pezzi montati" % e.voci.size())
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
	verifica(e.voci.all(func(v): return v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 or alzate(e, v)), "motore: a 0 gradi tutto e' in sede")
	verifica(e.voci.all(func(v): return v.id == "blocco_motore" or v.id == "testata" or not v.mosse.is_empty()), "motore: ogni pezzo ha il suo passo di smontaggio")
	e.giri = 0.5
	var corsa: float = (e.pezzi["pistone 0"].position.x - prima["pistone 0"].origin.x) * 1000.0
	verifica(absf(corsa - 78.86) < 0.01, "motore: mezzo giro, il pistone 1 scende di %.2f mm" % corsa)
	verifica(e.fase(0) == 1 and e.fase(2) == 0, "motore: dopo mezzo giro scoppia il cilindro 3")
	var angolo: float = e.pezzi["albero_camme"].basis.get_rotation_quaternion().get_angle()
	verifica(absf(angolo - PI / 2.0) < 1e-4, "motore: le camme girano a meta' velocita'")
	# Spinotto e piede di biella restano insieme.
	for g in [0.1, 0.37, 0.8, 1.3]:
		e.giri = g
		var b: Node3D = e.pezzi["biella 1"]
		var piede: Vector3 = b.transform * Vector3(-0.129, 0, 0)
		verifica(piede.distance_to(e.pezzi["pistone 1"].position) < 1e-5, "motore: biella e spinotto uniti a %.0f gradi" % (g * 360.0))
	e.giri = e.moti.valvole.a0 / 360.0
	verifica(absf((e.pezzi["valvola a0"].position.x - prima["valvola a0"].origin.x) * 1000.0 - 7.8) < 0.01, "motore: aspirazione 1 aperta di 7,8 mm")
	# Un dente avanti la cinghia e' uguale a prima, mezzo dente no.
	var vertici := func() -> PackedVector3Array: return e._cinghia.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	e.giri = 0.0
	var v0: PackedVector3Array = vertici.call()
	e.giri = 7.5 / 360.0
	var strada := 0.0
	var v1: PackedVector3Array = vertici.call()
	for i in range(0, v0.size(), 97):
		strada += v0[i].distance_to(v1[i]) * 1000.0 / ceili(v0.size() / 97.0)
	verifica(absf(strada - 4.0) < 0.15, "motore: mezzo dente di giro, la cinghia corre in media di %.2f mm" % strada)
	e.giri = 6.0
	verifica(e.giri == 0.0 and e.voci.all(func(v): return v.nodo.transform.is_equal_approx(prima[v.nome])), "motore: dopo i giri a mano le tacche tornano")
	# Svitare e' antiorario visto da chi svita, per viti e dadi.
	for c in [["puleggia_tolta", "vite_puleggia 0", 1.0], ["scarico_tolto", "dado_collettore 0", -1.0]]:
		e.set(c[0], 0.21)
		var q: Quaternion = (e.pezzi[c[1]].basis * prima[c[1]].basis.inverse()).get_rotation_quaternion()
		var verso: Vector3 = prima[c[1]].basis.y * c[2]
		var esce: Vector3 = e.pezzi[c[1]].position - prima[c[1]].origin
		verifica(Vector3(q.x, q.y, q.z).dot(verso) * signf(q.w) > 0 and esce.dot(verso) > 0, "motore: %s si svita in senso antiorario ed esce" % c[1])
		e.set(c[0], 0.0)
	var fatti := []
	for p in Motore.PASSI:
		if Motore.MOSSE.has(p[1]):
			e.set(p[1], p[2])
			fatti.append(p[1])
			if p[1] == "albero_tolto" and p[2] == 1.0:
				var restano: Array = e.voci.filter(func(v): return v.nodo.visible).map(func(v): return v.nome)
				verifica(restano == ["blocco_motore"], "motore: smontato tutto, resta il basamento nudo %s" % [restano])
	verifica(Motore.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "motore: ogni passo si smonta e si rimonta una volta")
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "motore: rimontato, ogni pezzo e' in sede")
	e.olio = 0.5
	var gocce: int = e._gocce.multimesh.instance_count
	verifica(gocce > 200 and absi(e._gocce.multimesh.visible_instance_count * 2 - gocce) <= 1, "motore: a meta' l'olio ha fatto meta' strada")
	e.olio = 0.0
	verifica(e._gocce.multimesh.visible_instance_count == 0, "motore: spento, niente olio in pressione")
	e.spaccato = 1.0
	verifica(_mesh(e.pezzi["blocco_motore"]).get_surface_override_material(0) != null and _mesh(e.pezzi["albero_motore"]).get_surface_override_material(0) == null, "motore: in trasparenza il basamento, non l'albero")
	e.spaccato = 0.0
	verifica(_mesh(e.pezzi["blocco_motore"]).get_surface_override_material(0) == null, "motore: richiuso")
	e.free()


## Valvole gia' aperte al PMS del cilindro 1, con i pezzi che le seguono.
func alzate(e: Motore, v: Dictionary) -> bool:
	var n: String = v.nome.get_slice(" ", 1)
	return e.moti.valvole.has(n) and absf(v.nodo.transform.origin.x * 1000.0 - v.sede.origin.x - e.alzata(0.0, n)) < 0.01


## Frizione e cambio: il pedale stacca, ogni marcia ha il suo rapporto, il differenziale divide il moto, tutto si smonta e torna in sede.
func _prova_scatti() -> void:
	var c := Cambio.new()
	root.add_child(c)
	c.monta(false, false)
	var sfera: Node3D = c.pezzi["sfera_scatto 12"]
	var molla: Node3D = c.pezzi["molla_scatto 12"]
	var z := sfera.position.z
	c.set("marcia_1", 0.5)
	verifica(absf((sfera.position.z - z) * 1000.0 - c.moti.scatto.gola) < 0.01 and molla.scale.y < 0.97, "cambio: a meta' innesto la sfera e' salita e la molla e' piu' corta")
	verifica(is_equal_approx(c.pezzi["sfera_scatto 34"].position.z, z), "cambio: le altre sfere restano in folle")
	c.set("marcia_1", 1.0)
	verifica(absf(sfera.position.z - z) < 1e-5 and absf(molla.scale.y - 1.0) < 1e-4, "cambio: in marcia la sfera e' caduta nella gola accanto")
	c.set("marcia_1", 0.0)
	c.free()


func _prova_cambio() -> void:
	_prova_scatti()
	var e := Cambio.new()
	root.add_child(e)
	e.monta(false, false)
	verifica(e.voci.size() > 100, "cambio: %d pezzi montati" % e.voci.size())
	for v in e.voci:
		if not v.id in ["planetario", "satellite"] and not v.nodo.transform.origin.is_equal_approx(v.sede.origin / 1000.0):
			verifica(false, "cambio: %s non e' in sede" % v.nome)
	verifica(e.voci.all(func(v): return not v.mosse.is_empty() or v.id == "albero_secondario"), "cambio: ogni pezzo ha il suo passo di smontaggio")
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
	e.giri = 2.0
	verifica(absf(e.primario - 720.0) < 1e-3 and e.secondario == 0.0 and e.corona == 0.0, "cambio: in folle il primario gira e le ruote no")
	e.pedale = 1.0
	verifica(absf(e.corsa_frizione() - 8.1) < 0.1 and (e.pezzi["spingidisco piatto"].position.y) * 1000.0 < -1.4, "cambio: premendo, il piatto si stacca di %.2f mm" % absf(e.pezzi["spingidisco piatto"].position.y * 1000.0))
	var punte := _mesh(e.pezzi["spingidisco diaframma"]).mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] as PackedVector3Array
	var mosse := 0.0
	for i in punte.size():
		mosse = maxf(mosse, (punte[i].y - e._a_riposo[i].y) * 1000.0)
	verifica(mosse > 8.0 and mosse < 9.0, "cambio: le punte del diaframma vanno avanti di %.1f mm" % mosse)
	e.giri = 3.3
	verifica(absf(e.primario - 720.0) < 1e-3 and absf(e.volano - 1188.0) < 1e-3, "cambio: a pedale premuto il volano gira e il primario no")
	# Giri di motore per uno di ruota: la tabella Fiat della 1.2 8V.
	for c in [["1", 13.439], ["2", 7.419], ["3", 5.088], ["4", 3.854], ["5", 3.084], ["R", -13.126]]:
		e.pedale = 1.0
		var sec := e.secondario
		e.set("marcia_" + c[0], 0.2)
		e.set("marcia_" + c[0], 1.0)
		verifica(absf(e.secondario - sec) <= 6.001, "cambio: marcia %s, il sincronizzatore sposta il secondario di %.1f gradi" % [c[0], absf(e.secondario - sec)])
		var a: String = {"12": "forcella_12", "34": "forcella_34", "5r": "asta_5r"}[Cambio.ASTA[c[0]]]
		verifica(absf(absf(e.pezzi[a].position.y - prima[a].origin.y) * 1000.0 - 8.0) < 1e-3, "cambio: marcia %s, l'asta scorre di 8 mm" % c[0])
		e.pedale = 0.0
		var da := e.corona
		var ruota: float = e.ruote[0]
		e.giri += 5.0
		verifica(absf(1800.0 / (e.corona - da) - c[1]) < 0.005 and absf(e.ruote[0] - ruota - e.corona + da) < 1e-3, "cambio: marcia %s, %.3f giri di motore per uno di ruota" % [c[0], 1800.0 / (e.corona - da)])
		if c[0] == "1":
			e.ruota_ferma = 1.0
			var r := e.ruote.duplicate()
			da = e.corona
			e.giri += 5.0
			verifica(absf(e.ruote[1] - r[1]) < 1e-4 and absf((e.ruote[0] - r[0]) / (e.corona - da) - 2.0) < 1e-4, "cambio: una ruota ferma, l'altra va al doppio")
			e.ruota_ferma = 0.0
		if c[0] == "R":
			verifica(absf((e.pezzi["ingranaggio_retro"].position.y - prima["ingranaggio_retro"].origin.y) * 1000.0 - 21.0) < 0.01 and e.corsa_asta("5r") == -8.0, "cambio: la retro usa l'asta della quinta, dall'altra parte")
		e.pedale = 1.0
		e.set("marcia_" + c[0], 0.0)
		verifica(e.marcia == "", "cambio: di nuovo in folle")
		e.pedale = 0.0
	# Smontaggio e rimontaggio completi.
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
	var fatti := []
	for p in Cambio.PASSI:
		if Cambio.MOSSE.has(p[1]) or p[1] in ["cambio_tolto", "al_banco"]:
			e.set(p[1], p[2])
			fatti.append(p[1])
			if p[1] == "cambio_tolto" and p[2] == 1.0:
				verifica(not e.pezzi["scatola_cambio"].visible and e.pezzi["disco_frizione"].visible, "cambio: sceso il cambio, la frizione resta sul motore")
			if p[1] == "marce_tolte" and p[2] == 1.0:
				var restano: Array = e.voci.filter(func(v): return v.nodo.visible).map(func(v): return v.nome)
				verifica(restano == ["albero_secondario"], "cambio: smontato tutto, resta il secondario nudo %s" % [restano])
	verifica(Cambio.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "cambio: ogni passo si smonta e si rimonta una volta")
	verifica(e.voci.all(func(v): return (v.nodo.visible or v.id == "semiasse_ant") and v.nodo.transform.is_equal_approx(prima[v.nome])), "cambio: rimontato, ogni pezzo e' in sede")
	e.spaccato = 1.0
	verifica(_mesh(e.pezzi["scatola_cambio"]).get_surface_override_material(0) != null and _mesh(e.pezzi["albero_primario"]).get_surface_override_material(0) == null, "cambio: in trasparenza la scatola, non gli alberi")
	e.free()
	# Le semiassi arrivano ai planetari: la punta sta a pochi millimetri dal perno dei satelliti.
	var c := Cambio.new()
	root.add_child(c)
	c.monta(false)
	for s in ["semiasse destra", "semiasse sinistra"]:
		var vicina := INF
		for m: MeshInstance3D in c.pezzi[s].find_children("*", "MeshInstance3D", true, false):
			for p in m.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				vicina = minf(vicina, absf((c.gruppo.global_transform.affine_inverse() * m.global_transform * p).y * 1000.0 + c.moti.centro_differenziale))
		verifica(vicina > 9.0 and vicina < 15.0, "cambio: %s infilata nel planetario, a %.1f mm dal centro" % [s, vicina])
	verifica(c.motore.visible and c.motore.pezzi.has("volano"), "cambio: il motore e' al suo posto")
	c.free()


## Benzina: i litri muovono livello, galleggiante e spia; chiave, urto e scarico comandano la pompa; tutto si smonta e torna in sede.
func _prova_alimentazione() -> void:
	var e := Alimentazione.new()
	root.add_child(e)
	e.monta(false)
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
		verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and (not v.mosse.is_empty() or v.id == "interruttore_inerziale"), "benzina: %s in sede, col suo passo di smontaggio" % v.nome)
	var gall: MeshInstance3D = e.pezzi["pompa_benzina galleggiante"]
	var mezzo: Vector3 = gall.mesh.get_aabb().get_center()
	for l in [1.0, 5.0, 12.0, 20.0, 28.0, 35.0]:
		e.litri = l
		var misurati := _litri_mesh(e._benzina.mesh)
		# Disegnata 0,3 mm staccata dalle pareti: su tutta la superficie sono fino a 0,17 litri in meno.
		verifica(misurati < l + 0.02 and misurati > l - 0.2, "benzina: %.0f litri, la forma disegnata ne contiene %.2f" % [l, misurati])
		var su: float = -(gall.transform * mezzo).x * 1000.0
		verifica(absf(su - maxf(e.livello(l), 15.0)) < 0.6, "benzina: %.0f litri, galleggiante a pelo (%.0f mm)" % [l, su])
		verifica(absf(e.indicati(l) - l) < 0.05 or l < 4.0, "benzina: %.0f litri, lo strumento ne segna %.1f" % [l, e.indicati(l)])
		verifica(e.in_riserva() == (l <= 5.0), "benzina: %.0f litri, spia %s" % [l, "accesa" if l <= 5.0 else "spenta"])
	e.litri = 20.0
	e.spaccato = 1.0
	verifica(e.attivi().is_empty() and is_equal_approx(e.pressione(), 3.5), "benzina: a chiave tolta il tubo resta a 3,5 bar")
	e.quadro = 2.0
	e.lavaggio = 1.0
	verifica(e.attivi() == ["mandata", "lavaggio"], "benzina: motore caldo in moto, mandata e lavaggio del filtro")
	e._process(0.1)
	verifica(e.bolle.mandata.all(func(b): return b.visible) and e.bolle.vapori.all(func(b): return not b.visible), "benzina: si muovono solo i percorsi vivi")
	e.urto = 1.0
	verifica(e.attivi().is_empty() and e.pezzi["interruttore_inerziale pulsante"].position.x < -0.007, "benzina: un urto alza il pulsante e ferma la pompa")
	e.urto = 0.0
	e.vapori = 1.0
	verifica(e.attivi() == ["vapori"] and e.quadro == 0.0, "benzina: motore spento al sole, i vapori vanno al filtro")
	e.vapori = 0.0
	verifica(e.linee.mandata[0].distance_to(e.linee.mandata[-1]) > 1500.0 and e.linee.vapori[-1].distance_to(e.linee.lavaggio[1]) < 0.1, "benzina: la mandata va dal serbatoio agli iniettori, i vapori finiscono dove comincia il lavaggio")
	e.spaccato = 0.0
	var fatti := []
	for p in Alimentazione.PASSI:
		if p[1] == "mandata_staccata" and p[2] == 1.0:
			verifica(e.pressione() == 0.0 and e.litri <= 1.0, "benzina: prima di smontare, tubo scarico e serbatoio vuoto")
		e.set(p[1], p[2])
		if Alimentazione.MOSSE.has(p[1]):
			fatti.append(p[1])
		if p[1] == "serbatoio_calato" and p[2] == 1.0:
			verifica(e.pezzi["serbatoio_benzina plastica"].visible and absf(e.pezzi["serbatoio_benzina plastica"].position.x - 0.33) < 1e-4 and not e.pezzi["vite_serbatoio 0 zinco"].visible, "benzina: il serbatoio scende di 33 cm e resta in vista")
		if p[1] == "valvola_tolta" and p[2] == 1.0:
			var restano := e.voci.filter(func(v): return v.nodo.visible and v.id != "interruttore_inerziale").map(func(v): return v.id)
			verifica(restano.all(func(i): return i == "serbatoio_benzina"), "benzina: smontato tutto, a terra resta solo il serbatoio")
	verifica(Alimentazione.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "benzina: ogni passo si smonta e si rimonta una volta")
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "benzina: rimontato, ogni pezzo e' in sede")
	verifica(e.litri == 20.0 and e.quadro == 0.0 and e.urto == 0.0 and e.lavaggio == 0.0 and e.vapori == 0.0, "benzina: alla fine e' tutto spento, con 20 litri")
	e.free()


## Litri dentro una mesh chiusa con le facce verso fuori (in Godot: orarie viste da fuori).
func _litri_mesh(m: Mesh) -> float:
	var f := m.get_faces()
	var v := 0.0
	for i in range(0, f.size(), 3):
		v -= f[i].dot(f[i + 1].cross(f[i + 2])) / 6.0
	return v * 1000.0


## Raffreddamento: la temperatura muove termostato, ventola e livello; tutto si smonta e torna in sede.
func _prova_raffreddamento() -> void:
	var e := Raffreddamento.new()
	root.add_child(e)
	e.monta(false, false)
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
		verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and not v.mosse.is_empty(), "raffreddamento: %s in sede, col suo passo di smontaggio" % v.nome)
	var liquido: Node3D = e.pezzi["vaschetta_acqua liquido"]
	var pelo := func() -> float:
		var a: AABB = liquido.transform * liquido.mesh.get_aabb()
		return -a.position.x * 1000.0
	var fondo := func() -> float:
		var a: AABB = liquido.transform * liquido.mesh.get_aabb()
		return -a.end.x * 1000.0
	var freddo: float = pelo.call()
	var sotto: float = fondo.call()
	verifica(freddo > e.moti.livelli.min and freddo < e.moti.livelli.max, "raffreddamento: a freddo il livello sta tra MIN e MAX")
	for c in [[80.0, 0.0, 0], [87.0, 0.0, 0], [94.5, 0.5, 0], [96.9, 0.66, 0], [97.0, 0.6667, 1], [94.0, 0.4667, 1], [102.0, 1.0, 2], [98.0, 0.7333, 1], [92.0, 0.3333, 0], [96.0, 0.6, 0]]:
		e.temperatura = c[0]
		verifica(absf(e.apertura() - c[1]) < 1e-3 and e.ventola == c[2], "raffreddamento: %.1f gradi, termostato aperto al %.0f%%, ventola %d" % [c[0], e.apertura() * 100.0, e.ventola])
	e.temperatura = 90.0
	verifica(absf(pelo.call() - freddo - e.salita()) < 0.01 and absf(fondo.call() - sotto) < 0.01, "raffreddamento: a 90 gradi il livello sale di %.1f mm, il fondo resta fermo" % e.salita())
	verifica(pelo.call() < e.moti.alto_liquido + e.moti.fondo_liquido, "raffreddamento: anche a caldo il liquido resta nella vaschetta")
	# La girante gira sul suo asse; le palline seguono i tubi e cambiano colore nel radiatore.
	e.spaccato = 1.0
	e.temperatura = 103.0
	var asse := Vector3(e.moti.ventola[0], e.moti.ventola[1], e.moti.ventola[2]) / 1000.0
	var girante: Node3D = e.pezzi["elettroventola girante"]
	e._process(0.1)
	verifica(absf(e.giro_ventola - 130.0) < 1e-3 and (girante.transform * asse).distance_to(asse) < 1e-5, "raffreddamento: la ventola gira attorno al suo asse")
	verifica(e.bolle.all(func(b): return b.visible), "raffreddamento: a termostato aperto l'acqua gira")
	verifica(e._calda_a(0.0) == 1.0 and e._calda_a(1.0) == 0.0, "raffreddamento: calda dal termostato, fredda alla pompa")
	verifica(e._sulla_strada(0.0).distance_to(e.linee.calda[0]) < 0.01 and e._sulla_strada(e._lunga).distance_to(e.linee.fredda[-1]) < 0.1, "raffreddamento: il giro va dal termostato alla pompa, %.0f mm" % e._lunga)
	e.temperatura = 60.0
	verifica(e.bolle.all(func(b): return not b.visible), "raffreddamento: a termostato chiuso nel radiatore non passa niente")
	e.temperatura = 20.0
	e.spaccato = 0.0
	e.giro_ventola = 0.0
	var fatti := []
	for p in Raffreddamento.PASSI:
		e.set(p[1], p[2])
		if Raffreddamento.MOSSE.has(p[1]):
			fatti.append(p[1])
		if p[1] == "manicotto_basso_tolto" and p[2] == 1.0:
			verifica(not liquido.visible and e.spurgo_aperto == 1.0, "raffreddamento: scolato, la vaschetta e' vuota")
		if p[1] == "tubo_acqua_tolto" and p[2] == 1.0:
			verifica(e.voci.all(func(v): return not v.nodo.visible) and e.motore.pezzi["termostato"].visible, "raffreddamento: smontato tutto, resta il motore")
	verifica(Raffreddamento.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "raffreddamento: ogni passo si smonta e si rimonta una volta")
	e.giro_ventola = 0.0
	e._posa()
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "raffreddamento: rimontato, ogni pezzo e' in sede")
	verifica(e.temperatura == 20.0 and e.ventola == 0 and e.spurgo_aperto == 0.0, "raffreddamento: alla fine e' tutto freddo e chiuso")
	e.free()


## Aria: sportelli, manopole, ventola, smontaggio e ritorno. Stessi numeri di tests/test_aria.py.
func _prova_aria() -> void:
	var e := Aria.new()
	root.add_child(e)
	e.monta(false)
	e.set_process(false)
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
		if not v.nome in ["sportelli_aria ricircolo"]:
			verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and v.nodo.visible, "aria: %s in sede" % v.nome)
	verifica(e.strada(3)[2] == false and e.calda() == 0.0, "aria: manopola sul freddo, niente aria dal radiatore")
	# Punta dell'ala bassa: sul freddo davanti al radiatore, sul caldo 33 gradi piu' avanti.
	var punta := Vector3(-388.0, -640.0, 446.0)
	verifica((e.moto("sportello_miscela") * punta).distance_to(punta) < 1e-3, "aria: sportello di miscela sul freddo")
	e.miscela = 1.0
	var avanti: float = punta.z - (e.moto("sportello_miscela") * punta).z
	verifica(absf(avanti - 93.2) < 0.5, "aria: sul caldo la punta va avanti di %.1f mm" % avanti)
	verifica(range(20).all(func(i: int) -> bool: return e.strada(i)[2]), "aria: manopola sul caldo, tutta l'aria dal radiatore")
	e.miscela = 0.5
	var calde: int = range(100).filter(func(i: int) -> bool: return e.strada(i)[2]).size()
	verifica(absi(calde - 50) <= 2, "aria: a meta' manopola meta' dell'aria e' calda")
	e.miscela = 0.0
	e.direzione = 2.0
	var bordo: Vector3 = e.moto("sportelli_aria alto") * Vector3(-685.0, -640.0, 505.0)
	verifica(absf(-bordo.x - 635.0) < 0.5 and bordo.z > 549.0, "aria: sul parabrezza lo sportello chiude le bocchette")
	e.direzione = 1.0
	verifica(e.moto("sportelli_aria alto").is_equal_approx(Transform3D()) and (e.moto("sportelli_aria piedi") * Vector3(-386.0, -640.0, 555.0)).z < 515.0, "aria: sui piedi si apre solo la finestra bassa")
	e.direzione = 0.0
	e.ricircolo = 1.0
	verifica(e.moto("sportelli_aria ricircolo").is_equal_approx(Transform3D()), "aria: col ricircolo la finestra verso fuori e' chiusa")
	e.ricircolo = 0.0
	e.velocita = 2.0
	e.set_process(true)
	e._process(0.1)
	verifica(is_equal_approx(e.giro, 52.0), "aria: seconda velocita', 52 gradi in un decimo di secondo")
	e.velocita = 0.0
	e.giro = 0.0
	e.set_process(false)
	var fatti := []
	for p in Aria.PASSI:
		e.set(p[1], p[2])
		fatti.append(p[1])
		if p[1] == "scatola_aperta" and p[2] == 1.0:
			var restano := ["mezza_scatola_dx", "sportello_miscela", "sportelli_aria"]
			for v in e.voci:
				if v.proprio:
					verifica(v.nodo.visible == (v.id in restano), "aria: smontata, %s" % v.nome)
	verifica(Aria.PASSI.all(func(p): return fatti.count(p[1]) == 2) and fatti.size() == 32, "aria: ogni passo si fa e si disfa una volta")
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "aria: rimontata, ogni pezzo e' in sede")
	e.free()


## Plancia: aria a ogni uscita, cassetto e bocchette, smontaggio e ritorno. Stessi numeri di tests/plancia.py.
func _prova_plancia() -> void:
	for usato in [false, true]:
		var e := Plancia.new()
		root.add_child(e)
		e.monta(usato)
		e.set_process(false)
		var prima := {}
		for v in e.voci:
			prima[v.nome] = v.nodo.transform
			verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and v.nodo.visible, "plancia: %s in sede" % v.nome)
		verifica(e.pezzi["condotto_laterale sinistro plastica"].transform.basis.determinant() < 0.0, "plancia: il condotto sinistro e' specchiato")
		var arrivi := func() -> int:
			var fini := {}
			for i in 12:
				fini[e.strada(i)[-1]] = true
			return fini.size()
		verifica(e.uscita() == "bocchette" and arrivi.call() == 6, "plancia: aria a quattro bocchette e due diffusori")
		e.direzione = 1.0
		verifica(e.uscita() == "piedi" and arrivi.call() == 2, "plancia: aria ai due lati della leva")
		e.direzione = 2.0
		verifica(e.uscita() == "parabrezza" and arrivi.call() == 5, "plancia: aria lungo tutta la fessura")
		e.direzione = 0.0
		var bordo := Vector3(-604.0, -200.0, 684.0)
		e.cassetto_aperto = 1.0
		var aperto: Vector3 = e.moto("cassetto_plancia sportello", Transform3D()) * bordo
		verifica(absf(aperto.z - 783.5) < 1.0 and aperto.x > -508.0, "plancia: cassetto aperto, il bordo arriva a z %.1f, su %.1f" % [aperto.z, -aperto.x])
		e.cassetto_aperto = 0.0
		var fatti := []
		for p in Plancia.PASSI:
			if Plancia.MOSSE.has(p[1]):
				e.set(p[1], p[2])
				fatti.append(p[1])
				if p[1] == "traversa_tolta" and p[2] == 1.0:
					verifica(e.voci.all(func(v): return v.nodo.visible == (v.id in ["montante_plancia", "mezza_scatola_dx", "mezza_scatola_sx", "tubi_riscaldamento", "riparo_tubi", "ventola_abitacolo", "resistenza_ventola"])), "plancia: smontata, restano montanti e riscaldatore")
		verifica(Plancia.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "plancia: ogni passo si smonta e si rimonta una volta")
		verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "plancia: rimontata, ogni pezzo e' in sede")
		e.free()


## Cellula, porte e interni: ogni pezzo in sede, moti, smontaggio e ritorno. Stessi numeri di tests/abitacolo.py.
func _prova_abitacolo() -> void:
	for e: GruppoAuto in [Cellula.new(), Porte.new(), Interni.new(), Tergi.new()]:
		var chi: String = e.file()
		root.add_child(e)
		e.monta(false)
		var prima := {}
		for v in e.voci:
			prima[v.nome] = v.nodo.transform
			verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and v.nodo.visible, "%s: %s in sede" % [chi, v.nome])
		for passo in e.mosse():
			for x in e.mosse()[passo]:
				verifica(e.voci.any(func(v): return v.nome.begins_with(x[0])), "%s: %s muove %s" % [chi, passo, x[0]])
		if e is Porte:
			# Bordo dietro della porta: 921 mm dall'asse della cerniera, aperta di 60 gradi.
			e.porte_aperte = 1.0
			for l in [["destra", 1.0], ["sinistra", -1.0]]:
				var p := Vector3(-300, -678.0 + l[1] * 774.0, 1330)
				var q: Vector3 = e.moto("porta_ant %s carrozzeria" % l[0]) * p
				verifica(absf((q.y + 678.0) * l[1] - 774.0 - 910.0 * sin(deg_to_rad(60.0))) < 0.1 and absf(q.z - 420.0 - 455.0) < 0.1, "porte: la porta %s si apre in fuori" % l[0])
			verifica(e.moto("cerniera_porta ant destra 0 fissa").is_equal_approx(Transform3D()) and not e.moto("cerniera_porta ant destra 0 mobile").is_equal_approx(Transform3D()), "porte: meta' cerniera resta sulla scocca")
			e.porte_aperte = 0.0
			e.porte_aperte = 1.0
			verifica(is_equal_approx(e.giro_forchetta("ant"), 45.0) and e.moto("scontrino_porta ant destra acciaio").is_equal_approx(Transform3D()), "porte: la forchetta si apre, lo scontrino resta sul montante")
			for q in ["ant", "post"]:
				for sin in [false, true]:
					var capi: Array = e.capi_soffietto(q, sin)
					verifica((capi[0] as Vector3).distance_to(capi[2]) < 60.0, "porte: soffietto %s lungo %.0f mm a porta aperta" % [q, (capi[0] as Vector3).distance_to(capi[2])])
			e.porte_aperte = 0.0
			e.vetri_giu = 1.0
			verifica(e.moto("alzacristallo_ant destra corsoio").is_equal_approx(e.moto("vetro_porta_ant destra vetro")), "porte: il corsoio scende col vetro")
			var cima: Vector3 = e.moto("vetro_porta_ant destra vetro") * Vector3(-1180, 0, 900)
			verifica(cima.x > -1180.0 + 280.0, "porte: il vetro scende di %.0f mm" % (cima.x + 1180.0))
			e.vetri_giu = 0.0
			e.portellone_aperto = 1.0
			var basso: Vector3 = e.moto("portellone carrozzeria") * Vector3(-600, -678, 2812)
			verifica(basso.x < -1200.0 and basso.z > 3200.0, "porte: il portellone si alza sopra la testa")
			verifica(is_equal_approx(e.giro_forchetta_portellone(), 45.0) and e.moto("scontrino_portellone acciaio").is_equal_approx(Transform3D()) and e.moto("cablaggio_portellone innesto").is_equal_approx(Transform3D()), "portellone: forchetta aperta, scontrino e innesto restano sulla scocca")
			verifica(e.moto("cerniera_portellone destra fissa").is_equal_approx(Transform3D()) and e.moto("guarnizione_portellone gomma").is_equal_approx(Transform3D()) and not e.moto("cerniera_portellone destra mobile").is_equal_approx(Transform3D()) and not e.moto("targa_post targa").is_equal_approx(Transform3D()), "portellone: ala fissa e guarnizione restano, ala mobile e targa salgono")
			for sin in [false, true]:
				var c: Array = e.capi_molla(sin)
				verifica(absf((c[1] as Vector3).distance_to(c[2]) - 502.0) < 2.0, "portellone: molla a gas estesa, %.1f mm" % (c[1] as Vector3).distance_to(c[2]))
				var nome := "molla_gas_portellone %s " % ("sinistra" if sin else "destra")
				verifica((e.moto(nome + "cilindro") * c[0] as Vector3).distance_to(c[1]) < 1e-2 and (e.moto(nome + "stelo") * c[2] as Vector3).distance_to(c[2]) < 1e-2, "portellone: la molla resta sulle sue sfere")
			var fili: Array = e.capi_soffietto("portellone", false)
			verifica((fili[0] as Vector3).distance_to(fili[2]) < 150.0, "portellone: soffietto lungo %.0f mm" % (fili[0] as Vector3).distance_to(fili[2]))
			e.portellone_aperto = 0.0
			e.tergilunotto = 1.0
			var punta: Vector3 = e.moto("braccio_tergilunotto gomma") * Vector3(-874.0, -303.0, 2775.0)
			verifica(-punta.x > 1150.0 and punta.y < -550.0 and e.moto("dado_tergilunotto zinco").is_equal_approx(Transform3D()), "tergilunotto: la punta sale a %.0f mm" % -punta.x)
			e.tergilunotto = 0.0
		if e is Interni:
			e.sedili = -1.0
			verifica(is_equal_approx(e.moto("sedile_ant destro tessuto").origin.z, -110.0), "interni: sedili avanti di 110 mm")
			e.sedili = 1.0
			verifica(is_equal_approx(e.moto("sedile_ant destro tessuto").origin.z, 45.0), "interni: sedili indietro di 45 mm")
			e.sedili = 0.0
		if e is Tergi:
			e.giri = 0.5
			var su_guida: Vector3 = e.moto("spazzola_tergicristallo_guida gomma") * (e._v(e.moti.guida.cerniera) + Vector3(0, -400, 0))
			verifica(su_guida.distance_to(e._v(e.moti.guida.cerniera) + Vector3(0, -400, 0)) > 300.0, "tergi: a mezzo giro la spazzola è salita")
			for g in 24:
				e.giri = g / 24.0
				for k in ["guida", "pass"]:  # l'asta lega sempre la leva alla manovella
					var p: Vector3 = e._v(e.moti[k].perno_asta)
					verifica((e.moto("tiranteria_tergicristallo asta_" + k) * p).distance_to(e.moto("motorino_tergicristallo manovella") * p) < 0.05, "tergi: l'asta %s resta sulla manovella" % k)
			e.giri = 1.0
			verifica(e.moto("braccio_tergicristallo_guida braccio").is_equal_approx(Transform3D()), "tergi: dopo un giro il braccio e' a riposo")
			e.giri = 0.0
			e.cofano_aperto = 1.0
			verifica(e.moto("tubo_lavacristallo scocca").is_equal_approx(Transform3D()) and e.moto("tubo_lavacristallo cofano").is_equal_approx(e.moto("cofano_ant carrozzeria")), "tergi: il tubo si piega con la cerniera del cofano")
			e.cofano_aperto = 0.0
		var fatti := []
		for p in e.PASSI:
			e.set(p[1], p[2])
			fatti.append(p[1])
			for v in e.voci:
				if v.mosse.any(func(m): return e.get(m[0]) == 1.0 and m[4] == 1.0):
					verifica(v.nodo.visible == (e is Cellula or v.mosse.all(func(m): return e.get(m[0]) != 1.0 or e.resta(m[0]))), "%s: dopo %s, %s" % [chi, p[1], v.nome])
		verifica(e.mosse().keys().all(func(k): return fatti.count(k) == 2), "%s: ogni passo si fa e si disfa una volta" % chi)
		verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "%s: a fine giro ogni pezzo e' in sede" % chi)
		e.free()


## Carrozzeria: serratura, sicura, asta, smontaggio e ritorno. Stessi numeri di tests/test_carrozzeria.py.
func _prova_carrozzeria() -> void:
	var e := Carrozzeria.new()
	root.add_child(e)
	e.monta(false)
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
		verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and v.nodo.visible, "carrozzeria: %s in sede" % v.nome)
	verifica(e.pezzi["parafango_ant sinistro carrozzeria"].transform.basis.determinant() < 0.0, "carrozzeria: il parafango sinistro e' specchiato")
	verifica(e.pezzi["ruota sinistra pneumatico_ant fianco"].transform.basis.determinant() > 0.0, "carrozzeria: la gomma sinistra non e' specchiata")
	verifica(e.giro_scrocco() == 0.0, "carrozzeria: a cofano chiuso la forchetta e' chiusa")
	e.leva_tirata = 1.0
	verifica(is_equal_approx(e.alzato(), 0.015) and absf(e.giro_scrocco() + 28.1) < 0.1, "carrozzeria: leva tirata, forchetta a %.1f gradi" % e.giro_scrocco())
	e.cofano_aperto = 0.2
	verifica(is_equal_approx(e.alzato(), 0.015), "carrozzeria: prima si sposta la sicura, poi si alza")
	e.cofano_aperto = 0.7
	verifica(is_equal_approx(e.alzato(), e.moti.oltre), "carrozzeria: per infilare l'asta si alza un po' oltre")
	e.cofano_aperto = 1.0
	verifica(is_equal_approx(e.alzato(), 1.0) and e.giro_scrocco() == -45.0, "carrozzeria: cofano appoggiato all'asta")
	# La punta dell'asta e' nell'asola del cofano.
	var lungo := Vector3(-0.21, 0, 1).normalized() * float(e.moti.lunghezza_asta)
	var punta: Vector3 = e._moto("asta_cofano") * (e._v(e.moti.perno_asta) + lungo)
	verifica(punta.distance_to(e._moto("cofano_ant") * e._v(e.moti.asola)) < 0.05, "carrozzeria: la punta dell'asta e' nell'asola")
	e.cofano_aperto = 0.0
	e.leva_tirata = 0.0
	var fatti := []
	for p in Carrozzeria.PASSI:
		e.set(p[1], p[2])
		fatti.append(p[1])
		if p[1] == "cofano_tolto" and p[2] == 1.0:
			var restano: Array = ["longherone_ant", "ossatura_parafango", "cerniera_cofano", "asta_cofano", "vite_cerniera_m8"]
			for file in Carrozzeria.ATTORNO:
				restano += Carrozzeria.ATTORNO[file]
			restano.erase("faro_ant")
			restano.erase("freccia_laterale")  # escono col parafango
			for v in e.voci:
				verifica(v.nodo.visible == (v.id in restano and not v.nome.begins_with("vite_cerniera_m8 cofano")), "carrozzeria: smontata, %s" % v.nome)
	verifica(Carrozzeria.PASSI.all(func(p): return fatti.count(p[1]) == 2) and fatti.size() == 26, "carrozzeria: ogni passo si fa e si disfa una volta")
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "carrozzeria: rimontata, ogni pezzo e' in sede")
	e.free()


## Scocca: ogni pezzo in sede, smontaggio e ritorno; il lato sinistro e' specchiato e piu' lungo.
func _prova_scocca() -> void:
	var e := Scocca.new()
	root.add_child(e)
	e.monta(false)
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
		verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and v.nodo.visible, "scocca: %s in sede" % v.nome)
	var destro: MeshInstance3D = e.pezzi["longherone_ant destro vernice_scocca"]
	var sinistro: MeshInstance3D = e.pezzi["longherone_ant sinistro vernice_scocca"]
	verifica(sinistro.transform.basis.determinant() < 0.0 and destro.transform.basis.determinant() > 0.0, "scocca: il puntone sinistro e' specchiato")
	verifica(sinistro.mesh.get_aabb().size.z > destro.mesh.get_aabb().size.z + 0.3, "scocca: il sinistro prosegue sotto la batteria")
	e.spaccato = 1.0
	verifica(e.pezzi["pianale vernice_scocca"].material_override != null, "scocca: pianale in trasparenza")
	e.spaccato = 0.0
	verifica(e.pezzi["pianale vernice_scocca"].material_override == null, "scocca: pianale richiuso")
	var fatti := []
	for p in Scocca.PASSI:
		if Scocca.MOSSE.has(p[1]):
			e.set(p[1], p[2])
			fatti.append(p[1])
			if p[1] == "serbatoio_tolto" and p[2] == 1.0:
				verifica(e.voci.all(func(v): return v.nodo.visible == (v.id in ["longherone_ant", "pianale", "gancio_scarico", "centralina_vano_motore"])), "scocca: smontato tutto, resta cio' che e' saldato")
	verifica(Scocca.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "scocca: ogni passo si smonta e si rimonta una volta")
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "scocca: rimontato, ogni pezzo e' in sede")
	e.free()


## Scarico: gas, flessibile che segue il motore senza staccarsi, smontaggio e ritorno in sede.
func _prova_scarico() -> void:
	var e := Scarico.new()
	root.add_child(e)
	e.monta(false)
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
		verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5 and v.nodo.visible, "scarico: %s in sede" % v.nome)
	var fermo: AABB = e._flessibile.mesh.get_aabb()
	var dritti: PackedVector3Array = e._flessibile.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	e.dondolo = 1.0
	var giro: Transform3D = e.dondola(Scarico.DONDOLIO)
	var piegati: PackedVector3Array = e._flessibile.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var ok := true
	for i in dritti.size():
		var p := dritti[i] * 1000.0
		if p.z < e.moti.flessibile[0] + 17.0:
			ok = ok and (giro * p).distance_to(piegati[i] * 1000.0) < 0.01
		elif p.z > e.moti.flessibile[1] - 17.0:
			ok = ok and p.distance_to(piegati[i] * 1000.0) < 0.01
	verifica(ok, "scarico: il flessibile resta attaccato al motore davanti e al tubo dietro")
	var via: float = (giro * Vector3(-22, -585, -289)).distance_to(Vector3(-22, -585, -289))
	verifica(via > 4.0 and via < 7.0, "scarico: dando gas la flangia si sposta di %.1f mm" % via)
	verifica(e.pezzi["tubo_scarico_centrale tubo"].transform == prima["tubo_scarico_centrale tubo"], "scarico: il tubo dietro sta fermo")
	e.dondolo = 0.0
	verifica(e._flessibile.mesh.get_aabb().is_equal_approx(fermo), "scarico: il flessibile torna dritto")
	e.gas = 0.5
	var accese: int = e._bolle.filter(func(b): return b.visible).size()
	verifica(absi(accese * 2 - e._bolle.size()) <= 1, "scarico: a meta' i gas sono a meta' strada")
	e.gas = 0.0
	verifica(e._bolle.all(func(b): return not b.visible), "scarico: motore spento, niente gas")
	e.spaccato = 1.0
	verifica(e.pezzi["silenziatore_post guscio"].material_override != null and e.pezzi["silenziatore_post interno"].material_override == null, "scarico: in trasparenza si vede l'interno")
	e.spaccato = 0.0
	verifica(e.pezzi["silenziatore_post guscio"].material_override == null, "scarico: richiuso")
	var fatti := []
	for p in Scarico.PASSI:
		if Scarico.MOSSE.has(p[1]):
			e.set(p[1], p[2])
			fatti.append(p[1])
			if p[1] == "catalizzatore_tolto" and p[2] == 1.0:
				verifica(e.voci.all(func(v): return v.nodo.visible == (v.id in ["gancio_scarico", "blocco_motore", "coppa_olio"])), "scarico: smontato tutto, restano ganci e motore")
	verifica(Scarico.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "scarico: ogni passo si smonta e si rimonta una volta")
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "scarico: rimontato, ogni pezzo e' in sede")
	e.free()


## Pedale, leva e cavi: gli angoli escono dalle lunghezze dei cavi, gli stessi numeri di tests/comandi.py.
func _prova_comandi() -> void:
	var e := Comandi.new()
	root.add_child(e)
	e.monta(false)
	var prima := {}
	for v in e.voci:
		prima[v.nome] = v.nodo.transform
		verifica(v.nodo.transform.origin.distance_to(v.sede.origin / 1000.0) < 1e-5, "comandi: %s in sede" % v.nome)
	e.pedale = 1.0
	verifica(absf(e.corsa_piede() - 140.0) < 1.5 and absf(e.cambio.corsa_frizione() - 8.1) < 0.1, "comandi: %.1f mm al piede, %.1f al reggispinta" % [e.corsa_piede(), e.cambio.corsa_frizione()])
	var fondo: float = e.angoli.pedale
	e.cavo_lento = 1.0
	verifica(absf(e.angoli.pedale - fondo) < 0.15 and e.cambio.corsa_frizione() < 7.1, "comandi: cavo lento, a fondo corsa il reggispinta fa solo %.1f mm" % e.cambio.corsa_frizione())
	e.pedale = 0.0
	verifica(absf(e.corsa_piede() - 20.0) < 1.0, "comandi: cavo lento, il pedale riposa %.0f mm piu' in basso" % e.corsa_piede())
	e.cavo_lento = 0.0
	for c in [["1", -1, -1], ["2", 1, -1], ["3", -1, 0], ["4", 1, 0], ["5", -1, 1], ["R", 1, 1]]:
		e.set("marcia_" + c[0], 1.0)
		var p := e.pomello()
		verifica(signf(p.z) == c[1] and absf(p.z) > 50.0 and absf(p.y - 36.5 * c[2]) < 1.0 and e.cambio.marcia == c[0], "comandi: marcia %s, pomello %.0f mm avanti e %.0f a destra" % [c[0], -p.z, p.y])
		for k in ["innesto", "selezione"]:
			var tutto: float = e._snodo[k].distance_to(e.moti.uscita[k]) + e._attacco[k].distance_to(e.moti.entrata[k])
			verifica(absf(tutto - e.moti.snodo[k].distance_to(e.moti.uscita[k]) - e.moti.attacco[k].distance_to(e.moti.entrata[k])) < 0.01, "  il cavo di %s non si allunga" % k)
		e.set("marcia_" + c[0], 0.0)
	var fatti := []
	for p in Comandi.PASSI:
		if Comandi.MOSSE.has(p[1]):
			e.set(p[1], p[2])
			fatti.append(p[1])
			if p[1] == "pedale_tolto" and p[2] == 1.0:
				verifica(e.voci.all(func(v): return not v.nodo.visible) and e.cambio.pezzi["staffa_cavi"].visible, "comandi: smontato tutto, sul cambio resta la staffa")
	verifica(Comandi.MOSSE.keys().all(func(k): return fatti.count(k) == 2), "comandi: ogni passo si smonta e si rimonta una volta")
	verifica(e.voci.all(func(v): return v.nodo.visible and v.nodo.transform.is_equal_approx(prima[v.nome])), "comandi: rimontato, ogni pezzo e' in sede")
	e.free()


func _alta_mesh(m: MeshInstance3D) -> float:
	var su := -INF
	var giu := INF
	for p in _in_mm(m).get_faces():
		su = maxf(su, p.y)
		giu = minf(giu, p.y)
	return su - giu


## Freno a tamburo: tutto in sede, freno a mano che allarga le ganasce, viti che girano dal verso giusto sui due lati.
func _prova_posteriore() -> void:
	var segni := []
	for sinistra in [false, true]:
		var f := FrenoPosteriore.new()
		f.monta(false, sinistra)
		f.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.RIGHT if sinistra else Vector3.LEFT)
		root.add_child(f)
		var chi := "posteriore %s: " % ("sinistro" if sinistra else "destro")
		verifica(f.global_basis.determinant() * (-1.0 if sinistra else 1.0) > 0, chi + "gruppo del lato giusto")
		verifica(f.pezzi.Pneumatico.global_basis.determinant() > 0, chi + "gomma non specchiata: le scritte si leggono")
		var davanti: float = f.pezzi["Ganascia davanti"].position.z
		f.freno_a_mano_rilasciato = 1.0
		verifica(absf(f.pezzi["Ganascia davanti"].position.z - davanti - 0.0004) < 1e-6 and absf(f.angolo_leva()) < 1e-6, chi + "rilasciando il freno a mano le ganasce si staccano di 0,4 mm")
		var verso := []
		for p in [["bulloni_tolti", "Bullone 0"], ["viti_tamburo_tolte", "Vite spina"], ["dado_tolto", "Dado"], ["cilindretto_tolto", "Raccordo"]]:
			var n: Node3D = f.pezzi[p[1]]
			var prima := n.global_basis.orthonormalized()
			f.set(p[0], 0.002)
			var giro := (n.global_basis.orthonormalized() * prima.inverse()).get_rotation_quaternion()
			f.set(p[0], 0.0)
			verso.append(signf(Vector3(giro.x, giro.y, giro.z).dot(n.global_basis.y)))
		segni.append(verso)
		for p in ["bulloni_tolti", "ruota_tolta", "viti_tamburo_tolte", "tamburo_tolto", "coperchietto_tolto", "dado_tolto", "mozzo_tolto", "molla_bassa_tolta", "fermi_tolti", "cavo_staccato", "ganasce_tolte", "ganasce_separate", "cilindretto_tolto"]:
			f.set(p, 1.0)
		var restano: Array = f.pezzi.keys().filter(func(n): return f.pezzi[n].is_visible_in_tree())
		restano.sort()
		verifica(restano == ["Assale", "Cavo", "Fuso", "Ganascia davanti", "Ganascia dietro", "Leva", "Molla alta", "Piatto", "Raccordo", "Registro"], chi + "smontato, restano piatto e ganasce a parte %s" % [restano])
		for p in ["bulloni_tolti", "ruota_tolta", "viti_tamburo_tolte", "tamburo_tolto", "coperchietto_tolto", "dado_tolto", "mozzo_tolto", "molla_bassa_tolta", "fermi_tolti", "cavo_staccato", "ganasce_tolte", "ganasce_separate", "cilindretto_tolto"]:
			f.set(p, 0.0)
		verifica(f.pezzi.keys().all(func(n): return f.pezzi[n].visible and f.pezzi[n].transform.is_equal_approx(f._sede[f.pezzi[n]])), chi + "rimontato, ogni pezzo e' in sede")
		f.free()
	verifica(segni[0] == segni[1] and segni[0] == [1.0, 1.0, 1.0, 1.0], "posteriore: si svita sempre in senso antiorario, sui due lati %s" % [segni])


## La gamba al banco: la molla riempie lo spazio, si stringe, si rilascia, e i pezzi tornano in sede.
func _prova_banco() -> void:
	var g := GambaMolleggiata.new()
	root.add_child(g)
	g.monta(false)
	var spazio := (g.spallamento - g.appoggio) * 1000.0
	verifica(absf(g.lunghezza_molla() - spazio) < 0.05, "banco: molla montata lunga quanto lo spazio tra i piattelli, %.1f mm" % spazio)
	verifica(g.spinta() > 1200 and g.spinta() < 2000, "banco: la molla spinge %.0f N anche a ruota sollevata" % g.spinta())
	verifica(absf(_alta(g) - spazio) < 0.3, "banco: anche il modello e' compresso, %.1f mm" % _alta(g))
	g.compressa = 1.0
	verifica(absf(_alta(g) - 225.0) < 0.3 and g.spinta() > 1800, "banco: compressore stretto, %.0f mm" % _alta(g))
	g.rilasciata = 1.0
	verifica(absf(_alta(g) - 357.0) < 0.3 and absf(g.spinta()) < 0.1, "banco: molla libera, nessuna spinta")
	for p in ["dado_tolto", "testa_tolta", "tampone_tolto", "molla_tolta"]:
		g.set(p, 1.0)
		g.set(p, 0.0)
	verifica(g.pezzi.keys().all(func(n): return g.pezzi[n].position.is_equal_approx(g._sede[n])), "banco: rimontando ogni pezzo torna in sede")
	g.queue_free()


## Altezza vera della mesh della molla, in mm.
func _alta(g: GambaMolleggiata) -> float:
	var su := -INF
	var giu := INF
	var facce := _in_mm(g._filo).get_faces()
	for p in facce:
		su = maxf(su, p.y)
		giu = minf(giu, p.y)
	return su - giu


## Montante, cuscinetto e ammortizzatore al loro posto, e bulloni che escono nel verso giusto.
func _prova_sospensione(f: FrenoAnteriore) -> void:
	var q := f.montante
	var alto := Vector3(-q.quota("altezza_bullone_superiore"), -q.quota("rientro_bullone_superiore"), 0)
	var b0: Vector3 = f.bulloni_montante[0].position * 1000.0
	var b1: Vector3 = f.bulloni_montante[1].position * 1000.0
	verifica(Vector2(b0.x, b0.y).distance_to(Vector2(alto.x, alto.y)) < 0.01 and absf(b0.distance_to(b1) - q.quota("interasse_bulloni")) < 0.01, "  bulloni nei fori del montante")
	var a: Node3D = f.get_node("Anello")
	verifica(absf(a.position.y * 1000.0 + 16.3) < 0.01, "  anello elastico contro il cuscinetto, dal lato interno")
	verifica(f.gamba.basis.y.x < -0.95 and f.gamba.basis.y.y < 0.0, "  ammortizzatore verso l'alto e inclinato verso il centro auto")
	f.bulloni_montante_tolti = 1.0
	verifica(f.bulloni_montante[0].position.z < b0.z / 1000.0 - 0.07 and f.dadi_montante[0].position.z > 0.06, "  bulloni in avanti, dadi all'indietro")
	f.bulloni_montante_tolti = 0.0


func _mesh(n: Node3D) -> MeshInstance3D:
	return n if n is MeshInstance3D else n.find_children("*", "MeshInstance3D", true, false)[0]


## Quota Y piu' vicina al disco: il minimo per la pastiglia esterna, il massimo per l'interna.
func _faccia(pastiglia: Node3D, minimo: bool) -> float:
	var m := _mesh(pastiglia)
	var a := m.global_transform * m.get_aabb()
	return a.position.y if minimo else a.end.y


## Controlla la scala reale (0 = asse non controllato) e il numero di materiali.
func _prova_modelli(p: Parte, mm: Vector3, materiali: int) -> void:
	for v in p.dati.varianti:
		var n := p.modello(v)
		var m := _mesh(n)
		var s := m.get_aabb().size * 1000.0
		var ok := true
		for i in 3:
			ok = ok and (mm[i] == 0 or absf(s[i] - mm[i]) < 0.05)
		verifica(ok and (materiali == 0 or m.mesh.get_surface_count() == materiali), "%s %s: scala reale e %d materiali" % [p.dati.id, v, materiali])
		n.free()


func _premi_vista(visore: Node, id: String) -> void:
	for b in visore.get_node("%Viste").get_children():
		if b.get_meta("vista") == id:
			b.pressed.emit()


## Ogni modello esportato in scala e coi suoi materiali.
func _prova_schede() -> void:
	var disco := Parte.carica("disco_freno_ant")
	var past := Parte.carica("pastiglia_freno_ant")
	_prova_modelli(disco, Vector3(240, 40, 240), 2)
	_prova_modelli(past, Vector3(114.9, 0, 0), 3)
	_prova_modelli(Parte.carica("pinza_freno_ant"), Vector3.ZERO, 4)
	_prova_modelli(Parte.carica("pistoncino_freno_ant"), Vector3(47.9, 50, 47.9), 1)
	_prova_modelli(Parte.carica("perno_guida_pinza_ant"), Vector3(17, 90, 17), 1)
	_prova_modelli(Parte.carica("supporto_pinza_ant"), Vector3.ZERO, 2)
	_prova_modelli(Parte.carica("vite_supporto_ant"), Vector3(0, 32, 0), 1)
	_prova_modelli(Parte.carica("perno_inferiore_pinza_ant"), Vector3(7, 42, 7), 1)
	_prova_modelli(Parte.carica("coppiglia_pinza_ant"), Vector3.ZERO, 1)
	_prova_modelli(Parte.carica("tubo_freno_ant"), Vector3(29, 465, 29), 2)
	_prova_modelli(Parte.carica("cerchio_ant"), Vector3.ZERO, 3)
	_prova_modelli(Parte.carica("pneumatico_ant"), Vector3(0, 158.6, 0), 2)
	_prova_modelli(Parte.carica("bullone_ruota"), Vector3(0, 48.5, 0), 1)
	_prova_modelli(Parte.carica("mozzo_ant"), Vector3(116, 62.5, 116), 2)
	_prova_modelli(Parte.carica("cuscinetto_ruota_ant"), Vector3(66, 33, 66), 4)
	_prova_modelli(Parte.carica("vite_spina_disco_ant"), Vector3(0, 37, 0), 1)
	_prova_modelli(Parte.carica("vite_disco_ant"), Vector3(0, 19, 0), 1)
	_prova_modelli(Parte.carica("raccordo_tubo_freno_ant"), Vector3(0, 60, 0), 2)

	_prova_modelli(Parte.carica("montante_ant"), Vector3.ZERO, 2)
	_prova_modelli(Parte.carica("anello_cuscinetto_ant"), Vector3(0, 2.5, 68.8), 1)
	_prova_modelli(Parte.carica("bullone_montante_ant"), Vector3(0, 62, 0), 1)
	_prova_modelli(Parte.carica("dado_montante_ant"), Vector3(0, 10, 0), 1)
	for v in [["nuovo", 542.0], ["trasudante", 542.0], ["scarico", 383.0]]:
		var n := Parte.carica("ammortizzatore_ant").modello(v[0])
		verifica(absf(_mesh(n).get_aabb().size.y * 1000.0 - v[1]) < 0.05 and _mesh(n).mesh.get_surface_count() == 3, "ammortizzatore %s: lungo %.0f mm" % v)
		n.free()

	for m in [["supporto_ammortizzatore_ant", Vector3(0, 43, 0), 2], ["cuscinetto_ammortizzatore_ant", Vector3(45.3, 20.8, 45.3), 2], ["piattello_superiore_ant", Vector3(132.2, 0, 132.2), 1],
			["tampone_ant", Vector3(56, 0, 56), 2], ["cuffia_ammortizzatore_ant", Vector3(64, 164.5, 64), 1], ["dado_stelo_ant", Vector3(0, 12, 0), 1], ["dado_duomo_ant", Vector3(0, 10.3, 0), 1],
			["scodellino_duomo_ant", Vector3(72, 0, 72), 1], ["duomo_ant", Vector3(180, 0, 180), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["semiasse_ant", Vector3(0, 827, 0), 5], ["dado_semiasse_ant", Vector3(0, 18, 32), 1], ["braccio_ant", Vector3.ZERO, 5], ["bullone_sfera_ant", Vector3(0, 49, 0), 1], ["dado_sfera_ant", Vector3(0, 9, 0), 1],
			["bullone_braccio_ant", Vector3(0, 82, 0), 1], ["bullone_braccio_ant_post", Vector3(0, 83, 0), 1], ["testina_sterzo_ant", Vector3.ZERO, 3], ["dado_testina_ant", Vector3(0, 10, 0), 1], ["tirante_sterzo_ant", Vector3(0, 242, 35), 3],
			["bielletta_ant", Vector3.ZERO, 4], ["dado_bielletta_ant", Vector3(0, 9, 0), 1], ["barra_stabilizzatrice_ant", Vector3.ZERO, 3], ["vite_sensore_ant", Vector3(0, 24, 0), 1], ["culla_ant", Vector3.ZERO, 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["tamburo_post", Vector3(0, 54, 0), 2], ["ganascia_post", Vector3(0, 32, 0), 2], ["leva_freno_mano_post", Vector3.ZERO, 1], ["cilindretto_post", Vector3.ZERO, 4], ["vite_cilindretto_post", Vector3.ZERO, 1], ["registro_post", Vector3.ZERO, 2],
			["molla_superiore_post", Vector3.ZERO, 1], ["molla_inferiore_post", Vector3.ZERO, 1], ["fermo_ganascia_post", Vector3.ZERO, 3], ["cavo_freno_mano_post", Vector3.ZERO, 4], ["piatto_post", Vector3(0, 0, 210), 2],
			["mozzo_post", Vector3(117, 60.8, 117), 4], ["dado_mozzo_post", Vector3.ZERO, 1], ["coperchietto_post", Vector3.ZERO, 1], ["fuso_post", Vector3.ZERO, 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["assale_post", Vector3.ZERO, 1], ["boccola_assale_post", Vector3(0, 52, 0), 3], ["staffa_assale_post", Vector3.ZERO, 1], ["molla_post", Vector3(0, 305, 0), 1], ["piattello_molla_post", Vector3(135, 3.3, 135), 1],
			["tampone_post", Vector3(62, 106, 62), 1], ["ammortizzatore_post", Vector3(0, 417, 0), 7], ["vite_ammortizzatore_post", Vector3.ZERO, 1], ["bullone_ammortizzatore_post", Vector3.ZERO, 1], ["bullone_boccola_post", Vector3.ZERO, 1],
			["dado_assale_post", Vector3(0, 10, 0), 1], ["vite_staffa_assale_post", Vector3.ZERO, 1], ["scocca_post", Vector3.ZERO, 1]]:
		if m[0] != "molla_post":  # la mesh con forma chiave ha un ingombro che comprende anche la forma compressa
			_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["scatola_sterzo_ant", Vector3.ZERO, 4], ["cuffia_sterzo_ant", Vector3(0, 200, 0), 3], ["traversa_ant", Vector3.ZERO, 1], ["vite_scatola_sterzo", Vector3(0, 55, 0), 1], ["albero_sterzo", Vector3.ZERO, 5], ["bullone_snodo_sterzo", Vector3(0, 38, 0), 1],
			["piantone_sterzo", Vector3.ZERO, 6], ["volante", Vector3.ZERO, 3], ["vite_volante", Vector3(0, 38, 0), 1], ["pedale_freno", Vector3.ZERO, 5], ["servofreno", Vector3(0, 244, 0), 10], ["tubo_depressione", Vector3.ZERO, 4], ["dado_servofreno", Vector3(0, 8, 0), 1], ["pompa_freni", Vector3(0, 0, 150), 3],
			["dado_pompa_freni", Vector3(0, 8, 0), 1], ["serbatoio_freni", Vector3(0, 0, 108), 5], ["centralina_abs", Vector3.ZERO, 4], ["tubi_freno", Vector3.ZERO, 8], ["tubo_freno_post", Vector3(0, 188, 0), 2], ["tubo_assale_post", Vector3.ZERO, 2], ["leva_freno_mano", Vector3.ZERO, 11],
			["cavo_freno_mano", Vector3.ZERO, 4], ["bottiglia_spurgo", Vector3(64, 129, 64), 3]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["tubo_scarico_centrale", Vector3.ZERO, 3], ["silenziatore_post", Vector3.ZERO, 3], ["guarnizione_scarico", Vector3.ZERO, 1], ["dado_scarico", Vector3(0, 8, 0), 1], ["fascetta_scarico", Vector3.ZERO, 2], ["fascetta_catalizzatore", Vector3.ZERO, 2], ["gommino_scarico", Vector3(54, 24.8, 43), 1],
			["gancio_scarico", Vector3.ZERO, 1], ["paracalore_scarico", Vector3(108, 0, 0), 1], ["vite_paracalore", Vector3(0, 16, 0), 1],
			["staffa_catalizzatore", Vector3.ZERO, 1], ["vite_staffa_scarico", Vector3(0, 24, 0), 1], ["paracalore_pianale", Vector3(0, 190, 355), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["sfera_scatto", Vector3(6, 0, 6), 1], ["tappo_scatto", Vector3(0, 12, 0), 1], ["sensore_velocita", Vector3.ZERO, 0], ["anello_semiasse", Vector3.ZERO, 1], ["molla_scatto", Vector3.ZERO, 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["pedale_frizione", Vector3.ZERO, 4], ["cavo_frizione", Vector3.ZERO, 6], ["registro_frizione", Vector3.ZERO, 2], ["leva_cambio", Vector3.ZERO, 5], ["cavo_innesto", Vector3.ZERO, 8], ["cavo_selezione", Vector3.ZERO, 8],
			["molletta_cavo", Vector3(26, 1.4, 0), 1], ["staffa_cavi", Vector3.ZERO, 1], ["rinvio_selezione", Vector3.ZERO, 2], ["vite_staffa_cavi", Vector3(0, 25, 0), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["radiatore", Vector3.ZERO, 0], ["elettroventola", Vector3.ZERO, 3], ["manicotto_superiore", Vector3.ZERO, 1], ["manicotto_inferiore", Vector3.ZERO, 1], ["tubo_acqua", Vector3.ZERO, 2], ["vite_tubo_acqua", Vector3(0, 24, 0), 1],
			["vite_ventola", Vector3(0, 22, 0), 1], ["vite_spurgo_radiatore", Vector3(0, 21, 0), 1], ["gommino_radiatore", Vector3.ZERO, 1], ["vaschetta_acqua", Vector3.ZERO, 3], ["tappo_vaschetta", Vector3(0, 39, 50), 3],
			["fascetta_grande", Vector3.ZERO, 1], ["fascetta_media", Vector3.ZERO, 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["serbatoio_benzina", Vector3.ZERO, 0], ["pompa_benzina", Vector3(245, 0, 0), 9], ["guarnizione_pompa", Vector3(0, 6, 0), 1], ["ghiera_pompa", Vector3(155, 30, 155), 1], ["vite_serbatoio", Vector3(0, 33, 0), 1],
			["bocchettone_benzina", Vector3.ZERO, 2], ["tappo_benzina", Vector3(70, 46, 70), 2], ["manicotto_benzina", Vector3.ZERO, 1], ["fascetta_benzina", Vector3.ZERO, 1], ["tubo_mandata", Vector3.ZERO, 2], ["tubo_sfiato_serbatoio", Vector3.ZERO, 2],
			["canister", Vector3.ZERO, 0], ["vite_canister", Vector3(0, 22, 0), 1], ["tubo_vapori_serbatoio", Vector3.ZERO, 2], ["tubo_vapori_motore", Vector3.ZERO, 2], ["valvola_vapori", Vector3(0, 80, 0), 0], ["tubo_vapori_aspirazione", Vector3.ZERO, 2],
			["interruttore_inerziale", Vector3.ZERO, 2]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["longherone_ant", Vector3.ZERO, 1], ["traversa_rinforzo_ant", Vector3.ZERO, 1], ["traversa_superiore_ant", Vector3.ZERO, 1], ["staffa_radiatore", Vector3.ZERO, 1], ["supporto_batteria", Vector3.ZERO, 1],
			["staffa_batteria", Vector3(0, 28, 0), 1], ["pianale", Vector3(0, 1300, 2260), 1], ["vite_scocca_m6", Vector3(0, 22, 0), 1], ["vite_scocca_m8", Vector3(0, 28, 0), 1], ["vite_scocca_m10", Vector3(0, 35, 0), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["parafango_ant", Vector3.ZERO, 1], ["ossatura_parafango", Vector3.ZERO, 1], ["passaruota_ant", Vector3.ZERO, 1], ["cofano_ant", Vector3(0, 1290, 0), 1], ["cerniera_cofano", Vector3.ZERO, 2], ["asta_cofano", Vector3.ZERO, 1],
			["tampone_cofano", Vector3(0, 18, 18), 1], ["serratura_cofano", Vector3.ZERO, 3], ["cavo_cofano", Vector3.ZERO, 3], ["griglia_ant", Vector3.ZERO, 1], ["paraurti_ant", Vector3.ZERO, 1], ["fendinebbia", Vector3.ZERO, 3], ["cornice_fendinebbia", Vector3.ZERO, 1], ["portatarga_ant", Vector3(120, 372, 0), 1],
			["vite_carrozzeria_m6", Vector3(0, 22, 0), 1], ["vite_cerniera_m8", Vector3(0, 28, 0), 1], ["vite_paraurti", Vector3(0, 23, 0), 1], ["vite_autofilettante", Vector3(0, 20.5, 0), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["filtro_aria", Vector3(48, 282, 123), 2], ["scatola_filtro", Vector3.ZERO, 1], ["coperchio_filtro", Vector3.ZERO, 1], ["gancio_filtro", Vector3.ZERO, 1], ["guarnizione_farfalla", Vector3.ZERO, 1], ["vite_filtro_aria", Vector3(0, 22, 0), 1],
			["manicotto_aria", Vector3.ZERO, 1], ["presa_aria", Vector3.ZERO, 1], ["tubo_vapori_olio", Vector3.ZERO, 0], ["radiatore_riscaldamento", Vector3.ZERO, 2], ["tubi_riscaldamento", Vector3.ZERO, 1], ["riparo_tubi", Vector3.ZERO, 1],
			["guarnizione_paratia", Vector3(0, 0, 19.5), 1], ["mezza_scatola_dx", Vector3.ZERO, 1], ["mezza_scatola_sx", Vector3.ZERO, 1], ["sportello_miscela", Vector3.ZERO, 1], ["sportelli_aria", Vector3.ZERO, 3], ["ventola_abitacolo", Vector3.ZERO, 3],
			["resistenza_ventola", Vector3.ZERO, 1], ["comandi_riscaldatore", Vector3.ZERO, 5], ["cavi_riscaldatore", Vector3.ZERO, 3], ["manicotto_riscaldamento", Vector3.ZERO, 1], ["manicotto_ritorno", Vector3.ZERO, 1],
			["fascetta_riscaldamento", Vector3.ZERO, 1], ["vite_riscaldatore", Vector3(0, 18.5, 0), 1], ["vite_spurgo_riscaldamento", Vector3.ZERO, 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["rivestimento_plancia", Vector3(0, 1360, 0), 1], ["cornice_quadro", Vector3.ZERO, 1], ["cassetto_plancia", Vector3.ZERO, 2], ["vano_plancia", Vector3(0, 208, 0), 1], ["bocchetta_plancia", Vector3(76, 18, 76), 2], ["condotto_centrale", Vector3.ZERO, 1],
			["condotto_laterale", Vector3.ZERO, 1], ["condotto_parabrezza", Vector3(0, 652, 0), 1], ["condotto_piedi", Vector3(0, 342, 0), 1], ["traversa_plancia", Vector3(0, 1450, 0), 1], ["montante_plancia", Vector3.ZERO, 1],
			["vite_traversa_plancia", Vector3(0, 28, 0), 1], ["dado_piantone", Vector3(0, 8, 0), 1], ["vite_plancia", Vector3(0, 20.5, 0), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["fiancata", Vector3.ZERO, 1], ["pannello_coda", Vector3.ZERO, 1], ["paratia", Vector3.ZERO, 1], ["passaruota_post", Vector3.ZERO, 1], ["sottoporta", Vector3.ZERO, 1], ["tetto", Vector3.ZERO, 1], ["tunnel_pianale", Vector3.ZERO, 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["cerniera_porta", Vector3.ZERO, 2], ["griglia_parabrezza", Vector3.ZERO, 1], ["lunotto", Vector3.ZERO, 2], ["maniglia_porta", Vector3.ZERO, 1], ["parabrezza", Vector3.ZERO, 1], ["paraurti_post", Vector3.ZERO, 1], ["porta_ant", Vector3.ZERO, 1], ["porta_post", Vector3.ZERO, 1], ["portellone", Vector3.ZERO, 1], ["specchio_est", Vector3.ZERO, 0], ["sportello_benzina", Vector3.ZERO, 1], ["vetro_laterale", Vector3.ZERO, 1], ["vetro_porta_ant", Vector3.ZERO, 1], ["vetro_porta_post", Vector3.ZERO, 1], ["vite_cerniera_porta", Vector3(0, 28, 0), 1], ["serratura_porta", Vector3.ZERO, 4], ["scontrino_porta", Vector3.ZERO, 1], ["alzacristallo_ant", Vector3.ZERO, 7], ["alzacristallo_post", Vector3.ZERO, 7], ["maniglia_interna", Vector3.ZERO, 2], ["manovella_vetro", Vector3.ZERO, 1], ["cablaggio_porta_ant", Vector3.ZERO, 5], ["cablaggio_porta_post", Vector3.ZERO, 4], ["dado_alzacristallo", Vector3(0, 5, 0), 1], ["vite_scontrino", Vector3(0, 18.5, 0), 1], ["vite_serratura_porta", Vector3(0, 18, 0), 1], ["vite_paraurti_post", Vector3(0, 24, 0), 1], ["serratura_portellone", Vector3.ZERO, 2], ["scontrino_portellone", Vector3.ZERO, 1], ["vite_scontrino_portellone", Vector3(0, 18.5, 0), 1], ["vite_portellone", Vector3(0, 20.5, 0), 1], ["molla_gas_portellone", Vector3.ZERO, 2], ["perno_molla_gas", Vector3.ZERO, 1],
			["motorino_tergilunotto", Vector3.ZERO, 4], ["braccio_tergilunotto", Vector3.ZERO, 3], ["dado_tergilunotto", Vector3(0, 6, 0), 1], ["cablaggio_portellone", Vector3.ZERO, 9], ["freccia_laterale", Vector3.ZERO, 2], ["lampada_wy5w", Vector3(0, 26.8, 0), 1], ["lampada_py21w", Vector3(0, 50, 0), 2],
			["pannello_portellone", Vector3(270, 1172, 0), 1], ["bottone_portellone", Vector3(18, 16.8, 18), 1], ["cerniera_portellone", Vector3(0, 70, 85.5), 2], ["vite_cerniera_portellone", Vector3(0, 18.5, 0), 1], ["dado_portellone", Vector3(0, 5, 0), 1], ["guarnizione_portellone", Vector3(0, 1268, 0), 1], ["maniglia_portellone", Vector3(0, 410, 0), 3], ["luce_targa", Vector3(16.5, 70.6, 0), 2],
			["lampada_c5w", Vector3(11, 36, 11), 3], ["targa_post", Vector3(0, 360, 0), 0], ["terzo_stop", Vector3(0, 184, 0), 2], ["lampada_w5w", Vector3(0, 26.8, 0), 1], ["lampada_p21w", Vector3(0, 50, 0), 2]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])
	for m in [["cielo_tetto", Vector3.ZERO, 1], ["cintura_ant", Vector3.ZERO, 4], ["guida_sedile", Vector3.ZERO, 1], ["mensola_bagagli", Vector3.ZERO, 1], ["mobiletto", Vector3.ZERO, 1], ["plafoniera_ant", Vector3(0, 96, 0), 2], ["plafoniera_bagagliaio", Vector3(36.2, 0, 0), 2], ["tappeto_pavimento", Vector3(0, 1292, 0), 1], ["pannello_porta_ant", Vector3.ZERO, 1], ["pannello_porta_post", Vector3.ZERO, 1], ["poggiatesta", Vector3.ZERO, 2], ["schienale_post", Vector3.ZERO, 1], ["sedile_ant", Vector3.ZERO, 2], ["sedile_post", Vector3.ZERO, 1], ["vite_cintura", Vector3(0, 32, 0), 1], ["vite_sedile", Vector3(0, 30, 0), 1]]:
		_prova_modelli(Parte.carica(m[0]), m[1], m[2])


## Il testo di ogni ispezione, premendo i pulsanti veri.
func _prova_testi(visore: Node) -> void:
	for caso in [["disco_freno_ant", 0, "11,00 mm", "utilizzabile"], ["disco_freno_ant", 1, "9,00 mm", "entrambi i dischi"],
			["pastiglia_freno_ant", 0, "11,50 mm", "utilizzabile"], ["pastiglia_freno_ant", 1, "3,50 mm", "pianificare"],
			["pastiglia_freno_ant", 2, "1,50 mm", "tutte e 4"], ["pinza_freno_ant", 1, "superficie", "normale"],
			["pistoncino_freno_ant", 1, "bucata", "sostituire"], ["perno_guida_pinza_ant", 1, "non scorre", "Sostituire"],
			["supporto_pinza_ant", 1, "incepparsi", "spazzola"], ["perno_inferiore_pinza_ant", 1, "blocca", "perno nuovo"],
			["vite_supporto_ant", 0, "55 Nm", "manuale"], ["coppiglia_pinza_ant", 0, "riutilizzabile", "sostituirla"],
			["tubo_freno_ant", 1, "Crepe", "entrambi"], ["tubo_freno_ant", 2, "spugnoso", "Non guidare"], ["cerchio_ant", 1, "perde aria", "Smontare"], ["cerchio_ant", 2, "buca", "sostituisce"], ["pneumatico_ant", 1, "1,6", "sostituire"], ["pneumatico_ant", 2, "sgonfia", "bordi"],
			["pneumatico_ant", 3, "gonfia", "centro"], ["bullone_ruota", 0, "Non ingrassare", "libretto"], ["mozzo_ant", 1, "vibra", "oscillazione"], ["cuscinetto_ruota_ant", 1, "Ronza", "sostituisce"], ["cuscinetto_ruota_ant", 2, "Due corone", "Pressare"],
			["montante_ant", 1, "gola", "si sostituisce"], ["anello_cuscinetto_ant", 0, "sensore ABS", "uscire"], ["ammortizzatore_ant", 0, "gas", "Asciutto"],
			["ammortizzatore_ant", 1, "tenuta", "entrambi"], ["ammortizzatore_ant", 2, "rimbalza", "entrambi"], ["bullone_montante_ant", 0, "75 Nm", "manuale"], ["dado_montante_ant", 0, "autobloccante", "a mano"],
			["molla_ant", 0, "compressore", "compressa"], ["molla_ant", 1, "spira bassa", "entrambe"], ["supporto_ammortizzatore_ant", 1, "crepata", "cuscinetto"], ["cuscinetto_ammortizzatore_ant", 1, "scatti", "sterzo duro"],
			["piattello_superiore_ant", 1, "spazzola", "deformato"], ["tampone_ant", 1, "metallo", "cuffia"], ["cuffia_ammortizzatore_ant", 1, "riga lo stelo", "tenuta"], ["dado_stelo_ant", 0, "PERICOLO", "compressore"],
			["dado_duomo_ant", 0, "scocca", "manuale"], ["scodellino_duomo_ant", 0, "acqua", "gamba"], ["duomo_ant", 0, "crepe", "carrozziere"],
			["semiasse_ant", 1, "grasso", "giunto"], ["dado_semiasse_ant", 0, "240 Nm", "manuale"], ["dado_semiasse_ant", 1, "raddrizza", "nuovo"], ["braccio_ant", 1, "gioco", "coppia"], ["bullone_sfera_ant", 0, "32 Nm", "manuale"], ["dado_sfera_ant", 0, "13", "32 Nm"],
			["bullone_braccio_ant", 0, "120 Nm", "posizione di marcia"], ["bullone_braccio_ant_post", 0, "120 Nm", "posizione di marcia"], ["culla_ant", 0, "ipotizzata", "tratto"], ["bielletta_ant", 1, "buche", "coppia"], ["dado_bielletta_ant", 0, "50 Nm", "esagono"],
			["barra_stabilizzatrice_ant", 0, "curva", "Gommini"], ["testina_sterzo_ant", 1, "gioco", "convergenza"], ["dado_testina_ant", 0, "40 Nm", "manuale"], ["tirante_sterzo_ant", 0, "Filetto", "convergenza"], ["sensore_abs_ant", 1, "spia ABS", "cuscinetto"], ["vite_sensore_ant", 0, "Poca coppia", "manuale"],
			["tamburo_post", 0, "180,00 mm", "utilizzabile"], ["tamburo_post", 1, "181,50 mm", "tamburi"], ["ganascia_post", 0, "4,50 mm", "utilizzabile"], ["ganascia_post", 1, "1,20 mm", "tutte e 4"],
			["cilindretto_post", 1, "cuffia", "spurgo"], ["registro_post", 1, "grippato", "pedale"], ["leva_freno_mano_post", 0, "puntone", "ganasce"], ["cavo_freno_mano_post", 0, "strisciano", "scotta"], ["molla_superiore_post", 0, "pistoncini", "snervata"],
			["molla_inferiore_post", 0, "occhiali", "appoggio"], ["fermo_ganascia_post", 0, "quarto", "piatto"], ["piatto_post", 1, "impuntano", "grasso"], ["mozzo_post", 1, "Ronzio", "intero"], ["dado_mozzo_post", 0, "280 Nm", "manuale"],
			["coperchietto_post", 0, "acqua", "nuovo"], ["vite_cilindretto_post", 0, "chiave 10", "manuale"], ["fuso_post", 0, "calore", "assale"],
			["tubo_scarico_centrale", 1, "monossido", "non si viaggia"], ["silenziatore_post", 1, "ruggine", "Si cambia"], ["guarnizione_scarico", 1, "nera", "piani"], ["fascetta_scarico", 1, "seghetto", "si cambia"], ["fascetta_catalizzatore", 1, "soffia", "Si cambia"], ["gommino_scarico", 1, "strappato", "tutti insieme"], ["paracalore_scarico", 1, "vibra", "cavi"], ["staffa_catalizzatore", 1, "collettore", "saldature"], ["vite_staffa_scarico", 0, "Tre M8", "non tira"], ["paracalore_pianale", 1, "rondella", "vibra"],
			["assale_post", 1, "crepa", "non si salda"], ["molla_post", 1, "spira bassa", "entrambe"], ["ammortizzatore_post", 1, "saltella", "entrambi"], ["boccola_assale_post", 1, "coppia", "a terra"], ["staffa_assale_post", 0, "segna", "ruote"],
			["tampone_post", 1, "metallo", "coppia"], ["piattello_molla_post", 0, "scocca", "colpo"], ["vite_ammortizzatore_post", 0, "70 Nm", "manuale"], ["bullone_ammortizzatore_post", 0, "65 Nm", "ruggine"], ["bullone_boccola_post", 0, "auto a terra", "manuale"],
			["dado_assale_post", 0, "Autobloccante", "nuovo"], ["vite_staffa_assale_post", 0, "Tre per lato", "manuale"], ["scocca_post", 0, "ipotizzata", "carrozziere"],
			["scatola_sterzo_ant", 0, "152 mm", "pignone"], ["scatola_sterzo_ant", 1, "gioco", "convergenza"], ["cuffia_sterzo_ant", 1, "sabbia", "snodo"], ["vite_scatola_sterzo", 0, "batte", "manuale"], ["traversa_ant", 0, "ipotizzata", "scatola"],
			["albero_sterzo", 0, "Due giunti", "strappi"], ["bullone_snodo_sterzo", 0, "PERICOLO", "gola"], ["piantone_sterzo", 1, "Spia", "sensore di coppia"], ["volante", 0, "airbag", "batteria"], ["vite_volante", 0, "segna", "manuale"],
			["pedale_freno", 0, "spugnoso", "trafila"], ["servofreno", 1, "duro", "valvola"], ["tubo_depressione", 0, "valvola", "soffia"], ["tubo_depressione", 1, "minimo irregolare", "un pezzo solo"], ["dado_servofreno", 0, "22 Nm", "pedale"], ["pompa_freni", 1, "scende piano", "spurga"], ["dado_pompa_freni", 0, "pompa", "manuale"], ["serbatoio_freni", 1, "perdita", "spurgo"],
			["centralina_abs", 1, "sensore", "senza ABS"], ["tubi_freno", 0, "incrociato", "opposta"], ["tubi_freno", 1, "scoppiare", "spurga"], ["tubo_freno_post", 1, "Crepe", "spurgare"], ["tubo_assale_post", 1, "Ruggine", "spurgo"], ["leva_freno_mano", 0, "scatti", "ganasce"],
			["cavo_freno_mano", 0, "guaina", "sinistro"], ["cavo_freno_mano", 1, "27 mm", "corto"], ["bottiglia_spurgo", 0, "immerso", "vernice"],
			["sfera_scatto", 1, "salta fuori", "tutte e tre"], ["molla_scatto", 1, "leva balla", "pezzo che manca"], ["tappo_scatto", 0, "Frenafiletti", "molla"], ["sensore_velocita", 0, "sensori ABS", "tappo"], ["sensore_velocita", 1, "Olio", "livello"], ["sensore_velocita", 2, "senza ABS", "scatti"], ["anello_semiasse", 0, "scatto", "planetario"], ["anello_semiasse", 1, "sfilarsi", "Si butta"],
			["pedale_frizione", 1, "liscio", "cavo"], ["cavo_frizione", 1, "Fili rotti", "avviso"], ["registro_frizione", 0, "un giro", "pedale sale"], ["leva_cambio", 1, "balla", "mollette"], ["cavo_innesto", 1, "teflon", "non si ingrassa"],
			["cavo_selezione", 1, "sfera", "fascetta"], ["molletta_cavo", 0, "quattro", "guaina"], ["staffa_cavi", 0, "tre guaine", "molletta"], ["rinvio_selezione", 1, "arrugginito", "cavi"], ["vite_staffa_cavi", 0, "30 Nm", "Fiat"],
			["radiatore", 1, "Crosta", "vaschetta"], ["elettroventola", 0, "PERICOLO", "stacca la spina"], ["elettroventola", 1, "resistenza", "fusibile"], ["manicotto_superiore", 1, "scoppiare", "fascette"], ["manicotto_inferiore", 1, "Crepe", "pressione"],
			["tubo_acqua", 1, "sfoglia", "distribuzione"], ["vite_tubo_acqua", 0, "10 Nm", "guarnizione"], ["vite_ventola", 0, "plastica", "a mano"], ["vite_spurgo_radiatore", 0, "bolle", "riscaldamento"], ["gommino_radiatore", 1, "balla", "tutti e quattro"],
			["vaschetta_acqua", 1, "crepa", "testata"], ["tappo_vaschetta", 0, "1,4 bar", "PERICOLO"], ["tappo_vaschetta", 1, "screpolata", "bolle"],
			["fascetta_grande", 0, "bordino", "troppo stretta"], ["fascetta_media", 0, "termostato", "gomma"],
			["serbatoio_benzina", 1, "PERICOLO", "sostituisce"], ["pompa_benzina", 0, "3,5 bar", "galleggiante"], ["pompa_benzina", 1, "fusibile", "riserva"], ["guarnizione_pompa", 1, "gonfiata", "nuova"], ["ghiera_pompa", 0, "1.870.736.000", "scintille"],
			["vite_serbatoio", 0, "30 kg", "35 Nm"], ["bocchettone_benzina", 1, "passante", "pompa"], ["tappo_benzina", 0, "libretto", "carboni"], ["tappo_benzina", 1, "spia motore", "giusto"], ["manicotto_benzina", 1, "pieno", "fascette nuove"],
			["fascetta_benzina", 0, "bordino", "asciutto"], ["tubo_mandata", 0, "PERICOLO", "senza ritorno"], ["tubo_mandata", 1, "Non avviare", "anello"], ["tubo_sfiato_serbatoio", 1, "pistola", "Raddrizzalo"], ["canister", 1, "rabbocchi", "si cambia"],
			["vite_canister", 0, "fango", "grasso"], ["tubo_vapori_serbatoio", 1, "odore", "sole"], ["tubo_vapori_motore", 1, "minimo", "aria"], ["valvola_vapori", 0, "chiusa", "ticchettio"], ["valvola_vapori", 1, "spenta", "pieno"],
			["tubo_vapori_aspirazione", 1, "farfalla", "minimo"], ["interruttore_inerziale", 1, "asciutto", "premilo"],
			["longherone_ant", 0, "colpo", "banco di riscontro"], ["traversa_rinforzo_ant", 1, "acqua", "radiatore"], ["traversa_superiore_ant", 1, "cofano", "serratura"], ["staffa_radiatore", 0, "gola", "ipotesi"],
			["supporto_batteria", 1, "bicarbonato", "cambio"], ["staffa_batteria", 0, "Chiave da 13", "cassa"], ["staffa_batteria", 1, "urto", "poli"], ["pianale", 0, "quattro dadi", "quattro ganci"], ["pianale", 1, "carrozziere", "revisione"],
			["parafango_ant", 0, "8 Nm", "sigillante"], ["parafango_ant", 1, "vernice", "ruggine"], ["ossatura_parafango", 0, "cerniera", "luce"], ["passaruota_ant", 1, "gomma", "faro"], ["cofano_ant", 0, "DUE", "quattro viti"], ["cofano_ant", 1, "scontrino", "parabrezza"],
			["cerniera_cofano", 1, "Sbloccante", "grasso"], ["asta_cofano", 0, "vento", "asola"], ["tampone_cofano", 1, "balla", "Svitalo"], ["serratura_cofano", 0, "sicura", "asole"], ["serratura_cofano", 1, "grasso", "Mai chiudere"],
			["cavo_cofano", 1, "Fili rotti", "SUBITO"], ["griglia_ant", 1, "linguetta", "vibra"], ["paraurti_ant", 0, "sei sotto", "in avanti"], ["paraurti_ant", 1, "salda", "traversa"], ["vite_carrozzeria_m6", 0, "Ventidue", "sbloccante"],
			["vite_cerniera_m8", 0, "Otto", "pennarello"], ["vite_paraurti", 0, "T30", "Nove"], ["vite_autofilettante", 0, "Ventisei", "Poca coppia"], ["fendinebbia", 0, "F15", "F16"], ["fendinebbia", 1, "acqua", "faretto intero"], ["cornice_fendinebbia", 0, "Tre viti", "senza togliere il paraurti"], ["portatarga_ant", 1, "Crepa", "perdersi"], ["targa_ant", 0, "360 x 110", "inventata"], ["targa_ant", 1, "denuncia", "reimmatricolazione"],
			["filtro_aria", 0, "282 x 123", "sigla del motore"], ["filtro_aria", 1, "non si soffia", "fiacco"], ["scatola_filtro", 1, "polvere", "nastro"], ["coperchio_filtro", 1, "linguetta", "indietro"], ["gancio_filtro", 0, "due", "leva"], ["guarnizione_farfalla", 1, "polvere", "minimo"], ["vite_filtro_aria", 0, "Tre", "plastica"], ["manicotto_aria", 1, "calda", "potenza"], ["presa_aria", 0, "guadi", "foglie"], ["tubo_vapori_olio", 1, "paraoli", "condensa"], ["radiatore_riscaldamento", 1, "vetri unti", "tappeto"], ["tubi_riscaldamento", 1, "fare leva", "lungo"], ["riparo_tubi", 0, "tre viti", "radiatore"], ["guarnizione_paratia", 1, "acqua", "nuova"], ["mezza_scatola_dx", 0, "passeggero", "sportelli"], ["mezza_scatola_sx", 0, "guidatore", "plancia"], ["sportello_miscela", 1, "a vuoto", "cavo"], ["sportelli_aria", 0, "appannano", "ricircolo"], ["ventola_abitacolo", 1, "fusibile", "resistenza"], ["resistenza_ventola", 1, "SOLO alla velocità 4", "spina"], ["comandi_riscaldatore", 1, "a vuoto", "cavo"], ["cavi_riscaldatore", 1, "fermaglio", "sportello"], ["vite_riscaldatore", 0, "Dodici", "plastica"], ["manicotto_riscaldamento", 1, "scoppiare", "fascette"], ["manicotto_ritorno", 0, "intasato", "tiepido"], ["manicotto_ritorno", 1, "scarico", "Cambialo"], ["fascetta_riscaldamento", 0, "orecchio", "bordino"], ["vite_spurgo_riscaldamento", 0, "FREDDO", "bolle"], ["vite_spurgo_riscaldamento", 1, "spezza", "pinza"],
			["traversa_plancia", 1, "Ruggine", "perdita"], ["rivestimento_plancia", 1, "Crepa", "vite"], ["bocchetta_plancia", 1, "difetto tipico", "bocchetta"], ["cassetto_plancia", 1, "maniglia", "gancio"], ["dado_piantone", 0, "Due", "sterzo"], ["vite_plancia", 0, "Otto", "contale"],
			["paratia", 0, "gommino", "benzina"], ["paratia", 1, "tappeti", "carrozziere"], ["tunnel_pianale", 0, "irrigidisce", "scarico"], ["sottoporta", 0, "scolo", "libretto"], ["sottoporta", 1, "revisione", "carrozziere"], ["fiancata", 1, "arco", "salda"], ["tetto", 1, "centine", "cielo"],
			["passaruota_post", 0, "fanale", "bagagliaio"], ["pannello_coda", 1, "acqua", "salda"], ["porta_ant", 0, "due", "cerniere"], ["porta_ant", 1, "scolo", "Aprili"], ["porta_post", 0, "sicura", "bambini"], ["vetro_porta_ant", 0, "arco", "gomma"], ["pannello_porta_ant", 0, "viti", "telo"],
			["cerniera_porta", 0, "32 Nm", "grasso"], ["cerniera_porta", 1, "scende", "serratura"], ["specchio_est", 1, "vetro", "codice"], ["lunotto", 1, "tester", "vernice conduttiva"], ["parabrezza", 0, "Incollato", "colla"], ["parabrezza", 1, "si cambia", "resina"], ["griglia_parabrezza", 0, "foglie", "tergicristallo"],
			["paraurti_post", 0, "Tre viti per lato", "vano ruota"], ["vite_cerniera_porta", 0, "Ventiquattro", "Segna"], ["vite_paraurti_post", 0, "Sei", "ipotesi"], ["serratura_porta", 0, "forchetta", "body computer"], ["serratura_porta", 1, "a vuoto", "PTFE"], ["scontrino_porta", 1, "scende", "cerniere"], ["alzacristallo_ant", 1, "TIENI", "corsoio"], ["alzacristallo_post", 0, "perno", "manovella"], ["maniglia_interna", 1, "perno", "vetro"], ["manovella_vetro", 0, "straccio", "vetro chiuso"], ["cablaggio_porta_ant", 1, "soffietto", "saldato"], ["dado_alzacristallo", 0, "Sedici", "si allinea"], ["vite_scontrino", 0, "24 Nm", "Dodici"], ["vite_serratura_porta", 0, "Dodici", "frenafiletti"], ["serratura_portellone", 0, "N57", "I33"], ["serratura_portellone", 1, "12 volt", "sedili"], ["scontrino_portellone", 0, "8 Nm", "asole"], ["molla_gas_portellone", 0, "280 N", "fermagli"], ["molla_gas_portellone", 1, "in coppia", "PERICOLO"], ["perno_molla_gas", 1, "Sfera", "cade"],
			["motorino_tergilunotto", 0, "fine corsa", "retromarcia"], ["motorino_tergilunotto", 1, "F52", "gommino"], ["braccio_tergilunotto", 1, "millerighe", "asciutto"], ["cablaggio_portellone", 1, "soffietto", "Si salda"], ["vite_portellone", 0, "Venti", "dadi saldati"], ["pannello_portellone", 1, "bottone", "sospensione"], ["bottone_portellone", 0, "Otto", "scorta"], ["cerniera_portellone", 0, "30 Nm", "asole"], ["cerniera_portellone", 1, "lasco", "In due"], ["vite_cerniera_portellone", 0, "30 Nm", "cielo"], ["dado_portellone", 0, "8 Nm", "contorno"], ["guarnizione_portellone", 0, "scontrino", "senza tirarla"], ["guarnizione_portellone", 1, "scarico", "foglio"], ["maniglia_portellone", 0, "I33", "sbloccato"], ["maniglia_portellone", 1, "spina", "ossida"], ["luce_targa", 1, "verdi", "guarnizione"], ["lampada_c5w", 0, "siluro", "cacciavite"], ["targa_post", 0, "inventata", "denuncia"], ["terzo_stop", 0, "E6", "da confermare"], ["terzo_stop", 1, "bianca", "retromarcia"], ["lampada_w5w", 0, "WY5W", "lente"], ["lampada_p21w", 0, "retronebbia", "PY21W"], ["vite_scontrino_portellone", 0, "8 Nm", "contorno"], ["freccia_laterale", 0, "F20", "WY5W"], ["lampada_py21w", 0, "baionetta", "sfalsati"], ["lampada_wy5w", 1, "vietata", "arancione"], ["interruttore_alzacristallo", 1, "Scambia", "contatto"], ["pulsantiera_plancia", 0, "T14", "posizione"], ["sedile_ant", 0, "dieci minuti", "airbag"], ["guida_sedile", 1, "non si guida", "leva"], ["cintura_ant", 0, "PERICOLO", "pretensionatore"], ["cintura_ant", 1, "urto", "intera"],
			["sedile_post", 0, "pompa", "Si alza"], ["mobiletto", 0, "cavi", "cambio"], ["cielo_tetto", 1, "spugna", "pannello"], ["plafoniera_ant", 0, "3 minuti", "al centro"], ["plafoniera_ant", 1, "tutte e tre", "batteria"], ["plafoniera_bagagliaio", 0, "W5W", "da confermare"], ["plafoniera_bagagliaio", 1, "umidità", "guarnizione"], ["tappeto_pavimento", 0, "soglie", "fili"], ["tappeto_pavimento", 1, "dolce", "pianale"], ["vite_sedile", 0, "Dodici", "sicurezza"], ["vite_cintura", 0, "pollici", "rovina il dado"],
			["vite_scocca_m6", 0, "Due", "dado saldato"], ["vite_scocca_m8", 0, "Sette", "fascia"], ["vite_scocca_m10", 0, "Quattro", "puntoni"],
			["vite_spina_disco_ant", 0, "guida", "allineati"], ["vite_disco_ant", 0, "bulloni", "Poca coppia"], ["raccordo_tubo_freno_ant", 1, "chiave per raccordi", "Sbloccante"]]:
		_premi_vista(visore, caso[0])
		visore.get_node("%Varianti").get_child(caso[1]).pressed.emit()
		visore.get_node("%Azione").pressed.emit()
		verifica(caso[2] in visore.esito.text and caso[3] in visore.esito.text, "pulsanti: %s, stato %d" % [caso[0], caso[1]])


## Ogni vista di tutta l'auto, un pulsante alla volta come fa l'utente.
func _prova_viste(visore: Node) -> void:
	_premi_vista(visore, "montati")
	# Ordine reale: ogni pezzo si toglie solo dopo quelli che lo bloccano, e si rimonta al contrario.
	verifica(is_equal_approx(visore.contenuto.a_terra, 1.0) and "Auto a terra" in visore.esito.text, "si comincia con l'auto a terra")
	var ordine := ["dado_semiasse_allentato", "a_terra", "bulloni_tolti", "ruota_tolta", "coppiglia_tolta", "perno_tolto", "apertura", "tubo_sganciato", "guida_tolta", "pinza_tolta", "scostamento", "viti_tolte", "supporto_tolto", "viti_disco_tolte", "disco_tolto",
			"sensore_tolto", "bielletta_tolta", "bulloni_montante_tolti", "dado_duomo_tolto", "ammortizzatore_tolto", "testina_tolta", "dado_semiasse_tolto", "bullone_sfera_tolto", "montante_tolto", "bulloni_braccio_tolti", "braccio_tolto"]
	verifica(visore.PASSI.size() == ordine.size() * 2, "ogni passo ha il suo contrario")
	for giro in [[ordine, 1.0], [ordine.duplicate(), 0.0]]:
		if giro[1] == 0.0:
			giro[0].reverse()
		for proprieta in giro[0]:
			visore.get_node("%Azione").pressed.emit()
			await create_timer(1.1).timeout
			var atteso: float = 1.0 - giro[1] if proprieta == "a_terra" else giro[1]
			verifica(is_equal_approx(visore.contenuto.get(proprieta), atteso), "sequenza: %s = %s" % [proprieta, atteso])
	verifica("Auto a terra" in visore.esito.text and visore.contenuto.ruota.visible and visore.contenuto.corpo.visible, "sequenza: a fine giro la ruota e' di nuovo montata e a terra")
	verifica(absf(visore.perno.position.y) < 0.001, "la camera torna all'altezza iniziale")
	verifica(is_equal_approx(visore.distanza, 0.76 * visore.LONTANO), "la camera torna alla distanza iniziale")
	for i in 4:
		visore.get_node("%Azione").pressed.emit()
		await create_timer(1.1).timeout
	verifica("2,4 mm" in visore.esito.text and not visore.contenuto.ruota.visible, "tolta la ruota mostra la sporgenza del pistoncino")

	# Viste di tutta l'auto: ogni passo porta la sua proprieta' al valore giusto e la camera torna indietro.
	for v in ["sterzo", "impianto_freni", "comandi", "alimentazione", "scarico", "scocca", "cellula", "porte", "interni", "tergi", "carrozzeria", "aria", "plancia", "raffreddamento"]:
		_premi_vista(visore, v)
		verifica(not visore.lati.visible and visore.cursore.visible == (v in ["sterzo", "raffreddamento", "alimentazione", "aria"]), v + ": nessun lato da scegliere")
		for p in visore._passi():
			visore.get_node("%Azione").pressed.emit()
			await create_timer(1.1).timeout
			verifica(is_equal_approx(visore.contenuto.get(p[1]), 0.0 if p[1] == "spurgo" and p[2] == 5.0 else p[2]), "%s: %s = %s" % [v, p[1], p[2]])
		verifica(visore.passo == 0 and visore.perno.position.length() < 0.001 and is_equal_approx(visore.distanza, visore.PEZZI[v][1]), v + ": a fine giro la camera e' tornata")
	visore.cursore.value = 100.0
	verifica(visore.contenuto.ventola == 1 and "prima velocità" in visore.esito.text, "cursore a 100 gradi: ventola alla prima velocita'")
	visore.cursore.value = 110.0
	verifica("bollire" in visore.esito.text, "cursore a 110 gradi: avviso")
	_premi_vista(visore, "alimentazione")
	verifica(is_equal_approx(visore.cursore.value, 20.0) and visore.cursore.max_value == 35.0, "benzina: il cursore parte da 20 litri")
	visore.cursore.value = 4.0
	verifica("riserva" in visore.esito.text and is_equal_approx(visore.contenuto.litri, 4.0), "cursore a 4 litri: spia della riserva")
	visore.cursore.value = 35.0
	verifica("primo scatto" in visore.esito.text and not "riserva" in visore.esito.text, "cursore a 35 litri: pieno")
	_premi_vista(visore, "sterzo")
	visore.cursore.value = 1.0
	verifica(is_equal_approx(visore.contenuto.volante_giro, -1.0) and "76 mm" in visore.esito.text, "cursore a destra: volante a destra, 76 mm")

	# Codici del ricambio: ogni lato ha i suoi.
	for lato in [[false, "77364842"], [true, "77364841"]]:
		visore.scegli_lato(lato[0])
		_premi_vista(visore, "pinza_freno_ant")
		verifica(lato[1] in visore.get_node("%Info").text and visore.lati.visible, "pinza %s: codice %s" % ["sinistra" if lato[0] else "destra", lato[1]])
		verifica(signf(visore.contenuto.global_basis.determinant()) == (-1.0 if lato[0] else 1.0), "  modello %s" % ("specchiato" if lato[0] else "diritto"))
	_premi_vista(visore, "disco_freno_ant")
	verifica(not visore.lati.visible and visore.contenuto.global_basis.determinant() > 0, "il disco e' uguale sui due lati: niente scelta")
	_premi_vista(visore, "montati")
	verifica(visore.contenuto.global_basis.determinant() < 0 and visore.contenuto.mano == -1.0, "montati: gruppo sinistro")
	visore.scegli_lato(false)

	_premi_vista(visore, "banco")
	verifica("PERICOLO" in visore.esito.text and "N, come" in visore.esito.text, "banco: il primo passo avverte del pericolo")
	var banco := ["compressa", "dado_tolto", "testa_tolta", "tampone_tolto", "rilasciata", "molla_tolta"]
	for giro in [[banco, 1.0], [banco.duplicate(), 0.0]]:
		if giro[1] == 0.0:
			giro[0].reverse()
		for proprieta in giro[0]:
			visore.get_node("%Azione").pressed.emit()
			await create_timer(1.1).timeout
			verifica(is_equal_approx(visore.contenuto.get(proprieta), giro[1]), "banco: %s = %s" % [proprieta, giro[1]])
	_premi_vista(visore, "posteriore")
	verifica("cunei" in visore.esito.text and "cavalletti" in visore.esito.text, "dietro: prima di tutto l'auto e' messa in sicurezza")
	var dietro := ["freno_a_mano_rilasciato", "bulloni_tolti", "ruota_tolta", "viti_tamburo_tolte", "tamburo_tolto", "coperchietto_tolto", "dado_tolto", "mozzo_tolto", "molla_bassa_tolta", "fermi_tolti", "cavo_staccato", "ganasce_tolte",
			"ganasce_separate", "cilindretto_tolto"]
	verifica(visore.PASSI_POSTERIORE.size() == dietro.size() * 2, "dietro: ogni passo ha il suo contrario")
	for giro in [[dietro, 1.0], [dietro.duplicate(), 0.0]]:
		if giro[1] == 0.0:
			giro[0].reverse()
		for proprieta in giro[0]:
			visore.get_node("%Azione").pressed.emit()
			await create_timer(1.1).timeout
			verifica(is_equal_approx(visore.contenuto.get(proprieta), giro[1]), "dietro: %s = %s" % [proprieta, giro[1]])
	verifica(is_equal_approx(visore.distanza, 0.62 * visore.LONTANO) and absf(visore.perno.position.y) < 0.001, "dietro: la camera torna dov'era")
	_premi_vista(visore, "sospensione_post")
	verifica("N, come 1" in visore.esito.text, "assale: a terra mostra la spinta della molla")
	var assale := ["a_terra", "bulloni_tolti", "ruota_tolta", "vite_alta_tolta", "bullone_basso_tolto", "ammortizzatore_tolto", "assale_abbassato", "molla_tolta", "tampone_tolto", "staffa_svitata", "assale_calato", "staffa_tolta"]
	verifica(visore.PASSI_ASSALE.size() == assale.size() * 2, "assale: ogni passo ha il suo contrario")
	for giro in [[assale, 1.0], [assale.duplicate(), 0.0]]:
		if giro[1] == 0.0:
			giro[0].reverse()
		for proprieta in giro[0]:
			if proprieta == "vite_alta_tolta" and giro[1] == 1.0:
				verifica("cric sotto l'assale" in visore.esito.text, "assale: prima di svitare avverte di sostenerlo")
			visore.get_node("%Azione").pressed.emit()
			await create_timer(1.1).timeout
			var atteso: float = 1.0 - giro[1] if proprieta == "a_terra" else giro[1]
			verifica(is_equal_approx(visore.contenuto.get(proprieta), atteso), "assale: %s = %s" % [proprieta, atteso])
	verifica(is_equal_approx(visore.distanza, 0.95 * visore.LONTANO_ASSALE), "assale: la camera torna dov'era")
	await _prova_pannello(visore)
	var visti := {}
	for g in visore.GRUPPI:
		for id in visore.GRUPPI[g]:
			visti[id] = visti.get(id, 0) + 1
	verifica(visti.size() == visore.PEZZI.size() and visti.values().all(func(n): return n == 1), "ogni vista sta in un solo gruppo di pulsanti")


## Banco da lavoro: ogni pezzo singolo appoggia sul piano, quelli grandi e i gruppi restano sul pavimento.
func _prova_sul_banco(v: Node) -> void:
	v.officina.leggera = false
	for id in ["pinza_freno_ant", "bullone_ruota", "disco_freno_ant", "testata", "supporto_pinza_ant"]:
		v.apri(id)
		v.mostra(v._varianti().keys()[0] if v.has_method("_varianti") else v.parte.dati.varianti.keys()[0])
		var basso := INF
		for m: MeshInstance3D in v.contenuto.find_children("*", "MeshInstance3D", true, false) + ([v.contenuto] if v.contenuto is MeshInstance3D else []):
			for s in m.mesh.get_surface_count():
				for p: Vector3 in m.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
					basso = minf(basso, (m.global_transform * p).y)
		verifica(v.officina.banco.visible, "%s sta sul banco" % id)
		verifica(absf(basso - v.officina.banco.global_position.y) < 0.0002, "%s tocca il piano: %.2f mm" % [id, (basso - v.officina.banco.global_position.y) * 1000.0])
		verifica(absf(v.officina.pavimento.position.y - v.officina.banco.position.y + Banco.ALTO) < 0.001, "%s: il pavimento sta sotto il banco" % id)
	v.apri("fiancata")
	v.mostra(v.parte.dati.varianti.keys()[0])
	verifica(not v.officina.banco.visible, "una fiancata non sta sul banco")
	v._premi("montati") if v.has_method("_premi") else v.apri("montati")
	verifica(not v.officina.banco.visible and v.camera.attributes == null, "ruota montata: niente banco, niente sfocatura")
