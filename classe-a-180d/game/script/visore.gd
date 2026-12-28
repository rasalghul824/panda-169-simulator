extends Node3D
## Banco di prova: osserva i pezzi, cambia stato, misurali e montali insieme. Che cosa si apre lo dice Catalogo: qui non ci sono nomi di pezzi.

const COLORI := [Color("6fcf97"), Color("f2c94c"), Color("ff7b72")]
const PEZZI := Catalogo.PEZZI
const GRUPPI := Catalogo.GRUPPI
const AUTO := Catalogo.VISTE

var vista := ""
var parte: Parte
var variante := ""
var contenuto: Node3D
var rotazione := Vector2.ZERO
var distanza := 0.44
var passo := 0
var gruppi: GridContainer
var lati: HBoxContainer
var cursore: HSlider  ## Quello che la vista fa scorrere: giri, temperatura, litri...
var menu: VBoxContainer  ## Scelta del pezzo: aperta copre il resto, cosi' il testo ha sempre posto.
var resto: VBoxContainer
var _attesa_fps := 0.0
var _dove_diagnosi := DiagnosiAuto.TUTTI  ## Gruppo scelto nella diagnosi: resta passando da un pezzo all'altro.
var fotogrammi := 16  ## Quanti ne somma una foto. Le prove veloci ne usano meno.
var scegli: Button
var grafica: Button
var officina: Officina  ## Ambiente realistico: solo per i pezzi in LibreriaMateriali.
var _ambiente_grigio: Environment
var sinistra := false  ## Mostra il lato sinistro: stesso gruppo, specchiato.
var lavoro: Lavoro  ## I passi fatti con gli attrezzi, vite per vite.
var attrezzi: Button
var _in_pianta := 0.0  ## m: mezzo ingombro in pianta del pezzo singolo.
var _mezza_altezza := 0.0  ## m: del pezzo singolo mostrato, perche' una fiancata non entri nel pavimento.
var gioco: Gioco  ## Lavori su commissione. Senza, il visore e' l'officina libera di sempre.
var _tira := false  ## Il dito sta tirando la leva: la camera non si muove.
var _premuto := Vector2.INF  ## Dove e' cominciato il tocco: se non si sposta e' un tocco, non un trascinamento.

@onready var perno: Node3D = $Perno
@onready var camera: Camera3D = $Perno/Camera
@onready var esito: Label = %Esito


func _ready() -> void:
	officina = Officina.new()
	add_child(officina)
	_ambiente_grigio = $Ambiente.environment
	_prepara_pannello()
	gruppi = GridContainer.new()
	gruppi.columns = 4
	gruppi.add_theme_constant_override("h_separation", 2)
	gruppi.add_theme_constant_override("v_separation", 2)
	menu.add_child(gruppi)
	menu.move_child(gruppi, 0)
	for g in GRUPPI:
		var b := _pulsante(g)
		b.add_theme_font_size_override("font_size", 13)
		b.set_meta("gruppo", g)
		b.pressed.connect(_mostra_gruppo.bind(g))
		gruppi.add_child(b)
	for id in PEZZI:
		var b := _pulsante(PEZZI[id][0])
		b.custom_minimum_size.x = 80
		b.add_theme_font_size_override("font_size", 13)
		b.set_meta("vista", id)
		b.pressed.connect(apri.bind(id))
		b.pressed.connect(_apri_menu.bind(false))
		%Viste.add_child(b)
	lati = HBoxContainer.new()
	%Titolo.get_parent().add_child(lati)
	%Titolo.get_parent().move_child(lati, %Titolo.get_index())
	for s in [["Lato destro", false], ["Lato sinistro", true]]:
		var b := _pulsante(s[0])
		b.set_meta("sinistra", s[1])
		b.pressed.connect(scegli_lato.bind(s[1]))
		lati.add_child(b)
	cursore = HSlider.new()
	cursore.step = 0.005
	cursore.custom_minimum_size.y = 28
	cursore.value_changed.connect(_muovi_cursore)
	%Azione.get_parent().add_child(cursore)
	%Azione.get_parent().move_child(cursore, %Azione.get_index())
	%Azione.pressed.connect(_azione)
	lavoro = Lavoro.new()
	lavoro.visore = self
	lavoro.finito_passo.connect(_mostra_passo)
	add_child(lavoro)
	apri(Catalogo.PRIMO)
	_foto_da_riga_di_comando()


