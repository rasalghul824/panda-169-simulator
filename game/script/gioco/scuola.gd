class_name Scuola
extends CanvasLayer
## Impara: le procedure passo per passo. Ogni lezione e' una scelta di passi di una vista, piu' le cose da fare che nel modello non si muovono.
## Tre modi: "guarda" (la lezione fa vedere), "fallo" (con gli attrezzi, vite per vite), "prova" (che cosa si fa adesso?).
## Testi e lezioni in res://dati/scuola.json, viti di ogni passo in res://dati/scuola_viti.json (lo riscrive solo_scuola.gd). Guida: docs/IMPARA.md.

const FILE := "res://dati/scuola.json"
const VITI := "res://dati/scuola_viti.json"
const RICORDO := "user://scuola.cfg"
const LARGO := 396.0
const CORPO := 18
const DA_QUI := {"montati.sensore_tolto": Vector2(5.1, 0.35), "tergi.pompa_tolta": Vector2(-1.35, -0.1)}  ## Viti e pezzi che la camera non trova da sola: da che parte guardarle.
const PICCOLO := 0.3         ## Metri: un pezzo piu' grande si vede da solo, non serve segnarlo.

static var _dati := {}
static var _viti_note := {}

var gioco: Gioco
var lezione := {}            ## La lezione aperta.
var modo := ""
var passi: Array = []        ## {p: il passo come lo vuole il Visore, chiave, testo, extra}
var mostrato_ora := false    ## In "guarda": il movimento di questo passo e' gia' stato fatto.
var sbagli := 0              ## In "prova": passi non indovinati al primo colpo.
var ricordo := RICORDO
var _inizio := {}            ## Valore di ogni proprieta' all'apertura, per tornare indietro.
var _prima := 0
var _viti: Array[Dictionary] = []
var _mosso := AABB()        ## Nei passi senza viti: dove sta il pezzo che si muove, se e' piccolo.
var _segni := Control.new()
var _fondo: PanelContainer
var _testa: Label
var _barra: ProgressBar
var _titolo: Label
var _corpo: VBoxContainer
var _scorri: ScrollContainer
var _voce: Label
var _piede: HBoxContainer
var _visto := ""             ## Com'era il lavoro l'ultima volta che si e' scritto il pannello.
var _errore_qui := 0
var _muove: Tween


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _dati


static func viti_note() -> Dictionary:
	if _viti_note.is_empty() and FileAccess.file_exists(VITI):
		_viti_note = JSON.parse_string(FileAccess.get_file_as_string(VITI))
	return _viti_note


static func corso(id: String) -> Dictionary:
	for c: Dictionary in dati().corsi:
		if c.id == id:
			return c
	return {}


## La lezione che insegna a cambiare questo pezzo. Vuota se non c'e'.
static func per_pezzo(pezzo: String) -> Dictionary:
	for c: Dictionary in dati().corsi:
		if pezzo in c.pezzi:
			return c
	return {}


static func chiave(p: Array) -> String:
	return "%s=%s" % [p[1], Lavoro.num(p[2]) if p[2] is float else str(p[2])]


## Le viti che un passo tocca: {pezzo: quante}. Vale anche per i passi che allentano o riprendono viti di altri passi.
static func viti_di(vista: String, p: Array, solo := []) -> Dictionary:
	if not p[2] is float:
		return {}
	var smonta: bool = p[2] == 0.0 if p[1] == "a_terra" else p[2] == 1.0
	var da: Array = Serraggio.lavori()["allenta" if smonta else "riprendi"].get(vista, {}).get(p[1], [])
	var out := {}
	for q: String in da.filter(func(x: String) -> bool: return x in solo) if da else [p[1]]:
		var n: Dictionary = viti_note().get(vista, {}).get(q, {})
		for id: String in n:
			out[id] = out.get(id, 0) + int(n[id])
	return out


