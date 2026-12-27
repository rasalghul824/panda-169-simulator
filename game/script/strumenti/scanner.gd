class_name Scanner
extends HBoxContainer
## Lo scanner: si collega alla presa sotto la plancia e parla con le centraline. Errori, quadro del momento, valori, grafici, comandi e monitor.
## I valori vengono da Paziente. Un codice dice DOVE guardare, non quale pezzo comprare: per questo ogni errore ha "da dove cominciare".

const CENTRALINE := ["Motore", "Body computer", "ABS", "Airbag", "Servosterzo"]
const TRACCE := [Color("ffb340"), Color("4cc9f0")]
const GRAFICI := {"giri": [0.0, 4000.0], "collettore": [200.0, 1100.0], "sonda_monte": [0.0, 1.0], "sonda_valle": [0.0, 1.0], "correzione": [-30.0, 30.0], "iniezione": [0.0, 8.0], "acqua": [-30.0, 120.0], "batteria": [8.0, 16.0], "farfalla": [0.0, 90.0]}
const COMANDI := [["pompa", "Pompa benzina"], ["ventola", "Ventola del radiatore"], ["vapori", "Valvola dei vapori"], ["minimo", "Attuatore del minimo"], ["iniettore1", "Spegni iniettore 1"], ["iniettore2", "Spegni iniettore 2"], ["iniettore3", "Spegni iniettore 3"], ["iniettore4", "Spegni iniettore 4"], ["spie", "Spie del quadro"]]
const MONITOR := [["Mancate accensioni", ["P0300", "P0301", "P0302", "P0303", "P0304"]], ["Sistema benzina", ["P0171", "P0172"]], ["Componenti", ["P0105", "P0115", "P0120", "P0335", "P0340"]], ["Catalizzatore", ["P0420"]], ["Sonde lambda", ["P0130", "P0133"]], ["Riscaldatori delle sonde", ["P0135", "P0141"]], ["Vapori di benzina", ["P0443"]]]

var diagnosi: DiagnosiAuto
var pagina := "casa"
var scelto := ""             ## Codice aperto.
var grafici := ["sonda_monte", "correzione"]
var risposta := {}           ## Comando -> che cosa e' successo.
var segnali := Segnali.new()
var apparecchio := Apparecchio.new("scanner")
var _dentro: VBoxContainer
var _tempo := 0.0
var _storia := [[], []]
var _tela: Control
var _titolo: Label


func _init(di: DiagnosiAuto) -> void:
	diagnosi = di
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	apparecchio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	apparecchio.size_flags_vertical = Control.SIZE_EXPAND_FILL
	apparecchio.premuto.connect(_tasto)
	add_child(apparecchio)
	var fondo := PanelContainer.new()
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	fondo.add_theme_stylebox_override("panel", DiagnosiAuto._stile(Color("0d1319"), 10, 0))
	apparecchio.schermo.add_child(fondo)
	var colonna := VBoxContainer.new()
	fondo.add_child(colonna)
	_titolo = DiagnosiAuto._testo("", 14, DiagnosiAuto.TENUE)
	colonna.add_child(_titolo)
	var scorri := ScrollContainer.new()
	scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	colonna.add_child(scorri)
	_dentro = VBoxContainer.new()
	_dentro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_dentro.add_theme_constant_override("separation", 7)
	scorri.add_child(_dentro)


func nuovo() -> void:
	pagina = "casa"
	scelto = ""
	risposta.clear()
	_storia = [[], []]


func vai(p: String) -> void:
	pagina = p
	aggiorna()


func _tasto(t: String) -> void:
	match t:
		"casa":
			vai("casa")
		"indietro":
			vai("errori" if pagina == "errore" else "casa")
		"foto":
			segna()


func aggiorna() -> void:
	for n in _dentro.get_children():
		_dentro.remove_child(n)
		n.queue_free()
	_tela = null
	var paz := diagnosi.paziente
	paz.metti(diagnosi._stato, diagnosi._caldo)
	var vivo := paz.strumento()
	var volt := paz.circuito.v("o1", "31")
	paz.metti("fermo")
	_titolo.text = "PRESA DI DIAGNOSI   %s V   %s%s" % [Paziente.virgola(volt), {"mar": "quadro acceso", "minimo": "motore al minimo", "alto": "3000 giri"}[diagnosi._stato], "" if diagnosi._caldo else ", freddo"]
	if not vivo:
		_titolo.text = ""
		_riga("Schermo nero: lo scanner non si accende.", 20, DiagnosiAuto.PIENO)
		_riga("Prende corrente dalla presa: pin 16 positivo, 4 e 5 masse. Prova la presa col multimetro.", 17)
		return
	match pagina:
		"casa":
			_casa()
		"scansione":
			_scansione()
		"errori":
			_errori()
		"errore":
			_errore()
		"valori":
			_valori()
		"grafico":
			_grafico()
		"comandi":
			_comandi()
		"monitor":
			_monitor()
		"scheda":
			_scheda()


