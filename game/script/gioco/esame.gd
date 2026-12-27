class_name Esame
extends VBoxContainer
## L'esame finale: domande, sicurezza, procedure, orecchio e tre auto da riparare. Si puo' interrompere: riprende da dove si era.
## Si passa col 70 per cento, almeno due auto su tre, e NESSUN errore di sicurezza. Le competenze dicono che cosa ripassare.

const FILE := "res://dati/esame.json"

static var ricordo := Scuola.RICORDO
static var _dati := {}

var pagine: PagineGioco
var prove: Array = []        ## [{area, tipo...}], nell'ordine in cui si fanno.
var esiti: Array = []        ## Da 0 a 1, uno per prova fatta.
var suoni := SuoniAuto.new()
var _risposta := ""          ## Quella scelta, finche' non si va avanti.


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	return _dati


static func _carta() -> ConfigFile:
	var f := ConfigFile.new()
	f.load(ricordo)
	return f


static func _scrivi_carta(cosa: String, valore: Variant) -> void:
	var f := _carta()
	f.set_value("esame", cosa, valore)
	f.save(ricordo)


static func _leggi_carta(cosa: String) -> Dictionary:
	var x: Variant = _carta().get_value("esame", cosa, {})
	return x if x is Dictionary else {}


## L'ultimo risultato: {totale, aree: {id: 0-1}, promosso, sicurezza, auto}. Vuoto se non si e' mai finito.
static func risultato() -> Dictionary:
	return _leggi_carta("ultimo")


static func a_meta() -> int:
	return _leggi_carta("aperto").get("esiti", []).size()


## Le domande delle lezioni che si capiscono anche da sole.
static func domande(area: String) -> Array:
	var out := []
	var lezioni: Array = ScuolaTeoria.dati().lezioni if area == "teoria" else ScuolaElettrica.del_gruppo(ScuolaElettrica.MECCANICA if area == "meccanica" else ScuolaElettrica.GRUPPO)
	for l: Dictionary in lezioni:
		for x: Dictionary in l.pagine if area == "teoria" else l.passi:
			if x.has("domanda") and not "%s|%s" % [l.id, x.titolo] in dati().fuori:
				out.append(x)
	return out


## Un esame nuovo, a sorte.
static func sorteggia() -> Array:
	var out := []
	var q: Dictionary = dati().quante
	for a in ["teoria", "meccanica", "elettronica", "sicurezza", "procedure"]:
		var tutte: Array = (dati()[a] if dati().has(a) else domande(a)).duplicate()
		tutte.shuffle()
		for x: Dictionary in tutte.slice(0, int(q[a])):
			out.append({"area": a, "titolo": x.titolo, "domanda": x.domanda, "risposte": x.risposte.duplicate(), "giusta": x.risposte[int(x.giusta)], "perche": x.dopo})
	var rumori: Array = SuoniAuto.dati().quiz.duplicate()
	rumori.shuffle()
	for x: Dictionary in rumori.slice(0, int(q.orecchio)):
		out.append({"area": "orecchio", "titolo": "Che rumore è?", "domanda": x.situazione, "risposte": Orecchio.tre_risposte(x), "giusta": x.giusta, "perche": x.perche, "guasto": x.guasto, "stato": x.stato})
	out.shuffle()
	for x: Dictionary in out:
		x.risposte.shuffle()
	for i in 3:
		out.append({"area": "casi", "guasto": dati().casi[i].pick_random(), "numero": i + 1})
	return out


## Quanto vale un'auto riparata: un quarto in meno per ogni pezzo buono cambiato, un quarto se ci si mette troppo.
static func voto_caso(x: Dictionary, guasto: String) -> float:
	if not x.trovato:
		return 0.0
	return maxf(1.0 - 0.25 * x.sbagliati - (0.25 if x.minuti > 3 * minuti_giusti(guasto) + 30 else 0.0), 0.25)


static func minuti_giusti(guasto: String) -> int:
	var ids := [guasto]
	var t := 0
	if guasto.begins_with("caso:"):
		var c := DiagnosiAuto.scheda_caso(guasto.trim_prefix("caso:"))
		ids = [c.guasto] if c.has("guasto") else c.guasti
		if c.has("quando"):
			t += int(DiagnosiAuto.prova_per(c.quando).minuti)
	for i: String in ids:
		var g := Paziente.scheda_guasto(i)
		for k: String in g.chiave + g.esclude:
			t += int(Paziente.scheda_prova(k).minuti)
	return t