## Gli attrezzi di tutta la lezione, dalle viti e dai passi speciali.
static func attrezzi(c: Dictionary) -> Array:
	var misure := {}
	var alta := 0.0
	var bassa := INF
	var altri := {}
	for voce: String in c.passi:
		var q := voce.trim_suffix("!").get_slice("=", 0)
		for v: float in [1.0, 0.0]:
			for id: String in viti_di(c.vista, [voce, q, v], c.passi):
				var m := Serraggio.vuole(id)
				misure[m] = true
				var nm: float = Serraggio.coppia(id, "%s.%s" % [c.vista, q])[0]
				if nm >= Serraggio.A_SENTIRE:
					alta = maxf(alta, nm)
					bassa = minf(bassa, nm)
				var altro: Array = Serraggio.lavori().contrasto.get(id, [])
				if altro:
					misure[("esagono da %d" if altro[0] == "esagono" else "esagono incassato da %d") % altro[1]] = true
		for s: String in Serraggio.lavori().speciali.get(c.vista, {}).get(q, []):
			if s:
				altri[Serraggio.attrezzo(s).nome] = true
	var out := []
	for t: Array in [["esagono da ", "Chiavi e bussole: "], ["esagono incassato da ", "Esagoni incassati: "], ["Torx ", "Torx: "]]:
		var n: Array = misure.keys().filter(func(m: String) -> bool: return m.begins_with(t[0])).map(func(m: String) -> String: return m.trim_prefix(t[0]))
		n.sort_custom(func(a: String, b: String) -> bool: return a.naturalnocasecmp_to(b) < 0)
		if n:
			out.append(t[1] + ", ".join(n))
	if alta > 0.0:
		out.append("Dinamometrica: %s" % ("%s Nm" % Lavoro.num(alta) if alta == bassa else "da %s a %s Nm" % [Lavoro.num(bassa), Lavoro.num(alta)]))
	if altri:
		out.append(", ".join(altri.keys()))
	return out if out else ["Bastano le mani."]


## I passi della lezione, nell'ordine della vista, con le cose in piu' al loro posto.
func passi_di(c: Dictionary) -> Array:
	var tutti := Smontaggi._passi_di(c.vista, gioco.visore) if gioco.modo != "impara" else _tutti
	var vuole := {}
	for v: String in c.passi:
		vuole[v.trim_suffix("!")] = v.ends_with("!")
	var testi: Dictionary = dati().passi.get(c.vista, {})
	var out := []
	var metti := func(dove: String) -> void:
		for e: Array in c.extra:
			if e[0] == dove:
				var x: Dictionary = dati().extra[e[1]]
				out.append({"p": [x.titolo, "lezione_" + e[1], "fatto", x.fai[0]], "chiave": e[1], "testo": x, "extra": true})
	metti.call("inizio")
	for i in tutti.size():
		var p: Array = tutti[i]
		var k := chiave(p)
		if not (vuole.has(p[1]) or vuole.has(k)):
			continue
		if vuole.get(k, false) and tutti.slice(i + 1).any(func(x: Array) -> bool: return chiave(x) == k):
			continue  # col punto esclamativo conta solo l'ultima volta
		var prima := k
		if c.vista == "montati" and p[1] == "dado_semiasse_allentato" and not "dado_semiasse_tolto" in c.passi:
			p = gioco._a_terra(p) if gioco._strada.get("vista", "") == c.vista and gioco._passi else _solo_ruote(p)
			k += "*"
		out.append({"p": p, "chiave": k, "testo": testi.get(k, {"fai": [p[3]]}), "extra": false})
		metti.call(prima)
	metti.call("fine")
	return out


var _tutti: Array = []


func _solo_ruote(p: Array) -> Array:
	return ["Allenta le ruote a terra", p[1], p[2], "Mezzo giro ai bulloni, con l'auto a terra."] if p[2] == 1.0 else ["Stringi le ruote a terra", p[1], p[2], "Bulloni in croce, alla coppia."]


# --- quello che si ricorda ------------------------------------------------------------------------------------------

func _carta() -> ConfigFile:
	var f := ConfigFile.new()
	f.load(ricordo)
	return f