# --- mattoni --------------------------------------------------------------------------------------------------------

func _riga(t: String, corpo := 17, colore := Color("e8edf2")) -> Label:
	var l := DiagnosiAuto._testo(t, corpo, colore)
	_dentro.add_child(l)
	return l


func _bottone(dove: Container, t: String, quando: Callable, acceso := false) -> Button:
	var b := DiagnosiAuto._bottone(t, quando, 42)
	b.add_theme_font_size_override("font_size", 16)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	if acceso:
		b.modulate = DiagnosiAuto.BUONO
	dove.add_child(b)
	return b


func _stati() -> void:
	var f := HFlowContainer.new()
	_dentro.add_child(f)
	for x: Array in [["mar", "Quadro acceso"], ["minimo", "Al minimo"], ["alto", "3000 giri"]]:
		_bottone(f, x[1], func() -> void: diagnosi.accendi(x[0], diagnosi._caldo), x[0] == diagnosi._stato)
	_bottone(f, "Caldo" if diagnosi._caldo else "Freddo", func() -> void: diagnosi.accendi(diagnosi._stato, not diagnosi._caldo))


func _casa() -> void:
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	_dentro.add_child(g)
	for x: Array in [["scansione", "Scansione di tutta l'auto"], ["errori", "Errori del motore"], ["valori", "Valori dal vivo"], ["grafico", "Grafici"], ["comandi", "Prova i comandi"], ["monitor", "Monitor antinquinamento"], ["scheda", "Centralina"]]:
		var b := _bottone(g, x[1], vai.bind(x[0]))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size.y = 62
		b.add_theme_font_size_override("font_size", 18)
	_stati()


# --- pagine ---------------------------------------------------------------------------------------------------------

## Per ogni centralina: [stato, righe].
func scansione() -> Array:
	var out := []
	for c: String in CENTRALINE:
		var righe: Array = diagnosi._altre.filter(func(t: String) -> bool: return t.begins_with(c + ":")).map(func(t: String) -> String: return t.trim_prefix(c + ": "))
		var muta: bool = righe.any(func(t: String) -> bool: return t.begins_with("nessuna risposta dalla"))
		if c == "Motore":
			muta = diagnosi._altre.any(func(t: String) -> bool: return t.begins_with("Body computer: nessuna risposta"))
			righe = [] if muta or diagnosi.cancellati else diagnosi._codici.duplicate()
		elif c == "ABS" and "Body computer: nessuna risposta da motore e ABS" in diagnosi._altre:
			muta = true
		out.append([c, "non risponde" if muta else "a posto" if righe.is_empty() else "1 errore" if righe.size() == 1 else "%d errori" % righe.size(), righe])
	return out


func _scansione() -> void:
	diagnosi.letti = true
	for x: Array in scansione():
		var h := HBoxContainer.new()
		_dentro.add_child(h)
		var colore: Color = DiagnosiAuto.BUONO if x[1] == "a posto" else DiagnosiAuto.ROSSO
		h.add_child(DiagnosiAuto._testo(x[0], 19))
		var s := DiagnosiAuto._testo(x[1].to_upper(), 17, colore)
		s.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.add_child(s)
		for r: String in x[2]:
			_riga("    " + (r + "  " + Paziente.dati().codici[r] if Paziente.dati().codici.has(r) else r), 16, DiagnosiAuto.TENUE)
	_riga("Una centralina che non risponde è un indizio più grosso di dieci errori: alimentazione, massa o rete.", 15, DiagnosiAuto.TENUE)


