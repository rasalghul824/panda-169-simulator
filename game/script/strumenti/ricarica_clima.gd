class_name RicaricaClima
extends RefCounted
## Il lavoro con la stazione di ricarica, senza grafica: che cosa succede davvero a ogni comando, anche quando si sbaglia.
## I conti del gas sono di ClimaGas; dosi di gas e olio dal manuale Fiat: 500 g piu' o meno 40; olio da aggiungere per ogni pezzo nuovo; oltre sei ore aperto si lava.

const DOSE := 500.0
const TOLLERANZA := 40.0
const VUOTO_MINIMO := 30.0         ## Minuti: abbastanza anche per l'acqua di un impianto aperto.
const APERTO := {"aria": 1.0, "acqua": 2.0}   ## Un impianto appena rimontato: pieno d'aria, con un po' d'umidita' (stimata).
## Olio da aggiungere quando il pezzo e' nuovo, cm3, dal manuale. I tubi: 5 cm3 al metro. Il compressore arriva con l'olio dentro.
const OLIO := {"condensatore_clima": 40.0, "filtro_disidratatore": 15.0, "evaporatore_clima": 40.0, "tubo_aspirazione_clima": 2.4, "tubo_mandata_clima": 5.0, "tubo_liquido_clima": 7.8}
## Pezzi che per cambiarli bisogna aprire il circuito del gas.
const APRONO := ["condensatore_clima", "filtro_disidratatore", "evaporatore_clima", "tubo_aspirazione_clima", "tubo_mandata_clima", "tubo_liquido_clima", "compressore_clima", "valvola_espansione", "or_clima", "sensore_pressione_clima"]

var x := {}                 ## Il circuito, come lo vuole ClimaGas.
var perde := 0.0
var dove := ""
var corrente := true        ## La frizione puo' attaccare: circuito elettrico buono.
var attaccata := false
var acceso := false
var mbar := 1013.0          ## Pressione assoluta quando il circuito e' senza gas.
var preso := 0.0            ## Grammi recuperati.
var uscito := 0.0           ## Olio uscito col gas, cm3.
var da_mettere := 0.0       ## Olio che ci vuole in tutto, cm3.
var olio := 0.0
var tracciante := false
var minuti_vuoto := 0.0
var provata := false        ## Tenuta fatta dopo l'ultimo vuoto.
var caricati := 0.0
var disperso := 0.0         ## Grammi finiti nell'aria.
var minuti := 0.0
var errori: Array[String] = []
var detto := "Attacca i tubi: rosso sull'alta, blu sulla bassa. Occhiali e guanti."
var finita := false
var zuppo := false          ## Filtro disidratatore saturo: il vuoto asciuga i tubi, non lui.


## Da un'auto della diagnosi: il circuito com'e'.
static func da_paziente(p: Paziente) -> RicaricaClima:
	var r := RicaricaClima.new()
	var k := p.clima()
	for n: String in ["gas", "aria", "acqua", "valvola", "strozza", "spirali", "flusso", "sensore"]:
		r.x[n] = float(p.p["cl_" + n])
	r.x.ventola = k.get("x", {}).get("ventola", true)
	r.x.slitta = k.get("x", {}).get("slitta", false)
	r.corrente = not k.is_empty() and k.perche != "corrente"
	r.perde = p.p.cl_perde
	r.zuppo = p.p.cl_acqua > 1.0
	r.dove = p.p.cl_dove
	return r


## Un impianto riparato e richiuso: niente gas, aria e umidita' dentro, olio da rimettere.
static func dopo_riparazione(pezzo: String) -> RicaricaClima:
	var r := RicaricaClima.new()
	r.x = ClimaGas.SANO.duplicate()
	r.x.gas = 0.0
	r.x.aria = APERTO.aria
	r.x.acqua = APERTO.acqua
	r.da_mettere = OLIO.get(pezzo, 0.0) + (OLIO.filtro_disidratatore if pezzo != "filtro_disidratatore" and pezzo in ["condensatore_clima", "compressore_clima"] else 0.0)
	r.detto = "Pezzo montato, anelli verdi nuovi, circuito richiuso ma pieno d'aria. Attacca i tubi."
	return r


func vuota_di_gas() -> bool:
	return x.gas <= 0.0


## Che cosa segnano gli strumenti adesso.
func letture() -> Dictionary:
	var out := {"alta": 0.0, "bassa": 0.0, "vuoto": 1000.0, "bombola": ClimaGas.p_sat(ClimaGas.FUORI) - ClimaGas.ATMOSFERA}
	if not attaccata:
		return out
	if vuota_di_gas():
		out.vuoto = minf(mbar, 1000.0)
		out.alta = maxf((mbar - 1013.0) / 1000.0, 0.0)
		out.bassa = (mbar - 1013.0) / 1000.0
		return out
	var p := maxf(ClimaGas.fermo(x), 0.0)
	out.alta = p
	out.bassa = p
	if acceso and gira():
		var r := ClimaGas.regime(x)
		out.alta = r.alta
		out.bassa = r.bassa
	return out