## Divide il pannello in due: la scelta del pezzo e il pezzo scelto. Se ne vede uno alla volta.
func _prepara_pannello() -> void:
	var colonna := %Titolo.get_parent()
	var testa := HBoxContainer.new()
	menu = VBoxContainer.new()
	resto = VBoxContainer.new()
	resto.add_theme_constant_override("separation", 6)
	for n in [testa, menu, resto]:
		colonna.add_child(n)  # prima nell'albero: reparent tiene il proprietario, e con lui i nomi %
	for n in [%Titolo, %Info, %Varianti, %Azione, %Esito]:
		n.reparent(resto, false)
	%Viste.reparent(menu, false)
	scegli = _pulsante("Cambia pezzo")
	scegli.toggled.connect(_apri_menu)
	grafica = _pulsante("")
	grafica.tooltip_text = "Tocca per cambiare: grafica alta o leggera"
	grafica.toggled.connect(_scegli_grafica)
	attrezzi = _pulsante("Lavora")
	attrezzi.tooltip_text = "Fai i passi con gli attrezzi, una vite alla volta"
	attrezzi.toggled.connect(_lavora)
	testa.add_child(scegli)
	testa.add_child(attrezzi)
	testa.add_child(grafica)
	grafica.set_pressed_no_signal(Officina.scelta_salvata())
	officina.leggera = grafica.button_pressed
	_scrivi_grafica()
	_apri_menu(false)


func _apri_menu(aperto: bool) -> void:
	menu.visible = aperto
	resto.visible = not aperto
	scegli.set_pressed_no_signal(aperto)


func _scrivi_grafica() -> void:
	grafica.text = "%s  %d fps" % ["Leggera" if grafica.button_pressed else "Alta", Engine.get_frames_per_second()]


func _scegli_grafica(leggera: bool) -> void:
	_scrivi_grafica()
	officina.leggera = leggera
	officina.salva()
	_ambienta()


## Vero se la vista ha gia' i materiali realistici.
func _realistica() -> bool:
	return LibreriaMateriali.conosce(vista)


## Sceglie ambiente e materiali. Chi non e' in LibreriaMateriali resta con la luce semplice.
func _ambienta() -> void:
	var si := _realistica()
	officina.visible = si
	$Luce.visible = not si
	$LuceBassa.visible = not si
	$Ambiente.environment = officina.ambiente if si else _ambiente_grigio
	if si:
		officina.applica(get_viewport(), officina.leggera)
		LibreriaMateriali.vesti(contenuto, officina.leggera, vista in LibreriaMateriali.VISTE and variante == "usurati")
		if contenuto is Cassetta:
			contenuto.rivesti(officina.leggera, variante == "usurati")
		if contenuto.has_method("rivestito"):
			contenuto.rivestito()
		officina.allarga(AUTO[vista][2] if vista in AUTO else clampf(PEZZI[vista][1] / 1.25, 1.0, 2.6))
		officina.specchia(0.0 if vista in Catalogo.VERNICIATE or parte and parte.dati.gruppo in Catalogo.VERNICIATE else 1.0)
		officina.posa(_suolo())
		officina.sul_banco(-_mezza_altezza, _in_pianta if parte and _in_pianta < Banco.MASSIMO / 2.0 else 0.0)
		for n: MeshInstance3D in contenuto.find_children("Terra", "MeshInstance3D", true, false):
			n.layers = 0  # al suo posto c'e' il pavimento dell'officina
	else:
		officina.spegni(get_viewport())


## Altezza del pavimento. Le viste dicono la loro con `suolo()`, in metri lungo il basso della vista.
func _suolo() -> float:
	if contenuto is Cassetta:
		return contenuto.centro.x
	if contenuto.has_method("suolo"):
		return (contenuto.transform * Vector3(contenuto.suolo(), 0, 0)).y
	if officina.banco.visible:
		return -_mezza_altezza - Banco.ALTO
	return minf(-0.6, -_mezza_altezza - 0.05)


