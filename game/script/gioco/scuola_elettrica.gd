class_name ScuolaElettrica
extends CanvasLayer
## Impara, diagnosi. Elettronica: un componente per lezione, seguendo lo schema con multimetro e oscilloscopio veri (quelli della Diagnosi).
## Meccanica: le prove a mano, con l'auto sana e poi con quelle malate.
## Ogni passo dice che cosa collegare e si spunta da solo quando e' fatto; poi si legge e si capisce. Alla fine un guasto a caso, senza aiuti.
## Lezioni in res://dati/scuola_elettrica.json e scuola_meccanica.json. Guida: docs/IMPARA.md.

const FILE := "res://dati/scuola_elettrica.json"
const FILE_MECCANICA := "res://dati/scuola_meccanica.json"
const MECCANICA := "Diagnosi meccanica"
const GRUPPO := "Diagnosi elettronica"
const LARGO := 396.0
const CORPO := 18
const MANOPOLA := {"V": "V⎓, volt continui", "V~": "V~, volt alternati", "Hz": "Hz, frequenza", "ohm": "Ω, ohm", "bip": "suono, continuità", "A": "A, ampere", "OFF": "OFF"}
const MOTORE := {"fermo": "chiave via", "mar": "quadro acceso", "avvio": "motorino che gira", "minimo": "motore al minimo", "alto": "3000 giri"}

static var _dati := {}

var gioco: Gioco
var lezione := {}
var _esame := Callable()     ## Se c'e', questo e' un caso d'esame e il risultato va qui.
var _lezione_esame := {}
var da_solo := false         ## L'ultima parte: guasto a caso, nessun aiuto.
var passo := 0
var riga := 0                ## Nei passi che seguono il percorso: a che punto si e'.
var risposto := false
var sbagli := 0
var aiuti := 0
var diagnosi: DiagnosiAuto
var ricordo := Scuola.RICORDO
var _auto := "?"             ## L'auto sul ponte: "" = sana.
var _fondo: PanelContainer
var _testa: Label
var _barra: ProgressBar
var _titolo: Label
var _corpo: VBoxContainer
var _scorri: ScrollContainer
var _piede: HBoxContainer
var _visto := ""


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string(FILE))
		for c: Dictionary in _dati.lezioni:
			c.gruppo = GRUPPO
		_dati.lezioni = JSON.parse_string(FileAccess.get_file_as_string(FILE_MECCANICA)).lezioni + _dati.lezioni
	return _dati


static func del_gruppo(g: String) -> Array:
	return dati().lezioni.filter(func(c: Dictionary) -> bool: return c.gruppo == g)


static func corso(id: String) -> Dictionary:
	for c: Dictionary in dati().lezioni:
		if c.id == id:
			return c
	return {}


# --- quello che si ricorda ------------------------------------------------------------------------------------------

func _carta() -> ConfigFile:
	var f := ConfigFile.new()
	f.load(ricordo)
	return f


## Volte che e' stata finita: "guidata" o "solo". Vuoto: in quanti modi.
func fatto(id: String, come := "") -> int:
	var f: Variant = _carta().get_value("elettrica", id, {})
	if not f is Dictionary:
		return 0
	return int(f.get(come, 0)) if come else int(f.get("guidata", 0) > 0) + int(f.get("solo", 0) > 0)


func segnalibro(id: String) -> int:
	var n: Variant = _carta().get_value("elettrica_qui", id, 0)
	return n if n is int and n > 0 and n < corso(id).passi.size() else 0


func _scrivi_carta(sezione: String, id: String, cosa: Variant) -> void:
	var f := _carta()
	f.set_value(sezione, id, cosa)
	f.save(ricordo)


func _segna_fatta(come: String) -> void:
	var f: Variant = _carta().get_value("elettrica", lezione.id, {})
	var x: Dictionary = f if f is Dictionary else {}
	x[come] = int(x.get(come, 0)) + 1
	_scrivi_carta("elettrica", lezione.id, x)


# --- aprire e chiudere ----------------------------------------------------------------------------------------------

func _ready() -> void:
	name = "ScuolaElettrica"
	layer = 4
	visible = false
	_fondo = PanelContainer.new()
	_fondo.add_theme_stylebox_override("panel", PagineGioco._stile(PagineGioco.FONDO, 14, 0))
	_fondo.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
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
	_titolo = PagineGioco._testo("", 24)
	colonna.add_child(_titolo)
	_scorri = ScrollContainer.new()
	_scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	colonna.add_child(_scorri)
	_corpo = VBoxContainer.new()
	_corpo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_corpo.add_theme_constant_override("separation", 10)
	_scorri.add_child(_corpo)
	_piede = HBoxContainer.new()
	_piede.add_theme_constant_override("separation", 8)
	colonna.add_child(_piede)