func _errori() -> void:
	diagnosi.letti = true
	var codici: Array = [] if diagnosi.cancellati else diagnosi._codici
	for k: String in codici:
		var b := _bottone(_dentro, "%s   %s" % [k, Paziente.dati().codici[k]], func() -> void:
			scelto = k
			vai("errore"))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	if diagnosi.cancellati:
		_riga("Cancellati. Se il difetto c'è ancora tornano dopo un giro di prova.")
		_bottone(_dentro, "Fai il giro di prova", diagnosi.giro_di_prova)
	elif codici.is_empty():
		_riga("Nessuna risposta dalla centralina motore." if scansione()[0][1] == "non risponde" else "Nessun errore in memoria. Non vuol dire che l'auto è sana: un difetto meccanico spesso non lascia codici.")
	else:
		if diagnosi.va_e_viene() and diagnosi.compare == "":
			_riga("Memorizzati: adesso il difetto non c'è. Il quadro del momento dice in che condizioni è successo.", 16, DiagnosiAuto.PIENO)
		_riga("Toccane uno: quando è successo e da dove cominciare.", 15, DiagnosiAuto.TENUE)
		_bottone(_dentro, "Cancella gli errori", diagnosi.cancella_errori)


## Il quadro del momento: quello che la centralina ha fotografato quando si e' accorta del difetto.
func momento() -> Dictionary:
	var paz := diagnosi.paziente
	paz.metti("minimo")
	var x := paz.parametri()
	paz.metti("fermo")
	return x


func _errore() -> void:
	_riga(scelto, 26, DiagnosiAuto.PIENO)
	_riga(Paziente.dati().codici[scelto], 19)
	var x := momento()
	if diagnosi.va_e_viene():
		_riga("PRESENTE ADESSO" if diagnosi.compare else "MEMORIZZATO: adesso non c'è", 18, DiagnosiAuto.ROSSO if diagnosi.compare else DiagnosiAuto.PIENO)
		_riga("Quadro del momento", 14, DiagnosiAuto.TENUE)
		_riga(diagnosi.caso.quadro, 17)
	elif x:
		_riga("Quadro del momento", 14, DiagnosiAuto.TENUE)
		_riga("%s, acqua %s °C, collettore %s mbar, batteria %s V, correzione %s" % [x.giri + " giri" if x.giri.is_valid_int() else x.giri.replace(",", " giri,"), x.acqua, x.collettore, x.batteria, x.correzione + (" %" if x.correzione.is_valid_int() else "")], 17)
	_riga("Da dove cominciare", 14, DiagnosiAuto.TENUE)
	_riga(Segnali.dati().codici[scelto], 17)
	_bottone(_dentro, "Tutti gli errori", vai.bind("errori"))


func _letti() -> Dictionary:
	var paz := diagnosi.paziente
	paz.metti(diagnosi._stato, diagnosi._caldo)
	var x := paz.parametri()
	var fermo: bool = diagnosi._stato != "mar" and not paz.acceso
	paz.metti("fermo")
	return {"valori": x, "fermo": fermo}


func _valori() -> void:
	_stati()
	var l := _letti()
	if l.valori.is_empty():
		_riga("La centralina motore non risponde.", 19, DiagnosiAuto.PIENO)
		return
	if l.fermo:
		_riga("Il motore non parte: questi sono i valori a quadro acceso.", 15, DiagnosiAuto.PIENO)
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 20)
	_dentro.add_child(g)
	for d: Dictionary in Paziente.dati().parametri:
		var x: String = l.valori[d.id]
		g.add_child(DiagnosiAuto._cella(d.nome, 16))
		g.add_child(DiagnosiAuto._cella(("%s %s" % [x, d.unita]).strip_edges() if x != "-" else "-", 16, DiagnosiAuto.PIENO if x != "-" else DiagnosiAuto.TENUE))
		g.add_child(DiagnosiAuto._cella(d.buono, 13, DiagnosiAuto.TENUE))


# --- grafici --------------------------------------------------------------------------------------------------------

func _grafico() -> void:
	_stati()
	var f := HFlowContainer.new()
	_dentro.add_child(f)
	for c in 2:
		var o := OptionButton.new()
		o.custom_minimum_size = Vector2(220, 40)
		o.add_theme_color_override("font_color", TRACCE[c])
		var ids := GRAFICI.keys()
		for i: String in ids:
			o.add_item(Paziente.dati().parametri.filter(func(d: Dictionary) -> bool: return d.id == i)[0].nome)
		o.selected = ids.find(grafici[c])
		o.item_selected.connect(func(i: int) -> void:
			grafici[c] = ids[i]
			_storia[c] = [])
		f.add_child(o)
	_tela = Control.new()
	_tela.custom_minimum_size.y = 190.0
	_tela.draw.connect(_disegna)
	_dentro.add_child(_tela)
	segnali.prepara(diagnosi.paziente, diagnosi._stato, diagnosi._caldo)
	_storia = [[], []]
	for i in 200:  # si apre gia' pieno
		_campiona(i * 100.0)
	_tempo = 20000.0