## Quante volte e' stata finita. Modo vuoto: in quanti modi diversi.
func fatto(id: String, m: String) -> int:
	var f: Variant = _carta().get_value("fatte", id, {})
	if not f is Dictionary:
		return 0
	return int(f.get(m, 0)) if m else ["guarda", "fallo", "prova"].filter(func(x: String) -> bool: return int(f.get(x, 0)) > 0).size()


func segnalibro(id: String) -> Dictionary:
	var q: Variant = _carta().get_value("qui", id, {})
	return q if q is Dictionary and q.has_all(["modo", "passo", "firma"]) and q.modo in ["guarda", "fallo"] and q.passo > 0 and q.firma == Smontaggi.firma(passi_di(corso(id)).map(func(x: Dictionary) -> Array: return x.p)) else {}


func _segna() -> void:
	if modo == "prova" or gioco.visore.lavoro.fase == "avvita":
		return
	var f := _carta()
	if gioco.visore.passo == 0:
		return
	var q := {"modo": modo, "passo": gioco.visore.passo, "firma": Smontaggi.firma(gioco._passi)}
	if modo == "fallo":
		q.merge(gioco._da_parte())
	f.set_value("qui", lezione.id, q)
	f.save(ricordo)


# --- aprire e chiudere ----------------------------------------------------------------------------------------------

func _ready() -> void:
	name = "Scuola"
	layer = 4
	visible = false
	_segni.set_anchors_preset(Control.PRESET_FULL_RECT)
	_segni.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_segni.draw.connect(_disegna)
	add_child(_segni)
	_fondo = PanelContainer.new()
	_fondo.add_theme_stylebox_override("panel", PagineGioco._stile(Color(PagineGioco.FONDO, 0.94), 14, 0))
	_fondo.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	_fondo.offset_right = LARGO
	add_child(_fondo)
	var colonna := VBoxContainer.new()
	colonna.add_theme_constant_override("separation", 8)
	_fondo.add_child(colonna)
	var testa := HBoxContainer.new()
	testa.add_theme_constant_override("separation", 10)
	colonna.add_child(testa)
	var esci := PagineGioco._bottone("Esci", gioco.esci)
	esci.custom_minimum_size = Vector2(76, 44)
	esci.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	esci.add_theme_font_size_override("font_size", 17)
	testa.add_child(esci)
	_testa = PagineGioco._testo("", 16, PagineGioco.TENUE)
	_testa.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	testa.add_child(_testa)
	_barra = ProgressBar.new()
	_barra.show_percentage = false
	_barra.custom_minimum_size.y = 6
	_barra.add_theme_stylebox_override("fill", PagineGioco._stile(PagineGioco.ARANCIO, 0, 3))
	_barra.add_theme_stylebox_override("background", PagineGioco._stile(PagineGioco.RIQUADRO, 0, 3))
	colonna.add_child(_barra)
	_titolo = PagineGioco._testo("", 25)
	colonna.add_child(_titolo)
	_scorri = ScrollContainer.new()
	_scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	colonna.add_child(_scorri)
	_corpo = VBoxContainer.new()
	_corpo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_corpo.add_theme_constant_override("separation", 10)
	_scorri.add_child(_corpo)
	_voce = PagineGioco._testo("", 17, PagineGioco.ARANCIO)
	_voce.visible = false
	colonna.add_child(_voce)
	_piede = HBoxContainer.new()
	_piede.add_theme_constant_override("separation", 8)
	colonna.add_child(_piede)