func avvia(id: String, solo := false, da := 0) -> void:
	lezione = _lezione_esame if _esame.is_valid() else corso(id)
	da_solo = solo
	sbagli = 0
	aiuti = 0
	_auto = "?"
	gioco.aperto = {}
	gioco.pagine.chiudi()
	gioco.visore.get_node("UI").visible = false
	get_viewport().disable_3d = true  # dietro non c'e' niente da vedere
	gioco.modo = "schema"
	var bordo := gioco.pagine._bordo().x
	_fondo.offset_left = bordo
	_fondo.offset_right = bordo + LARGO
	if diagnosi:
		diagnosi.free()
	diagnosi = DiagnosiAuto.new()
	diagnosi.da_sinistra = bordo + LARGO + 4.0
	diagnosi.a_lezione = true
	add_child(diagnosi)
	diagnosi.monta(false)
	visible = true
	if solo:
		_da_solo()
	else:
		vai(clampi(da, 0, lezione.passi.size() - 1))


func spegni() -> void:
	if not visible:
		return
	visible = false
	get_viewport().disable_3d = false
	diagnosi.queue_free()
	diagnosi = null
	lezione = {}
	gioco.visore.get_node("UI").visible = true


func chiudi() -> void:
	if _esame.is_valid():  # il caso resta da fare
		_esame = Callable()
		spegni()
		gioco.modo = "menu"
		gioco.pagine.esame()
		return
	var id: String = lezione.id
	if not da_solo:
		_scrivi_carta("elettrica_qui", id, passo)
	spegni()
	gioco.modo = "menu"
	gioco.pagine.corso_elettrico(id)


# --- le condizioni di un passo --------------------------------------------------------------------------------------

func _p() -> Dictionary:
	return lezione.passi[passo]


static func _filo(sensore: String, capo: String) -> int:
	return -2 if capo == "batteria" else Segnali.punto(sensore).fili.find_custom(func(f: Array) -> bool: return f[2] == capo or f[0] == capo)


static func _detto_filo(sensore: String, capo: String) -> String:
	if capo == "batteria":
		return "meno della batteria"
	var f: Array = Segnali.punto(sensore).fili[_filo(sensore, capo)]
	var c := SchemaSensore.colore_di(f)
	return "%s%s" % [("piedino " if not f[2].begins_with("F") else "filo da ") + (f[2] if f[2] != "ABS" else f[0]), ", " + c if c else ""]


## Quello che il passo chiede: [come lo si dice, e' gia' cosi'?, farlo, che cosa segnare sul disegno]. L'ordine e' quello in cui si fa.
func condizioni(x: Dictionary) -> Array:
	var v: Dictionary = x.get("vuole", {})
	var d := diagnosi
	var out := []
	if v.has("pagina"):
		var n := DiagnosiAuto.PAGINE.find(v.pagina)
		out.append(["Apri %s" % v.pagina, func() -> bool: return int(d.pagina) == n, func() -> void: d.mostra_pagina(n), []])
	if v.get("pagina", "") == "Multimetro":
		if d.multimetro == null or d._nuova.get(5, false):
			return out  # il resto si puo' chiedere solo a multimetro aperto
		_del_multimetro(v, out)
	elif v.get("pagina", "") == "Oscilloscopio":
		if d.oscilloscopio == null or d._nuova.get(6, false):
			return out
		_dell_oscilloscopio(v, out)
	elif v.get("pagina", "") == "Cavi":
		var b := d.banco
		if b == null or d._nuova.get(7, false):
			return out
		out.append(["Filo: %s" % RiparaFilo.scheda(v.cavo).nome, func() -> bool: return b.cavo == v.cavo, func() -> void: b.scegli(v.cavo), []])
		if v.has("fin_qui"):
			out.append([BancoCavi.TITOLI[v.fin_qui], func() -> bool: return b.arrivato(v.fin_qui), func() -> void: b.fai_bene(v.fin_qui), []])
	elif v.get("pagina", "") == "Ascolta":
		if d.ascolto == null or d._nuova.get(8, false):
			return out
		_dell_ascolto(v, out)
	elif v.get("pagina", "") == "Gas clima":
		if d.stazione == null or d._nuova.get(9, false):
			return out
		_della_stazione(v, out)
	elif v.has("provoca"):
		out.append(["Tocca «%s»" % DiagnosiAuto.prova_per(v.provoca).nome, func() -> bool: return d.provate.has(v.provoca), func() -> void: d.provoca(v.provoca), []])
	elif v.has("cambia"):
		var riparato := func() -> bool: return not d.resta.any(func(i: String) -> bool: return Paziente.scheda_guasto(i).colpevole == v.cambia)
		var area := DiagnosiAuto.area_di(v.cambia)
		out.append(["Apri Sostituisci, scheda «%s»" % area, func() -> bool: return riparato.call() or int(d.pagina) == 4 and d.area_pezzi == area, func() -> void:
			d.area_pezzi = area
			d.mostra_pagina(4), []])
		out.append(["Scegli «%s» e premi Cambia" % DiagnosiAuto.nome_di(v.cambia), riparato, func() -> void: d.accusa(v.cambia), []])
	elif v.has("prova"):
		var s := Paziente.scheda_prova(v.prova)
		out.append(["Scheda «%s»" % s.area, func() -> bool: return d.area_prove == s.area, func() -> void:
			d.area_prove = s.area
			d.scelta = ""
			d.mostra_pagina(2), []])
		out.append(["Scegli «%s»" % s.nome, func() -> bool: return d.scelta == v.prova, func() -> void:
			d.scelta = v.prova
			d.mostra_pagina(2), []])
		out.append(["Leggi come si fa, poi premi «Fai la prova»", func() -> bool: return d.quaderno.has(v.prova), func() -> void: d.prova(v.prova), []])
	elif v.has("errori"):
		out.append(["Leggi gli errori della centralina motore", func() -> bool: return d.letti, func() -> void: d.scanner.vai("errori"), []])
	return out