func _process(delta: float) -> void:
	_attesa_fps -= delta
	if _attesa_fps < 0.0:
		_attesa_fps = 0.5
		_scrivi_grafica()
	if officina.visible:
		officina.posa(_suolo())
		# L'ombra di contatto sotto la gomma: [punto, quanto] in metri, coordinate della vista.
		var gomma: Array = contenuto.impronta() if contenuto.has_method("impronta") else []
		officina.appoggia(contenuto.transform * gomma[0] if gomma else Vector3.ZERO, gomma[1] if gomma else 0.0)


func scegli_lato(s: bool) -> void:
	sinistra = s
	var prima := variante
	apri(vista)
	mostra(prima)


func _mostra_gruppo(g: String) -> void:
	%Viste.columns = 4
	for b in gruppi.get_children():
		b.button_pressed = b.get_meta("gruppo") == g
	for b in %Viste.get_children():
		b.visible = b.get_meta("vista") in GRUPPI[g]


## I passi da fare nelle viste con piu' pezzi; vuoto per i pezzi singoli.
func _passi() -> Array:
	if gioco and gioco.passi():
		return gioco.passi()
	if not vista in AUTO:
		return []
	return contenuto.passi if contenuto and (contenuto is SchemaElettrico or contenuto is DiagnosiAuto) else Catalogo.passi(vista)


## Si puo' lavorare nelle viste coi passi di smontaggio: non nei fogli.
func _lavorabile() -> bool:
	return not _passi().is_empty() and not vista in Catalogo.FOGLI


func _lavora(si: bool) -> void:
	lavoro.accendi(si)
	mostra(variante)  # si ricomincia dal primo passo, con le viti al loro posto


var _volo: Tween  ## Il movimento di camera in corso: uno solo alla volta, l'ultimo vince.


func _nuovo_volo() -> Tween:
	if _volo:
		_volo.kill()
	_volo = create_tween().set_trans(Tween.TRANS_CUBIC)
	return _volo


## Camera su un punto del mondo (m), con distanza e rotazione.
func vai_a(punto: Vector3, lontano: float, giro: Vector2) -> void:
	var da := [perno.position, distanza, rotazione]
	giro.x = da[2].x + wrapf(giro.x - da[2].x, -PI, PI)  # dalla parte piu' corta
	_nuovo_volo().tween_method(func(t: float) -> void:
		perno.position = da[0].lerp(punto, t)
		distanza = lerpf(da[1], lontano, t)
		rotazione = da[2].lerp(giro, t)
		_aggiorna_camera(), 0.0, 1.0, 0.7)


## Vero se la vista o il pezzo ha un lato destro e uno sinistro.
func _due_lati(nome: String) -> bool:
	return AUTO[nome][3] if nome in AUTO else Parte.carica(nome).ha_lato()


func apri(nome: String) -> void:
	vista = nome
	if lavoro.attivo and not _lavorabile():
		attrezzi.set_pressed_no_signal(false)
		lavoro.accendi(false)
	_mostra_gruppo(GRUPPI.keys().filter(func(g): return nome in GRUPPI[g])[0])
	distanza = PEZZI[nome][1]
	rotazione = PEZZI[nome][2]
	if sinistra and _due_lati(nome):
		rotazione.x *= -1.0  # il davanti dell'auto e' dall'altra parte
	_aggiorna_camera()
	for b in %Viste.get_children():
		b.button_pressed = b.get_meta("vista") == nome
	for b in lati.get_children():
		b.button_pressed = b.get_meta("sinistra") == sinistra
	lati.visible = _due_lati(nome)
	var limiti: Variant = AUTO[nome][4] if nome in AUTO else null
	cursore.visible = limiti != null
	if limiti != null:
		cursore.set_block_signals(true)
		cursore.min_value = limiti.x
		cursore.max_value = limiti.y
		cursore.step = (limiti.y - limiti.x) / 400.0
		cursore.set_block_signals(false)
	if nome in AUTO:
		parte = null
		%Titolo.text = AUTO[nome][0]
		%Info.text = AUTO[nome][1]
		_pulsanti({"nuovi": "Tutto funziona", "usurati": "Trova il guasto"} if nome in ["schema_elettrico", "diagnosi"] else {"nuovi": "Nuovi", "usurati": "Usati"} if nome == "cassetta" else {"nuovi": "Nuovi", "usurati": "Usurati"})
		mostra("nuovi")
		return
	parte = Parte.carica(nome)
	%Titolo.text = parte.dati.nome
	var righe := ["%s" % parte.dati.veicolo]
	var codici: Dictionary = parte.dati.get("codici_sinistro", parte.dati.codici) if sinistra and parte.ha_lato() else parte.dati.codici
	if not codici.oem.is_empty():
		righe.append("Codice OEM %s" % codici.oem[0])
	elif not codici.equivalenti.is_empty():
		righe.append("Ricambio %s" % codici.equivalenti[0])
	righe.append("")
	for r in parte.dati.mostra:
		righe.append(_riga(r[0], parte.dati.quote[r[1]]))
	righe += ["", "Quote da verificare: %d su %d" % [parte.da_verificare().size(), parte.dati.quote.size()]]
	%Info.text = "\n".join(righe)
	var etichette := {}
	for v in parte.dati.varianti:
		etichette[v] = parte.dati.varianti[v].etichetta
	_pulsanti(etichette)
	mostra(parte.dati.varianti.keys()[0])