func avvia(id: String, come: String, da := {}) -> void:
	var v: Node3D = gioco.visore
	lezione = corso(id)
	gioco.aperto = {}
	gioco.modo = "menu"
	_tutti = Smontaggi._passi_di(lezione.vista, v)
	gioco._strada = {"vista": lezione.vista}
	gioco._passi = []
	passi = passi_di(lezione)
	modo = come
	sbagli = 0
	_errore_qui = 0
	_fondo.offset_left = gioco.pagine._bordo().x
	_fondo.offset_right = LARGO + _fondo.offset_left
	gioco._passi = passi.map(func(x: Dictionary) -> Array: return x.p)
	gioco.modo = "impara"
	gioco.pagine.chiudi()
	v.get_node("UI").visible = true
	v.get_node("UI/Pannello").visible = false
	gioco._ripresa = true
	v.sinistra = false
	v.lavoro.accendi(come == "fallo")
	v.attrezzi.set_pressed_no_signal(come == "fallo")
	v.apri(lezione.vista)
	for k: String in lezione.get("stato", {}):
		v.contenuto.set(k, float(lezione.stato[k]))
	_inizio.clear()
	for x in passi:
		if not x.extra and not _inizio.has(x.p[1]):
			_inizio[x.p[1]] = v.contenuto.get(x.p[1])
	var fin_qui := clampi(int(da.get("passo", 0)), 0, passi.size() - 1)
	for i in fin_qui:
		v.contenuto.set(passi[i].p[1], passi[i].p[2])
	v.passo = fin_qui
	if come == "fallo" and da:
		v.lavoro._memoria = gioco._viti_da_disco(da.get("viti", {}))
		v.lavoro.secondi = int(da.get("secondi", 0))
		v.lavoro.errori = int(da.get("errori", 0))
		v.lavoro.aiuti = int(da.get("aiuti", 0))
	_prima = fin_qui
	v._mostra_passo()
	gioco._ripresa = false
	visible = true
	_nuovo_passo()


## Via il pannello, il Visore torna com'era.
func spegni() -> void:
	if not visible:
		return
	visible = false
	if _muove:
		_muove.kill()
	_viti.clear()
	lezione = {}
	passi = []
	gioco._passi = []
	gioco._strada = {}
	gioco.visore.get_node("UI/Pannello").visible = true
	gioco._metti_da_parte()


func chiudi() -> void:
	_segna()
	var id: String = lezione.id
	spegni()
	gioco.modo = "menu"
	gioco.pagine.corso(id)


# --- il passo -------------------------------------------------------------------------------------------------------

## Il Visore e' arrivato su un passo: in "fallo" lo decide lui.
func mostrato() -> void:
	var ora: int = gioco.visore.passo
	if ora == _prima:
		return
	if ora == 0:
		_finita()
		return
	_prima = ora
	_nuovo_passo()


func _nuovo_passo() -> void:
	mostrato_ora = false
	_errore_qui = 0
	_viti.clear()
	_segna()
	_sul_banco()
	_cerca_viti()
	_cerca_mosso()
	_guarda()
	_segni.queue_redraw()
	_scrivi()


## Davanti: i pezzi gia' tolti che resterebbero sospesi proprio davanti alle viti di questo passo si posano sul banco.
func _sul_banco() -> void:
	var c := gioco.visore.contenuto as FrenoAnteriore
	if c == null:
		return
	var q: String = _p()[1]
	for n: Node3D in [c.interna, c.esterna]:
		n.visible = not (c.scostamento == 1.0 and q in ["sensore_tolto", "dado_semiasse_tolto"])
	c.ruota.visible = c.ruota_tolta < 1.0  # tolta e' via: coprirebbe il freno
	c.corpo.visible = not (c.disco_tolto == 1.0 and q == "dado_semiasse_tolto")


func _p() -> Array:
	return passi[gioco.visore.passo].p


## Le viti del passo, da segnare col cerchio. Con gli attrezzi ci pensa gia' Lavoro.
func _cerca_viti() -> void:
	var p := _p()
	if modo == "fallo" or not p[2] is float:
		return
	var l: Lavoro = gioco.visore.lavoro
	var smonta := l._smonta(p)
	var da: Array = Serraggio.lavori()["allenta" if smonta else "riprendi"].get(lezione.vista, {}).get(p[1], [])
	for q: String in l._del_lavoro(da) if da else [p[1]]:
		if not gioco.visore.contenuto.get(q) is float:
			continue
		var trovate := l._cerca(q)
		for k: String in trovate:
			var f: Dictionary = trovate[k]
			f.fatta = false
			l._misura(f)
			_viti.append(f)