func _del_multimetro(v: Dictionary, out: Array) -> void:
	var m := diagnosi.multimetro
	if v.has("tavola"):
		var n: int = Circuito.dati().tavole.find_custom(func(t: Dictionary) -> bool: return t.id == v.tavola)
		out.append(["Circuito: %s" % Circuito.dati().tavole[n].nome, func() -> bool: return m.sensore == "" and m._tavola == n, func() -> void: m.mostra_tavola(n), []])
	if v.has("sensore"):
		out.append(["Spina: %s" % Segnali.punto(v.sensore).nome, func() -> bool: return m.sensore == v.sensore, func() -> void: m.scegli_sensore(v.sensore), []])
	var rifai := func() -> void:
		m._scelte()
		m.leggi()
	if v.get("batteria", true) == false:
		out.append(["Batteria staccata", func() -> bool: return not m.batteria, func() -> void:
			m.batteria = false
			rifai.call(), []])
	elif not v.has("sensore"):
		out.append(["Batteria collegata", func() -> bool: return m.batteria, func() -> void:
			m.batteria = true
			rifai.call(), []])
	var da_dire: Dictionary = v.get("comandi", {})
	if v.get("acceso", false):
		out.append(["Avvia: chiave su AVV", func() -> bool: return m.circuito.acceso, func() -> void:
			m.circuito.comanda({"chiave": 2})
			rifai.call(), []])
	for k: String in da_dire:
		var c: Dictionary = Circuito.dati().comandi.filter(func(q: Dictionary) -> bool: return q.id == k)[0]
		out.append(["%s: %s" % [c.nome, c.valori[da_dire[k]]], func() -> bool: return int(m.circuito.comandi[k]) == int(da_dire[k]) and (k != "chiave" or v.get("acceso", false) or not m.circuito.acceso), func() -> void:
			if k == "chiave" and m.circuito.acceso:
				m.circuito.comanda({"chiave": 0})  # a motore acceso prima si spegne
			m.circuito.comanda({k: int(da_dire[k])})
			rifai.call(), []])
	if v.has("motore"):
		out.append(["Auto: %s" % MOTORE[v.motore], func() -> bool: return m._stato == v.motore, func() -> void:
			m._stato = v.motore
			rifai.call(), []])
	if v.has("manopola"):
		out.append(["Manopola su %s" % MANOPOLA[v.manopola], func() -> bool: return m.modo == v.manopola, func() -> void: m.gira(v.manopola), []])
	if v.has("rosso"):
		if v.has("sensore"):
			var r := _filo(v.sensore, v.rosso)
			out.append(["Puntale rosso: %s" % _detto_filo(v.sensore, v.rosso), func() -> bool: return m.puntali()[0] == r, func() -> void: m.tocca_filo(r), [r]])
		else:
			out.append(["Puntale rosso: %s" % FoglioTester.nome_nodo(v.rosso), func() -> bool: return m.foglio.rosso == v.rosso, func() -> void: m.foglio.tocca(v.rosso), [v.rosso]])
	if v.has("nero"):
		if v.has("sensore"):
			var n := _filo(v.sensore, v.nero)
			out.append(["Puntale nero: %s" % _detto_filo(v.sensore, v.nero), func() -> bool: return m.puntali()[1] == n, func() -> void: m.tocca_filo(n, true), [n]])
		else:
			out.append(["Puntale nero: %s" % FoglioTester.nome_nodo(v.nero), func() -> bool: return m.foglio.nero == v.nero, func() -> void: m.foglio.tocca(v.nero, true), [v.nero]])
	if v.has("ponte"):
		out.append(["Ponte 10 A tra i due puntali", func() -> bool: return v.ponte == m.foglio.ponte, m.ponte, []])
	if v.has("pezzo"):
		out.append(["Tocca il simbolo %s" % v.pezzo, func() -> bool: return m.foglio.scelto == v.pezzo, func() -> void:
			m.foglio.scelto = v.pezzo
			m.foglio._aggiorna(), [v.pezzo]])