static func giudizio(le_prove: Array, gli_esiti: Array) -> Dictionary:
	var somme := {}
	for i in le_prove.size():
		var a: String = le_prove[i].area
		somme[a] = somme.get(a, []) + [gli_esiti[i]]
	var aree := {}
	var totale := 0.0
	for a: String in somme:
		aree[a] = somme[a].reduce(func(s: float, x: float) -> float: return s + x, 0.0) / somme[a].size()
		totale += aree[a] * (3.0 if a == "casi" else 1.0)  # trovare il guasto pesa il triplo
	totale /= aree.size() + 2.0
	var auto: int = somme.casi.filter(func(x: float) -> bool: return x > 0.0).size()
	var sicuro: bool = aree.sicurezza >= 1.0
	return {"totale": totale, "aree": aree, "sicurezza": sicuro, "auto": auto, "promosso": totale >= dati().promosso and sicuro and auto >= 2}


# --- fare l'esame ---------------------------------------------------------------------------------------------------

func _init(p: PagineGioco) -> void:
	pagine = p
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 12)
	add_child(suoni)


func _ready() -> void:
	var x := _leggi_carta("aperto")
	if x.get("prove", []) is Array and x.get("prove", []).size() > x.get("esiti", []).size():
		prove = x.prove
		esiti = x.esiti
		_prova()
	else:
		_copertina()


func _pulisci() -> void:
	suoni.taci()
	suoni.paziente = null
	for n in get_children():
		if n != suoni:
			remove_child(n)
			n.queue_free()


func _salva() -> void:
	_scrivi_carta("aperto", {"prove": prove, "esiti": esiti})


func comincia() -> void:
	prove = sorteggia()
	esiti = []
	_salva()
	_prova()


func _copertina() -> void:
	_pulisci()
	pagine._stato.visible = false
	var q: Dictionary = dati().quante
	var n := 0
	for k: String in q:
		n += int(q[k])
	var r := PagineGioco._riquadro(self, PagineGioco.ARANCIO)
	r.add_child(PagineGioco._testo("%d domande e tre auto da riparare" % n, 26))
	r.add_child(PagineGioco._testo("Teoria, diagnosi, elettronica, sicurezza, procedure, orecchio. Poi tre auto: una meccanica, una elettrica, una difficile. Una risposta sola per domanda, nessun indizio. Puoi uscire e riprendere."))
	var s := PagineGioco._riquadro(self, PagineGioco.ROSSO)
	s.add_child(PagineGioco._testo("Per passare", PagineGioco.CORPO, PagineGioco.ROSSO))
	s.add_child(PagineGioco._testo("Almeno il 70 per cento, due auto su tre, e nessun errore sulla sicurezza. Sulla sicurezza non si fa media."))
	var u := risultato()
	if u:
		add_child(PagineGioco._testo("L'ultima volta: %d per cento, %s." % [roundi(u.totale * 100.0), "superato" if u.promosso else "non superato"], 20, PagineGioco.TENUE))
		add_child(PagineGioco._bottone("Le tue competenze", _finale))
	add_child(PagineGioco._bottone("Comincia l'esame", comincia, true))


func _prova() -> void:
	_pulisci()
	var x: Dictionary = prove[esiti.size()]
	pagine._stato.visible = true
	pagine._stato.text = "Prova %d di %d" % [esiti.size() + 1, prove.size()]
	if x.area == "casi":
		var c := PagineGioco._riquadro(self, PagineGioco.ARANCIO)
		c.add_child(PagineGioco._testo("Auto %d di 3" % x.numero, 26))
		c.add_child(PagineGioco._testo(["Un difetto meccanico.", "Un difetto elettrico.", "Un caso difficile: due guasti insieme, o uno che va e viene."][x.numero - 1] + " Trova che cosa cambiare. Ogni pezzo buono cambiato per niente toglie un quarto del voto."))
		add_child(PagineGioco._bottone("Falla entrare", pagine._con_attesa(apri_caso), true))
		return
	if x.area == "orecchio":
		_ascolta()
	_domanda()


func _ascolta() -> void:
	var x: Dictionary = prove[esiti.size()]
	Orecchio.prepara(suoni, x)


func _domanda() -> void:
	var x: Dictionary = prove[esiti.size()]
	for n in get_children():
		if n != suoni:
			remove_child(n)
			n.queue_free()
	var r := PagineGioco._riquadro(self, PagineGioco.ARANCIO)
	r.add_child(PagineGioco._testo(x.titolo, 20, PagineGioco.TENUE))
	r.add_child(PagineGioco._testo(x.domanda, 24))
	if x.area == "orecchio":
		if AudioServer.is_bus_mute(0):
			r.add_child(PagineGioco._testo("I suoni sono spenti: accendili in Opzioni.", 20, PagineGioco.ROSSO))
		add_child(PagineGioco._bottone("Riascolta", _ascolta))
	if _risposta == "":
		for t: String in x.risposte:
			add_child(PagineGioco._bottone(t, rispondi.bind(t)))
		return
	var bene: bool = _risposta == x.giusta
	var g := PagineGioco._riquadro(self, PagineGioco.VERDE if bene else PagineGioco.ROSSO)
	g.add_child(PagineGioco._testo("Giusto" if bene else "Sbagliato: hai scelto «%s»" % _risposta, 20, PagineGioco.VERDE if bene else PagineGioco.ROSSO))
	g.add_child(PagineGioco._testo(x.giusta, 24))
	g.add_child(PagineGioco._testo(x.perche))
	add_child(PagineGioco._bottone("Avanti", avanti, true))