## Il pezzo che si muove in questo passo, trovato provando il movimento: serve a segnarlo quando non ci sono viti da mostrare.
func _cerca_mosso() -> void:
	_mosso = AABB()
	var p := _p()
	var l: Lavoro = gioco.visore.lavoro
	if _viti or not p[2] is float or modo == "fallo" and l.viti:
		return
	var c: Node3D = gioco.visore.contenuto
	var ora: Variant = c.get(p[1])
	var pezzi := c.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool: return m.is_visible_in_tree() and m.mesh != null)
	var qui := pezzi.map(func(m: MeshInstance3D) -> Transform3D: return m.global_transform)
	c.set(p[1], p[2])
	var primo := true
	for i in pezzi.size():
		var m: MeshInstance3D = pezzi[i]
		if m.global_transform.is_equal_approx(qui[i]):
			continue
		var a: AABB = (qui[i] if l._smonta(p) else m.global_transform) * m.get_aabb()
		_mosso = a if primo else _mosso.merge(a)
		primo = false
	c.set(p[1], ora)
	if _mosso.get_longest_axis_size() > PICCOLO:
		_mosso = AABB()


## Dove si guarda: le viti da vicino, altrimenti il punto che la vista ha per questo passo.
func _guarda(da_lontano := false) -> void:
	var v: Node3D = gioco.visore
	if modo == "fallo" and v.lavoro.fase in ["svita", "allenta", "avvita"]:
		return
	var p := _p()
	if modo == "prova" and not mostrato_ora and _si_chiede(v.passo):
		return  # la camera sulla vite sarebbe un suggerimento
	if _viti and not da_lontano and (v.lavoro._smonta(p) or mostrato_ora):
		var lato: Variant = DA_QUI.get("%s.%s" % [lezione.vista, p[1]])
		if lato:
			v.vai_a(_viti[0].centro, 0.42, lato)
		else:
			v.lavoro._inquadra(_viti)
	elif lezione.vista in v.AUTO:
		var k: String = "%s %d" % [p[1], p[2]] if p[1] == "spurgo" else p[1]
		var meta: Array = v.contenuto.SGUARDI.get(k, [v.contenuto.centro, v.PEZZI[lezione.vista][1], v.PEZZI[lezione.vista][2]])
		if _mosso.has_volume() and not mostrato_ora:  # si va dritti sul pezzo, dalla parte che la vista ha gia' scelto
			meta = [v.contenuto.basis.inverse() * _mosso.get_center() + v.contenuto.centro, minf(meta[1], maxf(0.6, _mosso.get_longest_axis_size() * 4.0)), DA_QUI.get("%s.%s" % [lezione.vista, p[1]], meta[2])]
		v._guarda(meta)
	elif _mosso.has_volume():
		v.vai_a(_mosso.get_center(), clampf(_mosso.get_longest_axis_size() * 4.0, 0.55, 1.2), v.PEZZI[lezione.vista][2])
	else:
		var d := _da_casa(p[1])
		v.vai_a(d[0], d[1], v.PEZZI[lezione.vista][2])


## Ruota, tamburo, assale e banco: quanto stare lontani secondo che cosa e' montato.
func _da_casa(prop: String) -> Array:
	var v: Node3D = gioco.visore
	var c: Node3D = v.contenuto
	var su := 0.0
	var d: float = v.PEZZI[lezione.vista][1]
	if lezione.vista != "banco" and float(c.get("ruota_tolta")) < 1.0:
		d *= v.LONTANO_ASSALE if lezione.vista == "sospensione_post" else v.LONTANO
	if lezione.vista == "montati":
		if prop in ["supporto_tolto", "a_terra"]:
			d *= 1.25
		elif prop in ["bielletta_tolta", "bulloni_montante_tolti", "dado_duomo_tolto", "ammortizzatore_tolto", "lezione_al_banco"]:
			su = v.ALZATA
			d *= 1.7
		elif prop in ["montante_tolto", "bulloni_braccio_tolti", "braccio_tolto"]:
			d *= 1.3
	elif lezione.vista == "posteriore" and prop in ["ganasce_tolte", "ganasce_separate"]:
		su = -0.08
		d *= 1.3
	return [Vector3(0, su, 0), d]