## La stazione: ogni passo dice tutto lo stato che vuole, cosi' si riprende anche da meta' lezione. Caricato il gas, vuoto e olio non si chiedono piu'.
func _della_stazione(v: Dictionary, out: Array) -> void:
	var s := diagnosi.stazione
	var gia := func() -> bool: return v.has("carica") and s.lavoro.caricati > 0.0
	if v.get("dopo_riparazione", false):
		out.append(["Impianto riaperto dopo la riparazione", func() -> bool: return s.da_riparazione, func() -> void: diagnosi.ricarica_dopo(), []])
	out.append(["Attacca i due tubi", func() -> bool: return s.lavoro.attaccata, func() -> void: s.fai("attacca"), []])
	if v.get("girato", false):
		out.append(["Accendi il clima, leggi, poi spegni", func() -> bool: return s.fatti.has("accendi"), func() -> void: s.fai("accendi"), []])
	if v.has("acceso") and not v.acceso:
		out.append(["Motore spento", func() -> bool: return not s.lavoro.acceso, func() -> void: s.fai("accendi"), []])
	if v.has("vuota") or v.has("carica"):
		out.append(["Circuito senza gas: Recupera", func() -> bool: return gia.call() or s.lavoro.vuota_di_gas(), func() -> void:
			if s.lavoro.acceso:
				s.fai("accendi")
			s.fai("recupera"), []])
	if v.has("pompa") or v.has("carica"):
		var quanto: float = v.get("pompa", 30.0)
		out.append(["Vuoto, almeno %d minuti" % int(quanto), func() -> bool: return gia.call() or s.lavoro.minuti_vuoto >= quanto, func() -> void:
			while s.lavoro.minuti_vuoto < quanto and s.lavoro.vuota_di_gas():
				s.fai("pompa"), []])
	if v.has("provata") or v.has("carica"):
		out.append(["Prova di tenuta", func() -> bool: return gia.call() or s.lavoro.provata, func() -> void: s.fai("tenuta"), []])
	if v.has("olio") or v.has("carica"):
		out.append(["Olio: %d cm³, poco più o poco meno" % roundi(s.lavoro.da_mettere), func() -> bool: return gia.call() or absf(s.lavoro.olio - s.lavoro.da_mettere) <= 5.0, func() -> void: s.fai("olio", snappedf(s.lavoro.da_mettere, 5.0) - s.lavoro.olio), []])
	if v.has("tracciante"):
		out.append(["Tracciante", func() -> bool: return s.lavoro.tracciante, func() -> void: s.fai("tracciante"), []])
	if v.has("carica"):
		out.append(["Carica %d grammi" % int(v.carica), func() -> bool: return absf(s.lavoro.caricati - v.carica) < 1.0, func() -> void:
			s.dose = float(v.carica)
			s.fai("carica"), []])
	if v.get("finita", false):
		out.append(["Accendi e leggi", func() -> bool: return s.lavoro.finita, func() -> void: s.fai("accendi"), []])


const TASTI := {"avvia": "Avvia", "pompa": "Pompa in MAR", "parti": "Parti da fermo", "marce": "Passa le marce"}
const SI_NO := {"frizione": ["Pedale su", "Frizione giù"], "freno": ["Lascia il freno", "Frena"], "buche": ["Strada liscia", "Strada rotta"], "freddo": ["Motore caldo", "Motore freddo"]}