## "Corsa  78,9 mm", "Denti  129": i conteggi senza unita', le misure sottili con due decimali. Chi non ha una fonte lo dice.
func _riga(nome: String, q: Dictionary) -> String:
	var dubbio: String = {"stimato": "  (stimato)", "da_confermare": "  (da confermare)", "da_foto": "  (da foto)"}.get(q.stato, "")
	if q.unita == "n":
		return "%s  %d%s" % [nome, q.valore, dubbio]
	return "%s  %s %s%s" % [nome, italiano("%.2f" if q.valore < 5.0 else "%.1f", q.valore), {"gradi": "°"}.get(q.unita, q.unita), dubbio]


func mostra(nome: String) -> void:
	variante = nome
	for b in %Varianti.get_children():
		b.button_pressed = b.get_meta("variante") == nome
	if contenuto:
		$Supporto.remove_child(contenuto)
		contenuto.queue_free()
		contenuto = null
	esito.modulate = Color.WHITE
	perno.position = Vector3.ZERO
	lavoro.nuova_vista()
	attrezzi.visible = _lavorabile()
	if vista in AUTO:
		contenuto = Catalogo.classe(vista).new()
		if contenuto is DiagnosiAuto:
			contenuto.guarda_pezzo.connect(_guarda_pezzo)
			contenuto.dove = _dove_diagnosi
		if gioco:
			contenuto = gioco.contenuto(contenuto)
		contenuto.monta(nome == "usurati", sinistra and AUTO[vista][3])
		# In piedi come sull'auto: alto = +Y, ruota verso chi guarda. A sinistra il davanti sta dall'altra parte.
		contenuto.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.RIGHT if sinistra and AUTO[vista][3] else Vector3.LEFT)
		if cursore.visible:
			cursore.set_value_no_signal(contenuto.get("inizio") if contenuto.get("inizio") != null else cursore.min_value)
		distanza = PEZZI[vista][1]
		_aggiorna_camera()
		passo = 0
	else:
		contenuto = parte.modello(nome, sinistra and parte.ha_lato())
		if sinistra and parte.ha_lato():
			contenuto.scale.z *= -1.0
		if parte.dati.montaggio.has("alto_godot"):
			# In piedi, come sull'auto; a sinistra specchiato di lato.
			contenuto.basis = Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT) * Basis.from_scale(Vector3(1, -1 if sinistra and parte.ha_lato() else 1, 1))
		var prova: Dictionary = parte.dati.get("ispezione", parte.dati.get("controllo"))
		%Azione.text = prova.get("azione", "Misura con il %s" % prova.get("strumento", ""))
		esito.text = prova.invito
	$Supporto.add_child(contenuto)
	_solidi_chiusi()
	_centra()
	_ambienta()
	if _passi():
		_mostra_passo()


## I modelli arrivano a doppia faccia: nel gruppo specchiato la luce verrebbe rovesciata. Sono solidi chiusi, basta la faccia esterna.
func _solidi_chiusi() -> void:
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		if m.mesh == null:
			continue
		for i in m.mesh.get_surface_count():
			var mat := m.mesh.surface_get_material(i) as BaseMaterial3D
			if mat:
				mat.cull_mode = BaseMaterial3D.CULL_BACK