## Fa vedere il movimento del passo.
func fai_vedere() -> void:
	var p := _p()
	var c: Node3D = gioco.visore.contenuto
	if p[2] is String:
		return
	mostrato_ora = true
	c.set(p[1], _valore_prima(gioco.visore.passo))
	_guarda(true)
	_segni.queue_redraw()
	if _muove:
		_muove.kill()
	_muove = create_tween().set_trans(Tween.TRANS_CUBIC)
	_muove.tween_interval(0.7)
	_muove.tween_property(c, p[1], p[2], maxf(1.6, gioco.visore._durata(p[1])))
	_scrivi()


## Quanto valeva la proprieta' del passo `i` prima di farlo.
func _valore_prima(i: int) -> Variant:
	var q: String = passi[i].p[1]
	for j in range(i - 1, -1, -1):
		if passi[j].p[1] == q:
			return passi[j].p[2]
	return _inizio.get(q)


func avanti() -> void:
	if _muove:
		_muove.kill()
	var p := _p()
	gioco.visore.contenuto.set(p[1], p[2])  # se si ha fretta il movimento finisce qui
	if gioco.visore.passo == passi.size() - 1:
		_finita()
		return
	gioco.visore.passo += 1
	_prima = gioco.visore.passo
	_nuovo_passo()


func indietro() -> void:
	if gioco.visore.passo == 0:
		return
	if _muove:
		_muove.kill()
	var p := _p()
	if not p[2] is String:
		gioco.visore.contenuto.set(p[1], _valore_prima(gioco.visore.passo))
	gioco.visore.passo -= 1
	_prima = gioco.visore.passo
	p = _p()
	if not p[2] is String:
		gioco.visore.contenuto.set(p[1], _valore_prima(_prima))
	_nuovo_passo()


func _finita() -> void:
	var f := _carta()
	var id: String = lezione.id
	var m := modo
	var testo := "Hai visto tutti i %d passi. Ora prova a farlo tu: la mano impara più degli occhi." % passi.size()
	var bene := true
	if m == "fallo":
		var l: Lavoro = gioco.visore.lavoro
		var male := l.collaudo().filter(func(x: Array) -> bool: return x[1] != "a posto").size()
		bene = male == 0
		testo = "Collaudo: %s.\nErrori con gli attrezzi: %d. Aiuti chiesti: %d." % ["tutte le viti sono a posto" if bene else "%d viti non sono alla coppia giusta: troppo lente o troppo strette" % male, l.errori, l.aiuti]
	elif m == "prova":
		var n := _domande()
		bene = sbagli * 5 <= n
		testo = "Indovinati al primo colpo: %d passi su %d.%s" % [n - sbagli, n, "" if bene else "\nRiguarda la lezione e riprova: l'ordine deve venirti da solo."]
	if bene:
		var x: Variant = f.get_value("fatte", id, {})
		var d: Dictionary = x if x is Dictionary else {}
		d[m] = int(d.get(m, 0)) + 1
		f.set_value("fatte", id, d)
	if f.has_section_key("qui", id):
		f.erase_section_key("qui", id)
	f.save(ricordo)
	spegni()
	gioco.modo = "menu"
	gioco.pagine.fine_corso(id, m, testo, bene)


# --- mettiti alla prova ---------------------------------------------------------------------------------------------

## Si chiede ogni passo tranne il primo e gli ultimi due, dove non c'e' abbastanza da sbagliare.
func _si_chiede(i: int) -> bool:
	return not passi[i].extra and _sbagliate(i).size() >= 2


func _domande() -> int:
	return range(passi.size()).filter(_si_chiede).size()


## Risposte sbagliate per il passo `i`: cose che vengono dopo, mai la prossima, che a volte andrebbe bene lo stesso.
func _sbagliate(i: int) -> Array:
	var giusta: String = passi[i].p[0]
	var out := []
	for j in range(i + 2, passi.size()):
		var t: String = passi[j].p[0]
		if not passi[j].extra and t != giusta and not t in out:
			out.append(t)
	return out