func _dell_ascolto(v: Dictionary, out: Array) -> void:
	var a := diagnosi.ascolto
	var s := a.suoni.stato
	if v.has("fai"):
		out.append(["Premi «%s» e ascolta" % TASTI[v.fai], func() -> bool: return a.fatti.has(v.fai), func() -> void: a.fai(v.fai), []])
	if v.has("motore"):
		out.append(["Avvia il motore" if v.motore else "Motore spento", func() -> bool: return int(s.motore) == int(v.motore), func() -> void:
			a.suoni.spegni()
			if v.motore:
				a.suoni.accendi()
			a.scrivi(), []])
	if v.has("dove"):
		out.append(["Ascolta: %s" % SuoniAuto.dati().posti[v.dove].to_lower(), func() -> bool: return s.dove == v.dove, func() -> void: a.metti("dove", v.dove), []])
	if v.has("giri"):
		out.append(["Porta il motore oltre %d giri" % v.giri if v.giri > 1000 else "Torna al minimo", func() -> bool: return s.giri >= v.giri if v.giri > 1000 else s.giri < 1000.0, func() -> void: a.metti("giri", maxf(v.giri, a.suoni.minimo) if v.giri > 1000 else a.suoni.minimo), []])
	if v.has("kmh"):
		out.append(["Velocità attorno a %d" % v.kmh if v.kmh > 0 else "Ruote ferme", func() -> bool: return absf(s.kmh - v.kmh) <= (8.0 if v.kmh > 0 else 0.5), func() -> void: a.metti("kmh", float(v.kmh)), []])
	if v.has("sterzo"):
		out.append([["Sterza a sinistra", "Raddrizza", "Sterza a destra"][int(v.sterzo) + 1], func() -> bool: return int(s.sterzo) == int(v.sterzo), func() -> void: a.metti("sterzo", int(v.sterzo)), []])
	for k: String in SI_NO:
		if v.has(k):
			out.append([SI_NO[k][int(v[k])], func() -> bool: return int(s[k]) == int(v[k]), func() -> void: a.metti(k, int(v[k])), []])


func _dell_oscilloscopio(v: Dictionary, out: Array) -> void:
	var o := diagnosi.oscilloscopio
	if v.has("motore"):
		out.append(["Auto: %s" % MOTORE[v.motore], func() -> bool: return o.stato == v.motore, func() -> void: o.accendi(v.motore), []])
	for c in 2:
		var k := "ch%d" % (c + 1)
		if v.has(k):
			out.append(["Sonda %d: %s" % [c + 1, Segnali.punto(v[k]).nome if v[k] else "nessuna"], func() -> bool: return o.punti[c] == v[k], func() -> void: o.collega(c, v[k]), []])
	if v.get("gas", false):
		out.append(["Premi «Muovi il gas»", func() -> bool: return o.segnali.gas_mosso, func() -> void:
			o.segnali.gas_mosso = true
			o._scelte()
			o._ricomincia(), []])
	if v.has("tempo"):
		out.append(["Tempo: %s ms per quadro" % Lavoro.num(v.tempo), func() -> bool: return is_equal_approx(o.tdiv, v.tempo), func() -> void:
			o.tdiv = v.tempo
			o.cattura(), []])
	if v.get("buona", false):
		out.append(["Tasto BUONA: in grigio l'auto sana", func() -> bool: return o.buona, func() -> void: o.tasto("buona"), []])


# --- il passo -------------------------------------------------------------------------------------------------------

## Che auto c'e' sul ponte in un passo: quella dell'ultimo che l'ha cambiata.
func _auto_di(i: int) -> String:
	for k in range(i, -1, -1):
		if lezione.passi[k].has("auto"):
			return lezione.passi[k].auto
	return ""


func vai(i: int) -> void:
	passo = i
	riga = 0
	risposto = false
	var quale := _auto_di(i)
	if quale != _auto:
		var era := int(diagnosi.pagina)
		var tavola := diagnosi.multimetro._tavola if diagnosi.multimetro else 0
		_auto = quale
		if quale:
			diagnosi.scegli_guasto(quale)
			if quale.begins_with("caso:"):  # riprendendo a meta' si rifa' quello che era gia' successo
				for k in i:
					if _auto_di(k) == quale and lezione.passi[k].has("vuole"):
						var v: Dictionary = lezione.passi[k].vuole
						if v.has("provoca"):
							diagnosi.provoca(v.provoca)
						elif v.has("cambia"):
							diagnosi.accusa(v.cambia)
		else:
			diagnosi.auto_sana()
		diagnosi.mostra_pagina(era)
		if era == 5:
			diagnosi.multimetro.mostra_tavola(tavola)
	_scrivi_carta("elettrica_qui", lezione.id, passo)
	_scrivi()


