class_name DiagnosiCliente
extends DiagnosiAuto
## La diagnosi sull'auto di un cliente: stesse prove e stesso strumento, ma il guasto e' quello del lavoro, il tempo passa davvero
## e il pezzo si ordina invece di cambiarsi da solo. Quello che si e' gia' scoperto resta scritto nel lavoro.

const COLLEGA_CHIEDE := 10  ## Minuti per farsi dare un indizio.

var gioco: Gioco
var lavoro: Dictionary
var chiedi := 0.0:
	set(v):
		chiedi = v
		if v >= 1.0 and lavoro:
			minuti += COLLEGA_CHIEDE
			_segna_tutto()


func monta(_guasto: bool) -> void:
	super(true)  # il Visore apre sempre prima l'auto sana: qui non c'e'


func scegli_guasto(_id := "") -> void:
	paziente = Paziente.new(lavoro.guasto)
	esercizio = true
	_visita()
	(_linguette[4] as Button).text = "Ordina"
	for i in lavoro.prove:
		quaderno[i] = paziente.prova(i)
	collegato = lavoro.collegato
	letti = lavoro.letti
	sbagliati = lavoro.sbagliati.duplicate()
	appunti = lavoro.get("appunti", {}).duplicate()  # i salvataggi vecchi non li hanno
	for k: String in lavoro.get("misurati", []):
		misurati[k] = true
	minuti = lavoro.minuti
	var nomi: Array = paziente.guasto.chiave.map(func(i: String) -> String: return Paziente.scheda_prova(i).nome)
	passi = [
		["Chiedi un indizio (%d min)" % COLLEGA_CHIEDE, "chiedi", 1.0, "Scegli le prove qui accanto. Ogni prova costa minuti, ogni pezzo sbagliato lo paghi tu.\n\nQuando sei sicuro: 'Ordina'."],
		["Vai a ordinare", "pagina", 4.0, "Un collega dice: prova con %s." % " e ".join(nomi)],
	]
	mostra_pagina(0)


func mostra_pagina(i: int) -> void:
	super(i)
	if int(pagina) == i and lavoro:
		_da_telefono(i)
		_segna_tutto()


## Testi piu' grandi, e la pagina scorre: i pezzi elettrici sono cinquanta. Ogni pagina ricorda dov'era.
func _da_telefono(i: int) -> void:
	if i in [1, 5, 6, 7]:
		return  # gli strumenti hanno le loro misure
	if _corpo.get_child(0) is ScrollContainer:
		return  # gia' fatto: cambiando pagina si passa di qui due volte
	for c: Control in _corpo.find_children("*", "Label", true, false) + _corpo.find_children("*", "Button", true, false):
		c.add_theme_font_size_override("font_size", c.get_theme_font_size("font_size") + 2)
		if c is Button:
			c.custom_minimum_size.y = maxf(c.custom_minimum_size.y, 42.0)
	for n in _corpo.find_children("*", "Control", true, false):
		if n.mouse_filter == Control.MOUSE_FILTER_STOP:
			n.mouse_filter = Control.MOUSE_FILTER_PASS  # il dito scorre anche partendo da un pulsante
	if i == 3:
		return  # il quaderno scorre gia'
	var scorri := ScrollContainer.new()
	scorri.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scorri.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var dentro := VBoxContainer.new()
	dentro.add_theme_constant_override("separation", 8)
	dentro.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scorri.add_child(dentro)
	for n in _corpo.get_children():
		_corpo.remove_child(n)
		dentro.add_child(n)
	_corpo.add_child(scorri)
	var chiave := "%d %s" % [i, area_prove if i == 2 else area_pezzi]
	var era: int = _scorsi.get(chiave, 0)
	scorri.get_v_scroll_bar().value_changed.connect(func(v: float) -> void: _scorsi[chiave] = int(v))
	if era:
		(func() -> void:
			if is_instance_valid(scorri):
				scorri.scroll_vertical = era).call_deferred()


var _scorsi := {}


func _scrivi_conto() -> void:
	super()
	if lavoro and _corpo.get_child_count() > 0:
		_segna_tutto()


## Il tempo speso passa sull'orologio dell'officina, e il resto finisce nel salvataggio.
func _segna_tutto() -> void:
	var nuovi: int = minuti - lavoro.minuti
	lavoro.minuti = minuti
	lavoro.prove = quaderno.keys()
	lavoro.collegato = collegato
	lavoro.appunti = appunti.duplicate()
	lavoro.misurati = misurati.keys()
	lavoro.letti = letti
	_conto.text = "%s, ore %s   |   diagnosi: %d minuti   |   prove fatte: %d" % ["Giorno %d" % gioco.carriera.giorno, gioco.carriera.ora(), minuti, quaderno.size()]
	if nuovi > 0:
		gioco.carriera.passa(nuovi)
		gioco.salva()


func accusa(sospetto: String) -> bool:
	if lavoro and Paziente.dati().sospetti.has(sospetto):
		gioco.ordina(lavoro, sospetto)
	return false


## Il filo si rifa' qui, sull'auto: niente pezzo da ordinare.
func filo_rifatto(c: Dictionary, malato: bool, euro: float) -> void:
	annota("Filo rifatto: " + c.nome, "giunta buona")
	if malato and not lavoro.ordine and not lavoro.montato:
		gioco.filo_rifatto(lavoro, euro)
		return
	_messaggio = "%s: la giunta è buona, ma il difetto resta uguale. Quel filo era sano." % c.nome if not malato else "Hai già ordinato un pezzo: rendilo, poi consegna il filo rifatto."
	mostra_pagina(7)


func _pagina_auto() -> void:
	var r := _riquadro()
	r.add_child(_testo("%s dice" % lavoro.nome, 16, TENUE))
	r.add_child(_testo(sintomo(), 24))
	var q := _riquadro()
	q.add_child(_testo("Quadro, dopo aver girato la chiave", 16, TENUE))
	q.add_child(_testo("La spia motore non si accende nemmeno in MAR" if "motore spenta anche in MAR" in _spie else "Nessuna spia resta accesa" if _spie.is_empty() else "Accese: " + ", ".join(_spie), 20, Color("e8edf2") if _spie.is_empty() else PIENO))
	if sbagliati:
		_riquadro().add_child(_testo("Già cambiati per niente: " + ", ".join(sbagliati.map(nome_di)), 18, ROSSO))
	var ordine := _riquadro()
	ordine.add_child(_testo("In che ordine", 16, TENUE))
	ordine.add_child(_testo("1. Riproduci il difetto.   2. Guarda e tocca.   3. Strumento: errori e valori.   4. Una prova che divide il problema a metà.   5. Solo adesso il pezzo.", 17))


func _pagina_pezzi() -> void:
	if lavoro.ordine or lavoro.montato:
		_corpo.add_child(_testo("%s: %s. Continua dalla pagina del lavoro." % [nome_di(lavoro.ordine.pezzo if lavoro.ordine else lavoro.montato), "ordinato" if lavoro.ordine else "già montato"], 20, PIENO))
		return
	super()
	if not Paziente.dati().sospetti.has(scelta):
		return
	for b in _corpo.get_children():
		if b is Button:  # in alto, senza dover scorrere tutta la lista
			b.text = "Ordina: " + nome_di(scelta)
			b.modulate = PIENO
			_corpo.move_child(b, 1)
	var prezzo := _testo(gioco.prezzo_e_attesa(scelta), 17, TENUE)
	_corpo.add_child(prezzo)
	_corpo.move_child(prezzo, 2)