func rispondi(t: String) -> void:
	var p := _p()
	if t == p[0]:
		if _errore_qui:
			sbagli += 1
		fai_vedere()
		_di("Giusto." if _errore_qui == 0 else "Ora sì.", PagineGioco.VERDE)
		return
	_errore_qui += 1
	_di("Non ancora: guarda che cosa è montato e che cosa lo impedisce." if _errore_qui == 1 else "Neanche questo. Adesso si fa: %s." % p[0].to_lower(), PagineGioco.ROSSO)


# --- il pannello ----------------------------------------------------------------------------------------------------

func _di(t: String, colore := PagineGioco.ARANCIO) -> void:
	_voce.text = t
	_voce.visible = t != ""
	_voce.add_theme_color_override("font_color", colore)


func _pulsante(t: String, fai: Callable, forte := false) -> Button:
	var b := PagineGioco._bottone(t, fai, forte)
	b.custom_minimum_size = Vector2(60, 58)
	b.add_theme_font_size_override("font_size", 18)
	return b


func _sezione(titolo: String, righe: Array, colore: Color, orlo := Color.TRANSPARENT) -> void:
	var r := PagineGioco._riquadro(_corpo, orlo)
	(r.get_parent().get_theme_stylebox("panel") as StyleBoxFlat).set_content_margin_all(11)
	r.add_theme_constant_override("separation", 5)
	r.add_child(PagineGioco._testo(titolo, 15, colore))
	for t: String in righe:
		r.add_child(PagineGioco._testo(t, CORPO))


func _scrivi() -> void:
	var i: int = gioco.visore.passo
	var x: Dictionary = passi[i]
	var p: Array = x.p
	var t: Dictionary = x.testo
	_testa.text = "%s\nPasso %d di %d" % [lezione.titolo.get_slice(":", 0), i + 1, passi.size()]
	_barra.max_value = passi.size()
	_barra.value = i + 1
	for n in _corpo.get_children() + _piede.get_children():
		n.get_parent().remove_child(n)
		n.queue_free()
	_scorri.scroll_vertical = 0
	_di("")
	if modo == "prova" and not mostrato_ora and _si_chiede(i):
		_domanda(i)
		return
	_titolo.text = p[0]
	_sezione("COME SI FA", range(t.fai.size()).map(func(n: int) -> String: return "%d. %s" % [n + 1, t.fai[n]]), PagineGioco.TENUE)
	if t.has("attento"):
		_sezione("ATTENTO", [t.attento], PagineGioco.ROSSO, PagineGioco.ROSSO)
	var usa := _attrezzi_del_passo(p)
	if usa:
		_sezione("VITI E ATTREZZI", usa, PagineGioco.ARANCIO, PagineGioco.ARANCIO)
	if t.has("perche"):
		_sezione("PERCHÉ", [t.perche], PagineGioco.VERDE, PagineGioco.VERDE)
	if modo == "fallo":
		_piede.add_child(_pulsante("Dammi l'attrezzo", func() -> void: gioco.visore.lavoro.dammi_attrezzo()))
		_piede.add_child(_pulsante("", gioco.visore._azione, true))
		_visto = ""
		return
	if i > 0 and modo == "guarda":
		_piede.add_child(_pulsante("Indietro", indietro))
	if x.extra:
		_piede.add_child(_pulsante("Avanti" if i < passi.size() - 1 else "Fine", avanti, true))
	elif not mostrato_ora:
		_piede.add_child(_pulsante("Fammi vedere", fai_vedere, true))
	else:
		_piede.add_child(_pulsante("Rivedi", fai_vedere))
		_piede.add_child(_pulsante("Avanti" if i < passi.size() - 1 else "Fine", avanti, true))