func fatto_ora() -> bool:
	var x := _p()
	if x.has("segui"):
		return riga >= x.segui.size() - 1 and _a_posto(x)
	if x.has("domanda"):
		return risposto
	return _a_posto(x)


func _a_posto(x: Dictionary) -> bool:
	if x.has("vuole") and x.vuole.has("pagina") and int(diagnosi.pagina) != DiagnosiAuto.PAGINE.find(x.vuole.pagina):
		return false
	return condizioni(x).all(func(c: Array) -> bool: return c[1].call())


## Fa quello che manca, nell'ordine giusto.
func fallo_per_me() -> void:
	aiuti += 1
	for giro in 3:  # aprendo lo strumento compaiono le altre richieste
		for c: Array in condizioni(_p()):
			if not c[1].call():
				c[2].call()
	_visto = ""
	_scrivi()


## Quello che si legge adesso, per il pannello.
func lettura() -> String:
	var x := _p()
	match x.get("vuole", {}).get("pagina", ""):
		"Multimetro":
			return "" if diagnosi.multimetro == null or is_nan(diagnosi.multimetro.valore) else diagnosi.multimetro.scritto()
		"Oscilloscopio":
			return diagnosi.oscilloscopio.letture[0] if diagnosi.oscilloscopio else ""
		"Cavi":
			return Paziente.virgola(diagnosi.banco.caduta(), 2) + " V di caduta" if diagnosi.banco and diagnosi.banco.fase() == "collauda" else ""
		"Ascolta":
			return ""
		"Gas clima":
			return diagnosi.stazione.lavoro.detto if diagnosi.stazione else ""
		"Prove":
			return diagnosi.quaderno.get(x.vuole.prova, "")
		"Scanner":
			return ", ".join(diagnosi._codici) if diagnosi._codici else "Nessun errore"
	return ""


func avanti() -> void:
	var x := _p()
	if x.has("segui") and riga < x.segui.size() - 1:
		riga += 1
		_visto = ""
		_scrivi(false)
	elif passo < lezione.passi.size() - 1:
		vai(passo + 1)
	else:
		_finita()


func indietro() -> void:
	if riga > 0:
		riga -= 1
		_visto = ""
		_scrivi(false)
	elif passo > 0:
		vai(passo - 1)


func rispondi(quale: int, b: Button) -> void:
	if quale == int(_p().giusta):
		risposto = true
		_scrivi()
	else:
		sbagli += 1
		b.disabled = true


func _finita() -> void:
	_segna_fatta("guidata")
	_scrivi_carta("elettrica_qui", lezione.id, 0)
	var id: String = lezione.id
	var detto := "Domande sbagliate: %d. Aiuti chiesti: %d." % [sbagli, aiuti]
	spegni()
	gioco.modo = "menu"
	gioco.pagine.fine_elettrica(id, false, detto)


# --- da solo --------------------------------------------------------------------------------------------------------

func _da_solo() -> void:
	diagnosi.scegli_guasto(lezione.guasti.pick_random())
	diagnosi.mostra_pagina(0)
	riga = 0
	_scrivi()


func indizio() -> void:
	riga = mini(riga + 1, 2)
	aiuti += 1
	_visto = ""
	_scrivi()


func _solo_finito() -> void:
	_segna_fatta("solo")
	var detto := "%s\n\nMinuti: %d. Pezzi buoni cambiati per niente: %d. Indizi: %d." % [diagnosi.spiegazione(), diagnosi.minuti, diagnosi.sbagliati.size(), aiuti]
	var id: String = lezione.id
	spegni()
	gioco.modo = "menu"
	gioco.pagine.fine_elettrica(id, true, detto)


# --- il pannello ----------------------------------------------------------------------------------------------------

func _process(_d: float) -> void:
	if visible and _com_e() != _visto:
		_scrivi(false)


## Un caso d'esame: stesso «da solo», senza indizi. Alla fine si torna all'esame.
func avvia_esame(guasto: String, quale: String, fine: Callable) -> void:
	_esame = fine
	_lezione_esame = {"id": "", "titolo": quale, "guasti": [guasto], "gruppo": MECCANICA, "passi": [], "breve": ""}
	avvia("", true)


func _esame_finito(trovato: bool) -> void:
	var d := diagnosi
	var x := {"trovato": trovato, "minuti": d.minuti, "sbagliati": d.sbagliati.size()}
	var fine := _esame
	_esame = Callable()
	spegni()
	gioco.modo = "menu"
	fine.call(x)