func _mostra_passo() -> void:
	if lavoro.attivo and lavoro.in_sospeso():
		return  # il pezzo e' a posto, le viti ancora no
	var p: Array = _passi()[passo]
	%Azione.text = p[0]
	# Un testo coi segnaposto si riempie coi numeri veri: `valori(proprieta)` nella vista.
	esito.text = p[3] % contenuto.valori(p[1]) if "%s" in p[3] and contenuto.has_method("valori") else p[3]
	esito.modulate = Color.WHITE
	if lavoro.attivo:
		lavoro.prepara(p)
	if gioco:
		gioco.passo_mostrato()


func _azione() -> void:
	if gioco and not gioco.si_puo():
		return
	if _passi():
		var p: Array = _passi()[passo]
		if lavoro.attivo:
			if not lavoro.premi():
				return
			if lavoro.in_sospeso():
				get_tree().create_timer(_durata(p[1]) + 0.05).timeout.connect(lavoro.dopo_il_movimento)
		if p[2] is String or contenuto is DiagnosiAuto:
			contenuto.set(p[1], p[2])  # una scelta, non un movimento
		else:
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(contenuto, p[1], p[2], _durata(p[1]))
		var lezione: bool = gioco != null and gioco.modo == "impara"  # la camera la porta la Scuola
		if not lezione and vista in AUTO:
			_guarda(_sguardo(p, passo == _passi().size() - 1))
		if cursore.visible and p[1] == contenuto.get("cursore_di"):
			create_tween().set_trans(Tween.TRANS_CUBIC).tween_method(cursore.set_value_no_signal, cursore.value, p[2], _durata(p[1]))
		passo = (passo + 1) % _passi().size()
		_mostra_passo()
		if p[1] == "nuovo_guasto":  # il testo e' quello del guasto nuovo
			get_tree().create_timer(1.0).timeout.connect(_mostra_passo)
		return
	var r := parte.controlla(variante)
	esito.text = r.testo
	if r.has("misura"):
		esito.text = "%s: %s mm\n%s" % [parte.dati.controllo.cosa, italiano("%.2f", r.misura), r.testo]
	esito.modulate = COLORI[r.esito]


## Dove guarda la camera a questo passo: SGUARDI della vista, "proprieta valore" oppure solo "proprieta". Finito il giro si torna a vedere tutto.
func _sguardo(p: Array, ultimo := false) -> Array:
	var s: Dictionary = contenuto.SGUARDI
	var tutto := [contenuto.centro, PEZZI[vista][1], PEZZI[vista][2]]
	return tutto if ultimo else s.get("%s %s" % [p[1], str(p[2]).trim_suffix(".0")], s.get(p[1], tutto))


## Secondi di un movimento: 0,9, o quelli che dice DURATE nella vista.
func _durata(proprieta: String) -> float:
	var d: Variant = contenuto.get_script().get_script_constant_map().get("DURATE", {})
	return d.get(proprieta, 0.9)


## Porta la camera su un punto dell'auto: [punto in metri, distanza, rotazione].
func _guarda(meta: Array) -> void:
	var da := [perno.position, distanza, rotazione]
	var a: Vector3 = contenuto.basis * (meta[0] - contenuto.centro)
	_nuovo_volo().tween_method(func(t: float) -> void:
		perno.position = da[0].lerp(a, t)
		distanza = lerpf(da[1], meta[1], t)
		rotazione = da[2].lerp(meta[2], t)
		_aggiorna_camera(), 0.0, 1.0, 0.9)


func _muovi_cursore(v: float) -> void:
	if contenuto and contenuto.has_method("cursore"):
		esito.text = contenuto.cursore(v)


## Dalla diagnosi al pezzo rovinato.
func _guarda_pezzo(pezzo: String, nome: String) -> void:
	apri(pezzo)
	mostra(nome)


func _pulsanti(etichette: Dictionary) -> void:
	for b in %Varianti.get_children():
		%Varianti.remove_child(b)
		b.queue_free()
	for v in etichette:
		var b := _pulsante(etichette[v])
		b.set_meta("variante", v)
		b.pressed.connect(mostra.bind(v))
		%Varianti.add_child(b)


func _pulsante(testo: String) -> Button:
	var b := Button.new()
	b.text = testo
	b.toggle_mode = true
	b.custom_minimum_size.y = 28
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size", 14)
	return b


