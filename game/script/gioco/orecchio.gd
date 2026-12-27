class_name Orecchio
extends VBoxContainer
## «Allena l'orecchio»: dieci rumori a caso, tre risposte, e perche'. Domande in suoni.json, suoni di SuoniAuto con le auto guaste vere.

const QUANTI := 10

static var ricordo := Scuola.RICORDO

var pagine: PagineGioco
var suoni := SuoniAuto.new()
var domande: Array = []
var qui := 0
var giuste := 0
var primo := true            ## Nessuna risposta sbagliata a questa domanda.
var risposto := false


static func massimo() -> int:
	var f := ConfigFile.new()
	return f.get_value("orecchio", "massimo", 0) if f.load(ricordo) == OK else 0


func _init(p: PagineGioco) -> void:
	pagine = p
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_theme_constant_override("separation", 12)
	add_child(suoni)
	domande = SuoniAuto.dati().quiz.duplicate()
	domande.shuffle()
	domande.resize(mini(QUANTI, domande.size()))


func _ready() -> void:
	_domanda()


func _ascolta(sana := false) -> void:
	prepara(suoni, domande[qui], sana)


## Mette sul ponte l'auto della domanda, gia' nella situazione giusta.
static func prepara(s: SuoniAuto, x: Dictionary, sana := false) -> void:
	s.nuovo(Paziente.new("" if sana else x.guasto))
	for k: String in x.stato:
		if not k in ["motore", "giri"]:
			s.stato[k] = float(x.stato[k]) if k == "kmh" else x.stato[k]
	if x.stato.has("motore"):
		s.stato.giri = float(x.stato.get("giri", 0))
		s.accendi()


func _pulisci() -> void:
	for n in get_children():
		if n != suoni:
			remove_child(n)
			n.queue_free()


func _domanda() -> void:
	primo = true
	risposto = false
	_ascolta()
	_scrivi()


func _scrivi() -> void:
	_pulisci()
	var x: Dictionary = domande[qui]
	pagine._stato.visible = true
	pagine._stato.text = "%d di %d, giuste %d" % [qui + 1, domande.size(), giuste]
	var r := PagineGioco._riquadro(self, PagineGioco.ARANCIO)
	r.add_child(PagineGioco._testo(x.situazione, 24))
	if AudioServer.is_bus_mute(0):
		r.add_child(PagineGioco._testo("I suoni sono spenti: accendili in Opzioni.", 20, PagineGioco.ROSSO))
	var f := HBoxContainer.new()
	f.add_theme_constant_override("separation", 12)
	add_child(f)
	f.add_child(PagineGioco._bottone("Riascolta", _ascolta))
	f.add_child(PagineGioco._bottone("Com'è l'auto sana", _ascolta.bind(true)))
	if risposto:
		var g := PagineGioco._riquadro(self, PagineGioco.VERDE)
		g.add_child(PagineGioco._testo(x.giusta, 24, PagineGioco.VERDE))
		g.add_child(PagineGioco._testo(x.perche))
		add_child(PagineGioco._bottone("Avanti" if qui < domande.size() - 1 else "Fine", avanti, true))
		return
	for t: String in risposte():
		var b := PagineGioco._bottone(t, func() -> void: pass)
		b.pressed.connect(func() -> void: rispondi(t, b))
		add_child(b)


## La giusta e due dello stesso tipo: un rumore di ruote non si confonde con uno di motore.
func risposte() -> Array:
	return tre_risposte(domande[qui])


static func tre_risposte(x: Dictionary) -> Array:
	var altre: Array = SuoniAuto.dati().quiz.filter(func(y: Dictionary) -> bool: return y.tipo == x.tipo and y.giusta != x.giusta).map(func(y: Dictionary) -> String: return y.giusta)
	altre.shuffle()
	var out := [x.giusta, altre[0], altre[1]]
	out.shuffle()
	return out


func rispondi(t: String, b: Button) -> void:
	if t != domande[qui].giusta:
		primo = false
		b.disabled = true
		return
	risposto = true
	giuste += int(primo)
	_scrivi()


func avanti() -> void:
	if qui < domande.size() - 1:
		qui += 1
		_domanda()
		return
	suoni.spegni()
	suoni.taci()
	suoni.paziente = null
	if giuste > massimo():
		var f := ConfigFile.new()
		f.load(ricordo)
		f.set_value("orecchio", "massimo", giuste)
		f.save(ricordo)
	_pulisci()
	pagine._stato.text = ""
	var r := PagineGioco._riquadro(self, PagineGioco.VERDE)
	r.add_child(PagineGioco._testo("Riconosciuti al primo colpo: %d su %d" % [giuste, domande.size()], 28))
	r.add_child(PagineGioco._testo("Nella Diagnosi, pagina «Ascolta», puoi cambiare giri, velocità e posto: è così che si trova chi fa rumore."))
	add_child(PagineGioco._bottone("Altri dieci", pagine.orecchio, true))
	add_child(PagineGioco._bottone("Altre lezioni", pagine.impara))
