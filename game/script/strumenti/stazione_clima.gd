class_name StazioneClima
extends HBoxContainer
## La stazione di ricarica in mano: a sinistra il pannello vero, coi manometri che si muovono; a destra i comandi e che cosa e' successo. La logica e' in RicaricaClima.

signal cambiata

const DURA := 0.9          ## Secondi che ci mettono le lancette.

static var _dati := {}

var diagnosi: DiagnosiAuto
var lavoro := RicaricaClima.new()
var dose := 500.0
var fatti := {}             ## Comandi andati a buon fine.
var da_riparazione := false
var quadro := QuadroStazione.new()
var _vista := SubViewport.new()
var _figura := TextureRect.new()
var _comandi := VBoxContainer.new()
var _dico: Label
var _da := {}
var _a := {}
var _tempo := 1.0
var _scorri := ScrollContainer.new()


func _init(di: DiagnosiAuto) -> void:
	diagnosi = di
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 10)
	_vista.own_world_3d = true
	_vista.msaa_3d = Viewport.MSAA_4X
	_vista.render_target_update_mode = SubViewport.UPDATE_ONCE
	_vista.size = Vector2i(900, 700)
	add_child(_vista)
	_scena()
	_figura.texture = _vista.get_texture()
	_figura.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_figura.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_figura.clip_contents = true
	_figura.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_figura.size_flags_stretch_ratio = 1.15
	_figura.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_figura.resized.connect(_misura)
	add_child(_figura)
	_scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scorri.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(_scorri)
	_comandi.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_comandi.add_theme_constant_override("separation", 7)
	_scorri.add_child(_comandi)


func _scena() -> void:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/clima.json"))
	var amb := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("10151c")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.86, 0.90, 1.0)
	e.ambient_light_energy = 0.75
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.sky = Sky.new()
	var volta := ProceduralSkyMaterial.new()
	volta.sky_top_color = Color(0.70, 0.73, 0.78)
	volta.sky_horizon_color = Color(0.28, 0.29, 0.31)
	volta.ground_bottom_color = Color(0.10, 0.10, 0.11)
	volta.ground_horizon_color = Color(0.22, 0.22, 0.23)
	e.sky.sky_material = volta
	e.sky.radiance_size = Sky.RADIANCE_SIZE_64
	amb.environment = e
	_vista.add_child(amb)
	var stazione := Node3D.new()
	_vista.add_child(stazione)
	var parti := Parte.separa(Parte.carica("stazione_clima").modello("pronta"))
	var nodi := {}
	for m: String in parti:
		stazione.add_child(parti[m])
		if m.begins_with("lancetta_"):
			nodi[m.trim_prefix("lancetta_")] = parti[m]
	LibreriaMateriali.vesti(stazione, false, false)
	var q: Dictionary = _dati.moti.quadranti
	quadro.prepara(q, nodi)
	stazione.add_child(quadro)
	var su := Vector3(q.su[0], q.su[1], q.su[2])
	var fuori := Vector3(q.fuori[0], q.fuori[1], q.fuori[2])
	var centro := (Vector3(q.alta.p[0], q.alta.p[1], q.alta.p[2]) + Vector3(q.vuoto.p[0], q.vuoto.p[1], q.vuoto.p[2])) / 2000.0
	var base := Basis(su.cross(fuori), su, fuori)
	var c := Camera3D.new()
	c.fov = 30.0
	c.near = 0.05
	c.transform = Transform3D(base, centro + fuori * 0.86 - su * 0.006)
	_vista.add_child(c)
	for x: Array in [[Vector3(-0.8, 0.7, 0), 1.5], [Vector3(-0.5, -0.8, 0), 0.8]]:
		var l := DirectionalLight3D.new()
		l.basis = base * Basis.from_euler(x[0])
		l.light_energy = x[1]
		_vista.add_child(l)


func _misura() -> void:
	if _figura.size.x < 40.0:
		return
	var fitto := clampf(get_viewport_transform().get_scale().x if is_inside_tree() else 1.0, 1.0, 2.0)
	_vista.size = Vector2i(_figura.size * fitto)
	_ridisegna()


func _ridisegna() -> void:
	_vista.render_target_update_mode = SubViewport.UPDATE_ONCE


func _process(delta: float) -> void:
	if _tempo >= 1.0:
		return
	_tempo = minf(_tempo + delta / DURA, 1.0)
	var k := smoothstep(0.0, 1.0, _tempo)
	var ora := {}
	for n: String in _a:
		ora[n] = lerpf(_da[n], _a[n], k)
	quadro.mostra(ora)
	_ridisegna()


## Un'auto nuova sul ponte.
func nuovo() -> void:
	lavoro = RicaricaClima.da_paziente(diagnosi.paziente)
	fatti = {}
	da_riparazione = false
	dose = 500.0
	aggiorna()


## Il pezzo e' stato cambiato: circuito richiuso e vuoto, tocca alla stazione.
func dopo_riparazione(pezzo: String) -> void:
	lavoro = RicaricaClima.dopo_riparazione(pezzo)
	fatti = {}
	da_riparazione = true
	dose = 500.0
	aggiorna()