func gira() -> bool:
	return corrente and ClimaGas.stato(x) in ["va", "gela", "ghiaccio", "troppa pressione"]


func _sbaglia(t: String) -> String:
	if not t in errori:
		errori.append(t)
	detto = t
	return t


func _di(t: String, quanto := 0.0) -> String:
	minuti += quanto
	detto = t
	return t


func attacca() -> String:
	if attaccata:
		if acceso:
			return _sbaglia("Il motore gira: spegni prima di staccare i tubi, l'alta è sotto pressione.")
		attaccata = false
		return _di("Tubi staccati, tappi sulle prese. Il tappo è la seconda tenuta.", 1.0)
	attaccata = true
	return _di("Le due prese hanno misure diverse: non si possono scambiare. %s" % ("Tutti e due a zero: il circuito è vuoto di gas." if vuota_di_gas() else "A motore spento i due manometri devono dire lo stesso numero. Dice la temperatura del gas, NON quanto ce n'è."), 3.0)


func accendi() -> String:
	if acceso:
		acceso = false
		return _di("Clima e motore spenti. Le pressioni si riavvicinano.", 1.0)
	if vuota_di_gas():
		return _sbaglia("Mai avviare il compressore a circuito vuoto: l'olio viaggia col gas, senza gas si grippa. Per fortuna il sensore di pressione lo tiene fermo.")
	acceso = true
	if not gira():
		return _di("Motore acceso, ma il compressore non attacca. %s" % ("Troppo poco gas." if ClimaGas.stato(x) == "poco gas" else "Il gas c'è: cerca nella corrente."), 5.0)
	return _di("Motore al minimo, clima al massimo, dieci minuti. L'olio torna in giro col gas: il manuale lo chiede prima di recuperare." if caricati == 0.0 else _verdetto_freddo(), 10.0)


func recupera() -> String:
	if not attaccata:
		return _sbaglia("I tubi non sono attaccati.")
	if acceso:
		return _sbaglia("Spegni il motore: si recupera a compressore fermo.")
	if vuota_di_gas():
		return _di("Zero grammi: non c'è niente da recuperare.", 1.0)
	var g := 0.0
	while x.gas > 0.0:
		g += ClimaGas.recupera(x, 5.0)
	preso += g
	mbar = 1013.0 * (0.3 + minf(x.aria, 0.7))
	var o := snappedf(g / DOSE * 6.0, 1.0)
	uscito += o
	da_mettere += o
	caricati = 0.0
	provata = false
	minuti_vuoto = 0.0
	return _di("Recuperati %d grammi su 500, e %d cm³ d'olio nell'ampolla. %s" % [roundi(g), roundi(o), "Quello che manca è uscito da qualche parte: cerca dove PRIMA di ricaricare." if g < DOSE - 60.0 else "Più del dovuto: qualcuno ha caricato a occhio." if g > DOSE + 60.0 else "La quantità era giusta: il difetto è altrove."], 20.0)


func pompa(quanti := 15.0) -> String:
	if not attaccata:
		return _sbaglia("I tubi non sono attaccati.")
	if not vuota_di_gas():
		return _sbaglia("C'è ancora gas: la pompa lo butterebbe nell'aria. È vietato, e rovina la pompa. Prima recupera.")
	mbar = ClimaGas.vuoto(x, mbar, quanti, perde)
	minuti_vuoto += quanti
	provata = false
	return _di("Pompa accesa %d minuti in tutto: %d mbar. %s" % [roundi(minuti_vuoto), roundi(mbar), "Non scende di più: aria che entra." if perde > 0.05 else "Sotto i 30 mbar l'acqua bolle anche a 25 gradi e la pompa la porta via: per questo ci vuole TEMPO, non solo pressione."], quanti)


func tenuta() -> String:
	if not attaccata or not vuota_di_gas():
		return _sbaglia("La tenuta si prova dopo il vuoto, a circuito senza gas.")
	if mbar > 50.0:
		return _sbaglia("Prima fai il vuoto: a questa pressione non si vede niente.")
	var prima := mbar
	mbar = ClimaGas.tenuta(x, mbar, 10.0, perde)
	provata = true
	var t := "Da %d a %d mbar in dieci minuti. " % [roundi(prima), roundi(mbar)]
	if perde > 0.0:
		return _di(t + "Continua a salire: c'è un BUCO. Fermati, cercalo e ripara.", 10.0)
	if mbar - prima > 5.0:
		return _di(t + "Sale e si ferma verso i 30: è acqua che bolle. Altra pompa, almeno un quarto d'ora.", 10.0)
	return _di(t + "Tiene: asciutto e senza buchi.", 10.0)