## Numero con la virgola decimale.
func italiano(formato: String, valore: float) -> String:
	return (formato % valore).replace(".", ",")


## Mette il centro dell'ingombro nel punto osservato.
func _centra() -> void:
	if vista in AUTO:
		contenuto.position = -(contenuto.basis * contenuto.centro)
		return
	var tutto := AABB()
	var primo := true
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		var a := contenuto.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
		tutto = a if primo else tutto.merge(a)
		primo = false
	contenuto.position = -(contenuto.basis * tutto.get_center())
	var ingombro := (Transform3D(contenuto.basis) * tutto).size
	_mezza_altezza = _sotto(ingombro.y / 2.0)
	_in_pianta = maxf(ingombro.x, ingombro.z) / 2.0


## Quanto scende il punto piu' basso del pezzo singolo, dai suoi vertici: con l'ingombro squadrato un pezzo storto resterebbe sospeso sul banco.
func _sotto(mezza: float) -> float:
	var basso := INF
	for m: MeshInstance3D in contenuto.find_children("*", "MeshInstance3D", true, false) + ([contenuto] if contenuto is MeshInstance3D else []):
		if m.get_parent() is Skeleton3D or not m.mesh:
			return mezza
		var t := m.global_transform
		for s in m.mesh.get_surface_count():
			for p: Vector3 in m.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
				basso = minf(basso, (t * p).y)
	return -basso if basso < INF else mezza


func _unhandled_input(evento: InputEvent) -> void:
	if evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_LEFT:
		if evento.pressed:
			_premuto = evento.position
			_tira = lavoro.vicino_alla_leva(evento.position)
		elif _premuto.distance_to(evento.position) < 12.0:
			if contenuto is Cassetta:
				esito.text = contenuto.tocca(camera, evento.position)
			else:
				lavoro.tocca(evento.position)
		return
	if evento is InputEventMouseMotion and evento.button_mask & MOUSE_BUTTON_MASK_LEFT:
		if _tira:  # fino a dito alzato e' della leva, anche se intanto la vite e' uscita
			lavoro.trascina(evento.position - evento.relative, evento.position)
			return
		rotazione += Vector2(-evento.relative.x, evento.relative.y) * 0.008
	elif evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_WHEEL_UP:
		distanza *= 0.92
	elif evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		distanza *= 1.08
	elif evento is InputEventMagnifyGesture:
		distanza /= evento.factor
	else:
		return
	_aggiorna_camera()


func _allontana(d: float) -> void:
	distanza = d
	_aggiorna_camera()


func _aggiorna_camera() -> void:
	rotazione.y = clampf(rotazione.y, -1.5, 1.5)
	distanza = clampf(distanza, 0.07, 5.0)
	perno.rotation = Vector3(-rotazione.y, rotazione.x, 0)
	camera.position = Vector3(0, 0, distanza)
	camera.h_offset = -distanza * 0.193  # lascia libero il pannello a sinistra
	officina.metti_a_fuoco(camera, distanza, maxf(_in_pianta, _mezza_altezza) if parte else 0.0)