## Un valore letto dallo scanner: dieci al secondo, molto meno di un oscilloscopio.
func leggi(id: String, t: float) -> float:
	var s := segnali
	var m: Dictionary = s.m
	match id:
		"sonda_monte", "sonda_valle":
			return s.valore(id, t)
		"giri":
			if not s.acceso:
				return 0.0
			var trema := 70.0 * sin(t / 90.0) * sin(t / 370.0) if not diagnosi.paziente.mancano().is_empty() or m.passi < 5.0 else 8.0 * sin(t / 700.0)
			return 0.0 if s.p.segnale_giri < 0.3 and fmod(t, 7000.0) < 200.0 else m.giri + trema
		"collettore":
			return m.collettore + 5.0 * sin(t / 130.0) if s.acceso else 1013.0 + s.p.map_piu
		"correzione":
			return m.correzione + 2.0 * sin(TAU * t / 1050.0 + 1.6) * (0.0 if absf(m.correzione) >= Paziente.LIMITE else 1.0) if s.acceso and m.chiusa else 0.0
		"iniezione":
			return m.tempo * (1.0 + 0.02 * sin(t / 200.0)) if s.acceso else 0.0
		"acqua":
			return diagnosi.paziente.letta()
		"batteria":
			return s.v("30")
		"farfalla":
			return 22.5 * (s.valore(id, t) - 0.5) if s._sveglia else 0.0
	return 0.0


func _campiona(t: float) -> void:
	for c in 2:
		_storia[c].append(leggi(grafici[c], t))
		if _storia[c].size() > 200:
			_storia[c].pop_front()


func _process(dt: float) -> void:
	if _tela == null or not is_visible_in_tree() or not segnali._sveglia:
		return
	_tela.custom_minimum_size.y = maxf(apparecchio.schermo.size.y - 160.0, 190.0)  # la misura giusta si sa solo a pagina aperta
	var prima := int(_tempo / 100.0)
	_tempo += dt * 1000.0
	if int(_tempo / 100.0) != prima:
		_campiona(_tempo)
		_tela.queue_redraw()


func _disegna() -> void:
	var q := _tela.size
	_tela.draw_rect(Rect2(Vector2.ZERO, q), Color("05080b"))
	for i in 11:
		_tela.draw_line(Vector2(q.x * i / 10.0, 0), Vector2(q.x * i / 10.0, q.y), Color(1, 1, 1, 0.08), 1.0)
	var f := ThemeDB.fallback_font
	if not segnali._sveglia:
		_tela.draw_string(f, Vector2(0, q.y / 2.0), "La centralina motore non risponde", HORIZONTAL_ALIGNMENT_CENTER, q.x, 18, DiagnosiAuto.PIENO)
		return
	for c in 2:
		var scala: Array = GRAFICI[grafici[c]]
		var y0 := q.y * 0.5 * c
		var alto := q.y * 0.5
		_tela.draw_line(Vector2(0, y0 + alto), Vector2(q.x, y0 + alto), Color(1, 1, 1, 0.2), 1.0)
		var punti := PackedVector2Array()
		for i in _storia[c].size():
			punti.append(Vector2(q.x * i / 199.0, y0 + alto - 6.0 - (alto - 30.0) * clampf(inverse_lerp(scala[0], scala[1], _storia[c][i]), 0.0, 1.0)))
		if punti.size() > 1:
			_tela.draw_polyline(punti, TRACCE[c], 2.0, true)
		var d: Dictionary = Paziente.dati().parametri.filter(func(x: Dictionary) -> bool: return x.id == grafici[c])[0]
		_tela.draw_string(f, Vector2(8, y0 + 18), "%s: %s %s   (buono: %s)" % [d.nome, Oscilloscopio._num(_storia[c][-1]) if _storia[c] else "-", d.unita, d.buono], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, TRACCE[c])


# --- comandi --------------------------------------------------------------------------------------------------------

func _comandi() -> void:
	_riga("Lo scanner ordina alla centralina di muovere un pezzo. Se si muove, sono buoni la centralina, i fili e il pezzo: tre cose con una prova.", 15, DiagnosiAuto.TENUE)
	var g := GridContainer.new()
	g.columns = 2
	_dentro.add_child(g)
	for x: Array in COMANDI:
		var b := _bottone(g, x[1], comanda.bind(x[0]))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var l := DiagnosiAuto._testo(risposta.get(x[0], ""), 16, DiagnosiAuto.PIENO)
		g.add_child(l)