## Una sola possibilita': si scrive subito, uscire e rientrare non la ridà.
func rispondi(t: String) -> void:
	_risposta = t
	_scrivi_carta("aperto", {"prove": prove, "esiti": esiti + [1.0 if t == prove[esiti.size()].giusta else 0.0]})
	_domanda()


func avanti() -> void:
	esiti.append(1.0 if _risposta == prove[esiti.size()].giusta else 0.0)
	_risposta = ""
	_prossima()


func _prossima() -> void:
	_salva()
	if esiti.size() < prove.size():
		_prova()
		return
	_scrivi_carta("ultimo", giudizio(prove, esiti))
	_scrivi_carta("aperto", {})
	if risultato().promosso:
		_scrivi_carta("superato", {"totale": maxf(risultato().totale, _leggi_carta("superato").get("totale", 0.0))})
	_finale()


func apri_caso() -> void:
	var x: Dictionary = prove[esiti.size()]
	var p := pagine
	pagine.gioco.elettrica.avvia_esame(x.guasto, "Esame, auto %d di 3" % x.numero, func(e: Dictionary) -> void: caso_finito(p, e))


## La pagina dell'esame nel frattempo e' stata chiusa: si passa dal salvataggio.
static func caso_finito(p: PagineGioco, e: Dictionary) -> void:
	var a := _leggi_carta("aperto")
	var guasto: String = a.prove[a.esiti.size()].guasto
	a.esiti.append(voto_caso(e, guasto))
	_scrivi_carta("aperto", a)
	var nuova := p.esame()
	if a.esiti.size() >= a.prove.size():
		nuova.prove = a.prove
		nuova.esiti = a.esiti
		nuova._prossima()


func _finale() -> void:
	_pulisci()
	var u := risultato()
	pagine._stato.visible = false
	var ok: bool = u.promosso
	var r := PagineGioco._riquadro(self, PagineGioco.VERDE if ok else PagineGioco.ARANCIO)
	r.add_child(PagineGioco._testo("Esame superato" if ok else "Non ancora", 28, PagineGioco.VERDE if ok else PagineGioco.ARANCIO))
	var perche := []
	if u.totale < dati().promosso:
		perche.append("serve almeno il 70 per cento")
	if not u.sicurezza:
		perche.append("c'è un errore di sicurezza")
	if u.auto < 2:
		perche.append("servono due auto su tre")
	r.add_child(PagineGioco._testo("%d per cento, %d auto su 3.%s" % [roundi(u.totale * 100.0), u.auto, " " + ", ".join(perche).capitalize().substr(0, 1) + ", ".join(perche).substr(1) + "." if perche else ""]))
	var c := PagineGioco._riquadro(self)
	c.add_child(PagineGioco._testo("Le tue competenze", PagineGioco.CORPO, PagineGioco.TENUE))
	var debole := ""
	for a: Array in dati().aree:
		var v: float = u.aree.get(a[0], 0.0)
		if debole == "" or v < u.aree[debole]:
			debole = a[0]
		var riga := HBoxContainer.new()
		riga.add_theme_constant_override("separation", 14)
		c.add_child(riga)
		var nome := PagineGioco._testo(a[1], 20)
		nome.size_flags_stretch_ratio = 0.8
		riga.add_child(nome)
		var b := ProgressBar.new()
		b.show_percentage = false
		b.max_value = 1.0
		b.value = v
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		b.custom_minimum_size.y = 14
		b.add_theme_stylebox_override("fill", PagineGioco._stile(PagineGioco.VERDE if v >= 0.7 else PagineGioco.ARANCIO if v >= 0.4 else PagineGioco.ROSSO, 0, 6))
		b.add_theme_stylebox_override("background", PagineGioco._stile(PagineGioco.FONDO, 0, 6))
		riga.add_child(b)
		var n := PagineGioco._testo("%d %%" % roundi(v * 100.0), 20, PagineGioco.TENUE)
		n.size_flags_horizontal = Control.SIZE_SHRINK_END
		n.custom_minimum_size.x = 80
		riga.add_child(n)
	if not u.sicurezza:
		debole = "sicurezza"
	for a: Array in dati().aree:
		if a[0] == debole and u.aree[debole] < 1.0:
			add_child(PagineGioco._bottone("Ripassa: " + a[1].to_lower(), pagine.apri_gruppo.bind(a[2]), not ok))
	add_child(PagineGioco._bottone("Rifai l'esame: cambia ogni volta", comincia))