## Com'e' adesso: se cambia si riscrive il pannello.
func _com_e() -> String:
	if da_solo:
		return "%s %d %d" % [diagnosi.risolto, riga, diagnosi.resta.size()]
	var x := _p()
	return "%d %d %s %s %s" % [passo, riga, risposto, condizioni(x).map(func(c: Array) -> bool: return c[1].call()), lettura() if x.get("vuole", {}).get("pagina", "") == "Multimetro" else ""]


func _pulsante(t: String, fai: Callable, forte := false) -> Button:
	var b := PagineGioco._bottone(t, fai, forte)
	b.custom_minimum_size = Vector2(80, 54)
	b.add_theme_font_size_override("font_size", 18)
	return b


func _sezione(titolo: String, testo: String, colore: Color, orlo := Color.TRANSPARENT) -> VBoxContainer:
	var r := PagineGioco._riquadro(_corpo, orlo)
	if titolo:
		r.add_child(PagineGioco._testo(titolo, 14, colore))
	if testo:
		r.add_child(PagineGioco._testo(testo, CORPO))
	return r


func _scrivi(da_capo := true) -> void:
	_visto = _com_e()
	for n in _corpo.get_children() + _piede.get_children():
		n.get_parent().remove_child(n)
		n.queue_free()
	if da_capo:
		_scorri.scroll_vertical = 0
	if da_solo:
		_scrivi_solo()
		return
	var x := _p()
	var ok := fatto_ora()
	_testa.text = "%s\nPasso %d di %d" % [lezione.titolo, passo + 1, lezione.passi.size()]
	_barra.max_value = lezione.passi.size()
	_barra.value = passo + 1
	_titolo.text = x.titolo
	if x.has("auto") or _auto:
		_sezione("SUL PONTE", "Auto col difetto: «%s»" % diagnosi.sintomo() if _auto else "L'auto sana, per conoscere i valori buoni.", PagineGioco.ROSSO if _auto else PagineGioco.VERDE, PagineGioco.ROSSO if _auto else PagineGioco.VERDE)
	if x.has("testo"):
		_sezione("", x.testo, PagineGioco.TENUE)
	if x.has("attento"):
		_sezione("ATTENTO", x.attento, PagineGioco.ROSSO, PagineGioco.ROSSO)
	var cose := condizioni(x)
	_evidenzia(x, cose)
	if cose and not _a_posto(x):  # fatto tutto, conta quello che si legge
		var r := _sezione("FAI COSÌ", "", PagineGioco.TENUE)
		var primo := true
		for c: Array in cose:
			var fatta: bool = c[1].call()
			r.add_child(PagineGioco._testo(("✓  " if fatta else "→  " if primo else "·  ") + c[0], CORPO, PagineGioco.VERDE if fatta else PagineGioco.ARANCIO if primo else PagineGioco.TESTO))
			primo = primo and fatta
	if x.has("segui") and _a_posto(x):
		var r := _sezione("SEGUI LA CORRENTE", "", PagineGioco.ARANCIO, PagineGioco.ARANCIO)
		for i in riga + 1:
			var sigla: String = x.segui[i][0].split(" ")[0]
			var detto: String = x.segui[i][1]
			r.add_child(PagineGioco._testo("%d. %s" % [i + 1, detto if sigla in detto else "%s: %s%s" % [sigla, detto[0].to_lower(), detto.substr(1)]], CORPO, PagineGioco.TESTO if i == riga else PagineGioco.TENUE))
	elif x.has("domanda"):
		_domanda(x)
	elif ok:
		if x.has("vuole") and lettura() and x.get("legge", true):
			var r := _sezione("LEGGI", "", PagineGioco.ARANCIO, PagineGioco.ARANCIO)
			r.add_child(PagineGioco._testo(lettura(), 24, PagineGioco.ARANCIO))
			if x.vuole.has("prova"):
				r.add_child(PagineGioco._testo("Buono: " + DiagnosiAuto.buono(Paziente.scheda_prova(x.vuole.prova)), 16, PagineGioco.TENUE))
		if x.has("dopo"):
			_sezione("CHE COSA VUOL DIRE", x.dopo, PagineGioco.VERDE, PagineGioco.VERDE)
	if passo > 0 or riga > 0:
		_piede.add_child(_pulsante("Indietro", indietro))
	if cose and not _a_posto(x):
		_piede.add_child(_pulsante("Fallo per me", fallo_per_me))
	var via := _pulsante("Fine" if passo == lezione.passi.size() - 1 and ok else "Avanti", avanti, true)
	via.disabled = not (ok or x.has("segui") and _a_posto(x))
	_piede.add_child(via)