func _domanda(i: int) -> void:
	_titolo.text = "Che cosa fai adesso?"
	if i > 0:
		_corpo.add_child(PagineGioco._testo("Hai appena finito: %s." % passi[i - 1].p[0].to_lower(), CORPO, PagineGioco.TENUE))
	var tre := _sbagliate(i)
	tre.shuffle()
	tre = tre.slice(0, 2) + [passi[i].p[0]]
	tre.shuffle()
	for t: String in tre:
		_corpo.add_child(_pulsante(t, rispondi.bind(t)))


## "2 x Vite del supporto: esagono da 18, 55 Nm (manuale Fiat)".
func _attrezzi_del_passo(p: Array) -> Array:
	var out := []
	var l: Lavoro = gioco.visore.lavoro
	if not p[2] is float:
		return out
	var smonta := l._smonta(p)
	var accosta: bool = p[1] in Serraggio.lavori().accosta.get(lezione.vista, [])
	var n := viti_di(lezione.vista, p, lezione.passi)
	for id: String in n:
		var t := "%d x %s: %s" % [n[id], Parte.carica(id).dati.nome, Serraggio.vuole(id)]
		if not smonta:
			var c := Serraggio.coppia(id, "%s.%s" % [lezione.vista, p[1]])
			if accosta:
				t += ". Solo accostate: la coppia si dà a terra"
			elif c[0] < Serraggio.A_SENTIRE:
				t += ", appena strette"
			else:
				t += ", %s Nm" % Lavoro.num(c[0])
				for g: float in Serraggio.lavori().angoli.get(id, []):
					t += " + %d°" % g
				t += " (%s)" % {"manuale": "da fonte ufficiale o catalogo", "da confermare": "da confermare sul manuale", "usuale": "valore usuale, non Fiat"}[c[1]]
		var altro: Array = Serraggio.lavori().contrasto.get(id, [])
		if altro:
			t += ". Tieni fermo l'altro capo: %s da %d" % ["chiave" if altro[0] == "esagono" else "esagono incassato", altro[1]]
		out.append(t + ".")
	var s := l.speciale(p)
	if s:
		out.append("%s." % Serraggio.attrezzo(s).nome)
	return out


func _process(_d: float) -> void:
	if not visible or passi.is_empty():
		return
	if _viti or _mosso.has_volume():
		_segni.queue_redraw()
	if modo != "fallo":
		return
	var l: Lavoro = gioco.visore.lavoro
	var b: Button = gioco.visore.get_node("%Azione")
	var ora := "%s|%s|%s" % [b.text, l.fase, l.messaggio]
	if ora == _visto:
		return
	var parla: bool = _visto != "" and l.messaggio != _visto.get_slice("|", 2)
	_visto = ora
	if _piede.get_child_count() == 2:
		(_piede.get_child(1) as Button).text = b.text
	if parla:
		_di(l.messaggio, PagineGioco.ROSSO if gioco.visore.esito.modulate != Color.WHITE else PagineGioco.ARANCIO)


func _disegna() -> void:
	if passi.is_empty() or modo == "prova" and not mostrato_ora and _si_chiede(gioco.visore.passo):
		return  # alla prova il cerchio direbbe la risposta
	var v: Node3D = gioco.visore
	if _mosso.has_volume() and not mostrato_ora and not v.camera.is_position_behind(_mosso.get_center()):
		var qui: Vector2 = v.camera.unproject_position(_mosso.get_center())
		var largo: float = qui.distance_to(v.camera.unproject_position(_mosso.get_center() + v.camera.global_basis.x * _mosso.size.length() / 2.0))
		_segni.draw_arc(qui, clampf(largo * 1.15, 22.0, 240.0), 0.0, TAU, 64, PagineGioco.ARANCIO, 3.0, true)
	if modo == "fallo":
		return
	if v.lavoro._smonta(_p()) == mostrato_ora:
		return  # smontando si segnano prima, rimontando dopo
	for f in _viti:
		var testa: Vector3 = f.centro + f.asse * f.punta
		if not v.camera.is_position_behind(testa):
			_segni.draw_arc(v.camera.unproject_position(testa), 16.0, 0.0, TAU, 32, PagineGioco.ARANCIO, 3.0, true)
