class_name DiagnosiCliente
extends DiagnosiAuto
## La diagnosi sull'auto di un cliente: stesse prove e stesso strumento, ma il guasto e' quello del lavoro, il tempo passa davvero
## e il pezzo si ordina invece di cambiarsi da solo. Quello che si e' gia' scoperto resta scritto nel lavoro.

const COLLEGA_CHIEDE := 10  ## Minuti per farsi dare un indizio.

var gioco: Gioco
var lavoro: Dictionary
var _cerca := false          ## Aperto il riquadro per far comparire il difetto.
var chiedi := 0.0:
	set(v):
		chiedi = v
		if v >= 1.0 and lavoro:
			minuti += COLLEGA_CHIEDE
			_segna_tutto()


func monta(_guasto: bool) -> void:
	super(true)  # il Visore apre sempre prima l'auto sana: qui non c'e'


func scegli_guasto(_id := "") -> void:
	caso = scheda_caso(lavoro.caso) if lavoro.caso else {}
	resta = Carriera.restano(lavoro)
	paziente = Paziente.new("" if va_e_viene() and lavoro.compare == "" else "+".join(resta))
	esercizio = true
	_visita()
	compare = lavoro.compare
	provate = lavoro.provate.duplicate()
	_cerca = compare != "" or not provate.is_empty()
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
	var nomi: Array = [prova_per(caso.quando).nome.to_lower()] if va_e_viene() and compare == "" else paziente.guasto.chiave.map(func(i: String) -> String: return Paziente.scheda_prova(i).nome)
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
	lavoro.compare = compare
	lavoro.provate = provate.duplicate()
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


## Se era solo la carica, l'auto e' guarita con la stazione: niente pezzo da ordinare.
func gas_a_posto() -> void:
	if "carica_gas" in Carriera.colpevoli(lavoro) and not lavoro.ordine and not lavoro.montato:
		annota("Gas rifatto a peso", "500 grammi")
		gioco.gas_rifatto(lavoro)


## Quello che ha detto il cliente: chi torna, o chi ha ancora mezzo guasto, dice un'altra cosa.
func sintomo() -> String:
	return Carriera.sintomo(lavoro)


func _pagina_auto() -> void:
	var r := _riquadro()
	r.add_child(_testo("%s dice" % lavoro.nome, 16, TENUE))
	r.add_child(_testo(sintomo(), 24))
	var q := _riquadro()
	q.add_child(_testo("Quadro, dopo aver girato la chiave", 16, TENUE))
	q.add_child(_testo("La spia motore non si accende nemmeno in MAR" if "motore spenta anche in MAR" in _spie else "Nessuna spia resta accesa" if _spie.is_empty() else "Accese: " + ", ".join(_spie), 20, Color("e8edf2") if _spie.is_empty() else PIENO))
	if sbagliati:
		_riquadro().add_child(_testo("Già cambiati per niente: " + ", ".join(sbagliati.map(nome_di)), 18, ROSSO))
	if _cerca:
		_riquadro_provoca()
	else:  # c'e' per tutti: se comparisse solo nei casi difficili li svelerebbe
		_corpo.add_child(_bottone("Il difetto non si fa vedere? Prova a farlo comparire", func() -> void:
			_cerca = true
			mostra_pagina(0), 40))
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