func comanda(id: String) -> String:
	var paz := diagnosi.paziente
	var c := paz.circuito
	var nome: String = COMANDI.filter(func(x: Array) -> bool: return x[0] == id)[0][1]
	var t := ""
	if not paz.metti("mar").dialoga():
		t = "La centralina non risponde"
	elif id == "pompa":
		t = "Ronza" if c.ampere.N40 > 3.0 else "Silenzio"
	elif id == "ventola":
		t = "Gira" if c.comanda({"motore_caldo": 1}).ampere.N12a > 3.0 else "Ferma"
	elif id == "vapori":
		t = "Scatta a colpetti" if absf(c.v("k1", "31")) > 6.0 and c.e.L10.get("r", 0.0) < 1e9 else "Nessuno scatto"
	elif id == "spie":
		t = "Spia motore: si accende e si spegne"
	elif not paz.metti("minimo").acceso:
		t = "Serve il motore acceso, e non parte"
	elif id == "minimo":
		t = "I giri non cambiano" if paz.p.attuatore_bloccato else "I giri salgono e scendono"
	else:
		t = "Nessun calo: il %s era già spento" % id[-1] if int(id[-1]) in paz.mancano() else "Cala di %d giri" % cala(int(id[-1]))
	paz.metti("fermo")
	risposta[id] = t
	diagnosi.spendi("comando " + id, Segnali.dati().minuti.attuatore)
	diagnosi.annota("Scanner, comando. " + nome, t)
	if is_inside_tree() and pagina == "comandi":
		aggiorna()
	return t


## Quanto pesa un cilindro: chi comprime meno, spento, fa calare meno i giri.
func cala(chi: int) -> int:
	var k: Array = diagnosi.paziente.p.compressione
	return roundi((130.0 * k[chi - 1] / 12.0 - 25.0) / 5.0) * 5


# --- monitor e scheda -----------------------------------------------------------------------------------------------

func _monitor() -> void:
	if scansione()[0][1] == "non risponde":
		_riga("La centralina motore non risponde.", 19, DiagnosiAuto.PIENO)
		return
	for x: Array in MONITOR:
		var male: bool = not diagnosi.cancellati and x[1].any(func(k: String) -> bool: return k in diagnosi._codici)
		_riga("%s   %s" % ["NON PRONTO" if diagnosi.cancellati else "DIFETTO   " if male else "PRONTO    ", x[0]], 18, DiagnosiAuto.TENUE if diagnosi.cancellati else DiagnosiAuto.ROSSO if male else DiagnosiAuto.BUONO)
	_riga("Sono i controlli che la centralina fa da sola mentre guidi. Cancellando gli errori tornano tutti «non pronto»: chi compra un'auto usata li guarda, perché dicono se qualcuno ha appena nascosto una spia.", 15, DiagnosiAuto.TENUE)


func _scheda() -> void:
	for x: Array in [["Iniezione", "Marelli IAW 5AF, dal manuale Fiat. Su alcune auto c'è una 4AF: si legge sull'etichetta."], ["Dialogo", "Presa a 16 vie sotto la plancia a sinistra. Motore al pin 7."], ["Accensione", "Due bobine, scintilla persa: 1 con 4, 2 con 3."], ["Iniezione della benzina", "Un iniettore per volta, ordine 1-3-4-2."], ["Codici", "Quelli P0 sono comuni a tutte le auto. Che questa centralina li usi tutti è da confermare."]]:
		_riga(x[0], 14, DiagnosiAuto.TENUE)
		_riga(x[1], 17)


## Fotografa la pagina sul quaderno.
func segna() -> void:
	match pagina:
		"scansione":
			for x: Array in scansione():
				if x[1] != "a posto":
					diagnosi.annota("Scanner. " + x[0], x[1] + (": " + ", ".join(x[2]) if x[2] else ""))
		"errori", "errore":
			diagnosi.annota("Scanner. Errori del motore", ", ".join(diagnosi._codici) if diagnosi._codici and not diagnosi.cancellati else "nessuno")
		"valori", "grafico":
			var v: Dictionary = _letti().valori
			for d: Dictionary in Paziente.dati().parametri:
				if v and (pagina == "valori" and d.id in ["giri", "collettore", "correzione", "sonda_monte"] or pagina == "grafico" and d.id in grafici):
					diagnosi.annota("Scanner, %s. %s" % [{"mar": "quadro acceso", "minimo": "al minimo", "alto": "3000 giri"}[diagnosi._stato], d.nome], v[d.id])