## Uso: godot --path game -- --foto=/tmp/a.png --vista=disco_freno_ant --variante=usurato --azione
## Nelle viste coi passi --azione si puo' ripetere: ogni volta avanza di un passo.
func _foto_da_riga_di_comando() -> void:
	var file := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--foto="):
			file = a.trim_prefix("--foto=")
		elif a.begins_with("--vista="):
			apri(a.trim_prefix("--vista="))
		elif a.begins_with("--variante="):
			mostra(a.trim_prefix("--variante="))
		elif a.begins_with("--angolo="):  # giro,inclinazione in radianti
			var g := a.trim_prefix("--angolo=").split_floats(",")
			rotazione = Vector2(g[0], g[1])
			_aggiorna_camera()
		elif a.begins_with("--mira="):  # punto guardato, in metri: x,y,z,distanza
			var m := a.trim_prefix("--mira=").split_floats(",")
			perno.position = Vector3(m[0], m[1], m[2])
			distanza = m[3]
			_aggiorna_camera()
		elif a.begins_with("--grafica="):  # alta o leggera, solo per questa foto
			officina.leggera = a.ends_with("leggera")
			grafica.set_pressed_no_signal(officina.leggera)
			_scrivi_grafica()
			_ambienta()
		elif a.begins_with("--scatta="):  # foto intermedia: in un solo lancio se ne fanno molte
			await _scatta(a.trim_prefix("--scatta="))
		elif a.begins_with("--fotogrammi="):
			fotogrammi = int(a.trim_prefix("--fotogrammi="))
		elif a == "--lavora":
			attrezzi.button_pressed = true
			await get_tree().create_timer(0.9).timeout
		elif a.begins_with("--prendi="):  # cricchetto_38,bussola_38_13,altra:chiave_15
			for x in a.trim_prefix("--prendi=").split(","):
				lavoro.prendi(x.trim_prefix("altra:"), x.begins_with("altra:"))
		elif a.begins_with("--vite="):  # numero della vite da lavorare
			await lavoro.lavora(int(a.trim_prefix("--vite=")))
		elif a.begins_with("--tieni="):  # attrezzo fermo sulla vite, per la foto
			var f: Dictionary = lavoro.viti[int(a.trim_prefix("--tieni="))]
			lavoro._monta_attrezzo(f, lavoro.accesso(f)[1])
		elif a == "--ripeti":
			await lavoro.ripeti()
		elif a.begins_with("--nm="):
			lavoro.presa.nm = float(a.trim_prefix("--nm="))
			lavoro._aggiorna()
		elif a == "--indizio":
			lavoro.indizio()
		elif a == "--collaudo":
			lavoro.mostra_collaudo()
		elif a.begins_with("--cassetta="):
			lavoro.apri_cassetta(true)
			lavoro._apri_scheda(int(a.trim_prefix("--cassetta=")))
		elif a == "--menu":
			_apri_menu(true)
		elif a == "--solo_pezzo":
			$UI.visible = false
		elif a == "--sinistra":
			scegli_lato(true)
		elif a.begins_with("--passi="):  # avanza di piu' passi
			for i in int(a.trim_prefix("--passi=")):
				_azione()
				await get_tree().create_timer(_durata(_passi()[posmod(passo - 1, _passi().size())][1]) + 0.2).timeout
		elif a.begins_with("--salta=") and vista in AUTO:  # come --passi, ma senza animazioni: molto piu' veloce
			for i in int(a.trim_prefix("--salta=")):
				var p: Array = _passi()[passo]
				contenuto.set(p[1], p[2])
				passo = (passo + 1) % _passi().size()
				var meta := _sguardo(p)
				perno.position = contenuto.basis * (meta[0] - contenuto.centro)
				distanza = meta[1]
				rotazione = meta[2]
			_aggiorna_camera()
			_mostra_passo()
		elif a == "--azione":
			_azione()
			if _passi():
				await get_tree().create_timer(1.1).timeout
		elif a.begins_with("--valore="):  # ferma un movimento a meta': proprieta,valore
			var c := a.trim_prefix("--valore=").split(",")
			contenuto.set(c[0], float(c[1]))
		elif a.begins_with("--guasto=") and (contenuto is SchemaElettrico or contenuto is DiagnosiAuto):
			contenuto.scegli_guasto(a.trim_prefix("--guasto="))
			passo = 0
			_mostra_passo()
		elif a.begins_with("--prova=") and contenuto is DiagnosiAuto:
			contenuto.prova(a.trim_prefix("--prova="))
		elif a.begins_with("--pagina=") and contenuto is DiagnosiAuto:
			contenuto.mostra_pagina(int(a.trim_prefix("--pagina=")))
		elif a.begins_with("--cambia=") and contenuto is DiagnosiAuto:
			contenuto.accusa(a.trim_prefix("--cambia="))
		elif a.begins_with("--comando=") and contenuto is SchemaElettrico:  # chiave,1
			var c := a.trim_prefix("--comando=").split(",")
			contenuto.set(c[0], float(c[1]))
		elif a.begins_with("--cursore="):  # volante o albero motore
			cursore.value = float(a.trim_prefix("--cursore="))
	if file:
		await _scatta(file)
		get_tree().quit()


func _scatta(file: String) -> void:
	await get_tree().create_timer(1.0).timeout
	for i in fotogrammi if officina.visible and not officina.leggera else 2:  # l'antialiasing somma piu' fotogrammi
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(file)