## Ogni comando passa di qui: conta i minuti, segna gli errori, muove le lancette.
func fai(cosa: String, valore := 0.0) -> String:
	var prima := lavoro.minuti
	var t := ""
	match cosa:
		"attacca": t = lavoro.attacca()
		"accendi": t = lavoro.accendi()
		"recupera": t = lavoro.recupera()
		"pompa": t = lavoro.pompa()
		"tenuta": t = lavoro.tenuta()
		"olio": t = lavoro.metti_olio(valore)
		"tracciante": t = lavoro.metti_tracciante()
		"carica": t = lavoro.carica(dose)
	if not t in lavoro.errori:
		fatti[cosa] = true
	diagnosi.minuti += roundi(lavoro.minuti) - roundi(prima)
	if cosa in ["recupera", "tenuta", "accendi"] and lavoro.minuti > prima:
		diagnosi.annota({"recupera": "Stazione: gas recuperato", "tenuta": "Stazione: prova di tenuta", "accendi": "Stazione: manometri"}[cosa], t)
	if lavoro.finita:
		diagnosi.gas_a_posto()
	diagnosi._scrivi_conto()
	aggiorna()
	cambiata.emit()
	return t


func aggiorna() -> void:
	for n in _comandi.get_children():
		_comandi.remove_child(n)
		n.queue_free()
	_da = quadro.valori.duplicate()
	_a = lavoro.letture()
	_tempo = 0.0
	quadro.scrivi(_schermo())
	var r := PanelContainer.new()
	r.add_theme_stylebox_override("panel", DiagnosiAuto._stile(DiagnosiAuto.RIQUADRO, 10, 6))
	_dico = DiagnosiAuto._testo(lavoro.detto, 17, DiagnosiAuto.ROSSO if lavoro.errori and lavoro.errori[-1] == lavoro.detto else DiagnosiAuto.BUONO if lavoro.finita else DiagnosiAuto.PIENO)
	r.add_child(_dico)
	_comandi.add_child(r)
	_riga([["Stacca" if lavoro.attaccata else "Attacca", "attacca", lavoro.attaccata], ["Spegni" if lavoro.acceso else "Accendi il clima", "accendi", lavoro.acceso]])
	_riga([["Recupera", "recupera", false]])
	_riga([["Vuoto, 15 minuti", "pompa", false], ["Tenuta, 10 minuti", "tenuta", false]])
	var f := HFlowContainer.new()
	_comandi.add_child(f)
	f.add_child(DiagnosiAuto._cella("Olio %d cm³" % roundi(lavoro.olio), 16))
	for v: float in [-5.0, 5.0, 20.0]:
		_bottone(f, "%+d" % int(v), "olio", v)
	_bottone(f, "Tracciante", "tracciante", 0.0, lavoro.tracciante)
	var g := HFlowContainer.new()
	_comandi.add_child(g)
	for v: float in [-50.0, 50.0]:
		var b := DiagnosiAuto._bottone("%+d" % int(v), func() -> void:
			dose = clampf(dose + v, 100.0, 1000.0)
			aggiorna(), 42)
		b.custom_minimum_size.x = 56
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		g.add_child(b)
	_bottone(g, "Carica %d g" % roundi(dose), "carica")
	if lavoro.errori:
		_comandi.add_child(DiagnosiAuto._testo("Sbagli da ricordare: %d" % lavoro.errori.size(), 14, DiagnosiAuto.TENUE))
		for e in lavoro.errori:
			_comandi.add_child(DiagnosiAuto._testo("· " + e, 14, DiagnosiAuto.TENUE))


func _schermo() -> String:
	if not lavoro.attaccata:
		return "R134a\nPRONTA"
	if lavoro.vuota_di_gas():
		return "VUOTO\n%d mbar\n%d min" % [roundi(lavoro.mbar), roundi(lavoro.minuti_vuoto)] if lavoro.minuti_vuoto > 0.0 else "RECUPERATO\n%d g" % roundi(lavoro.preso) if lavoro.preso > 0.0 else "CIRCUITO\nVUOTO"
	var l := lavoro.letture()
	return "%sA %s bar\nB %s bar" % ["CARICA %d g\n" % roundi(lavoro.caricati) if lavoro.caricati > 0.0 else "", Paziente.virgola(l.alta), Paziente.virgola(l.bassa)]


func _riga(x: Array) -> void:
	var f := HBoxContainer.new()
	_comandi.add_child(f)
	for b: Array in x:
		_bottone(f, b[0], b[1], 0.0, b[2]).size_flags_horizontal = Control.SIZE_EXPAND_FILL


func _bottone(dove: Container, t: String, cosa: String, valore := 0.0, si := false) -> Button:
	var b := DiagnosiAuto._bottone(t, fai.bind(cosa, valore), 42)
	b.add_theme_font_size_override("font_size", 16)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.custom_minimum_size.x = 56
	b.set_meta("cosa", cosa)
	if si:
		b.modulate = DiagnosiAuto.BUONO
	dove.add_child(b)
	return b