func _domanda(x: Dictionary) -> void:
	if risposto:
		_sezione("GIUSTO", x.risposte[x.giusta], PagineGioco.VERDE, PagineGioco.VERDE)
		_sezione("PERCHÉ", x.dopo, PagineGioco.VERDE)
		return
	_sezione("DOMANDA", x.domanda, PagineGioco.ARANCIO, PagineGioco.ARANCIO)
	var ordine := range(x.risposte.size())
	ordine.shuffle()
	for i: int in ordine:
		var b := _pulsante(x.risposte[i], func() -> void: pass)
		b.pressed.connect(func() -> void: rispondi(i, b))
		_corpo.add_child(b)


## Segna sul disegno dove mettere le mani: la prima cosa che manca, o il tratto di percorso di cui si parla.
func _evidenzia(x: Dictionary, cose: Array) -> void:
	var m := diagnosi.multimetro
	if m == null or m.foglio.foglio == null:
		return
	var segni := []
	if x.has("segui") and _a_posto(x):
		segni = x.segui[riga][0].split(" ")
		if x.vuole.has("sensore"):
			segni = Array(segni).map(func(f: String) -> int: return _filo(x.vuole.sensore, f))
	else:
		for c: Array in cose:
			if not c[1].call():
				segni = c[3]
				break
	var a_colori: bool = x.get("colori", false)
	if m.foglio.esercizio == a_colori:  # nei passi che spiegano il percorso i fili in tensione sono accesi
		m.foglio.esercizio = not a_colori
	m.foglio.mostra_dove = segni if m.sensore == "" else []
	m.spina.mostra_dove = segni if m.sensore else []
	m.foglio.foglio.queue_redraw()
	m.spina.queue_redraw()


func _scrivi_solo() -> void:
	_testa.text = lezione.titolo if _esame.is_valid() else "%s\nOra da solo" % lezione.titolo
	_barra.max_value = 1
	_barra.value = 1
	if diagnosi.risolto:
		_titolo.text = "Trovato!"
		_sezione("ERA", diagnosi.colpevoli(), PagineGioco.VERDE, PagineGioco.VERDE)
		_sezione("PERCHÉ", diagnosi.spiegazione(), PagineGioco.VERDE)
		_piede.add_child(_pulsante("Torna all'esame", _esame_finito.bind(true), true) if _esame.is_valid() else _pulsante("Fine", _solo_finito, true))
		return
	_titolo.text = "Trova il guasto"
	_sezione("IL CLIENTE DICE", diagnosi.sintomo(), PagineGioco.ROSSO, PagineGioco.ROSSO)
	_sezione("COME SI FINISCE", "%s Quando sei sicuro apri «Sostituisci», scegli il pezzo e cambialo." % ("Fai le prove che hai imparato, dalla più svelta." if lezione.gruppo == MECCANICA else "Misura con gli strumenti che hai imparato."), PagineGioco.TENUE)
	if diagnosi.caso and diagnosi._messaggio and diagnosi.resta.size() < diagnosi.caso.get("guasti", []).size():
		_sezione("NON È FINITA", diagnosi._messaggio, PagineGioco.ARANCIO, PagineGioco.ARANCIO)
	if _esame.is_valid():
		_piede.add_child(_pulsante("Mi arrendo", _esame_finito.bind(false)))
		return
	if riga > 0 and diagnosi.caso:
		_sezione("PRIMO INDIZIO", "Va e viene: finché non lo fai comparire misuri un'auto sana." if diagnosi.va_e_viene() else "I guasti sono due.", PagineGioco.ARANCIO, PagineGioco.ARANCIO)
	elif riga > 0:
		var nomi: Array = lezione.guasti.map(func(g: String) -> String: return DiagnosiAuto.nome_di(Paziente.dati().guasti.filter(func(x: Dictionary) -> bool: return x.id == g)[0].colpevole))
		var diversi := nomi.filter(func(n: String) -> bool: return nomi.count(n) == 1)
		for n: String in nomi:
			if not n in diversi:
				diversi.append(n)
		_sezione("PRIMO INDIZIO", "È uno di questi: %s." % ", ".join(diversi), PagineGioco.ARANCIO, PagineGioco.ARANCIO)
	if riga > 1:
		_sezione("SECONDO INDIZIO", "La prova che lo dice: %s." % (diagnosi.prova_per(diagnosi.caso.quando).nome.to_lower() if diagnosi.va_e_viene() and diagnosi.compare == "" else " e ".join(diagnosi.paziente.guasto.chiave.map(func(i: String) -> String: return Paziente.scheda_prova(i).nome.to_lower()))), PagineGioco.ARANCIO, PagineGioco.ARANCIO)
	else:
		_piede.add_child(_pulsante("Dammi un indizio", indizio))