func metti_olio(cm3: float) -> String:
	if not vuota_di_gas() or not attaccata:
		return _sbaglia("L'olio si aggiunge a circuito in vuoto: è il vuoto che lo tira dentro.")
	olio = maxf(0.0, olio + cm3)
	return _di("Olio PAG 46 aggiunto: %d cm³. Serve quello uscito col recupero più quello dei pezzi nuovi: %d in tutto." % [roundi(olio), roundi(da_mettere)], 1.0)


func metti_tracciante() -> String:
	if not vuota_di_gas() or not attaccata:
		return _sbaglia("Il tracciante entra come l'olio: a circuito in vuoto.")
	if tracciante:
		return _sbaglia("Il tracciante c'è già. Troppo allunga l'olio.")
	tracciante = true
	return _di("Tracciante dentro. Domani la lampada UV dirà se un raccordo trasuda.", 1.0)


func carica(grammi: float) -> String:
	if not attaccata:
		return _sbaglia("I tubi non sono attaccati.")
	if acceso:
		return _sbaglia("Motore spento: qui si carica liquido dall'alta. A motore acceso il liquido andrebbe verso il compressore, o il compressore spingerebbe gas nella bombola.")
	if x.gas > 0.0 and caricati == 0.0:
		return _sbaglia("Non sai quanto gas c'è già dentro: un rabbocco è sempre a occhio. Recupera tutto e riparti da zero.")
	if minuti_vuoto == 0.0:
		_sbaglia("Hai caricato senza fare il vuoto: l'aria è rimasta dentro e non condenserà mai.")
	elif minuti_vuoto < VUOTO_MINIMO and x.acqua > 0.3:
		_sbaglia("Vuoto troppo corto: l'acqua è rimasta nel circuito.")
	if not provata:
		_sbaglia("Non hai controllato la tenuta prima di caricare.")
	if perde > 0.0:
		_sbaglia("Hai caricato un impianto che perde: il gas uscirà di nuovo.")
	if absf(olio - da_mettere) > maxf(8.0, da_mettere * 0.35):
		_sbaglia("Olio messo %d cm³, ne servivano %d. Poco: il compressore si consuma. Troppo: il clima rende meno." % [roundi(olio), roundi(da_mettere)])
	x.gas += grammi
	caricati += grammi
	if absf(caricati - DOSE) > TOLLERANZA:
		_sbaglia("Caricati %d grammi: la Panda ne vuole 500, più o meno 40." % roundi(caricati))
	return _di("Bilancia: %d grammi dentro. Aspetta cinque minuti, il liquido deve evaporare. Poi accendi e prova." % roundi(caricati), 6.0)


func _verdetto_freddo() -> String:
	var r := ClimaGas.regime(x)
	var s := ClimaGas.stato(x)
	var t := "Bassa %s, alta %s bar, aria a %d gradi. " % [Paziente.virgola(r.bassa), Paziente.virgola(r.alta), roundi(r.bocchette)]
	finita = buona()
	if finita:
		return t + "Così è giusto. Cercafughe sui raccordi, stacca, tappi, etichetta coi grammi e la data."
	if s == "ghiaccio":
		return t + "Ma dopo dieci minuti la bassa crolla: acqua gelata nella valvola. Da rifare, con un vuoto più lungo."
	if x.aria > 0.3:
		return t + "Alta troppo alta e aria poco fredda: c'è aria nel circuito. Da rifare, col vuoto."
	if caricati > DOSE + TOLLERANZA:
		return t + "Troppo gas: il condensatore è pieno di liquido. Recupera e ricarica a peso."
	if caricati < DOSE - TOLLERANZA:
		return t + "Poco gas. Recupera e ricarica a peso."
	if perde > 0.0:
		return t + "Oggi va. Ma la perdita è ancora lì: fra poco torna."
	if zuppo:
		return t + "Oggi va. Ma il filtro disidratatore è zuppo e rilascia acqua: va cambiato, poi di nuovo vuoto e carica."
	return t + "La carica è giusta, il difetto è un altro: guarda che cosa non torna."


## Vero quando il lavoro e' fatto bene: gas giusto, senza aria, senza acqua, senza buchi, e raffredda.
func buona() -> bool:
	if caricati == 0.0 or perde > 0.0 or zuppo or absf(caricati - DOSE) > TOLLERANZA or x.aria > 0.15 or x.acqua > 1.0:
		return false
	return ClimaGas.stato(x) == "va" and ClimaGas.regime(x).bocchette < 10.0
