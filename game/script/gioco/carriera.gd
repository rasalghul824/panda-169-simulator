class_name Carriera
extends RefCounted
## L'officina: soldi, orologio, reputazione, clienti e lavori aperti. Solo regole e conti, nessun disegno: provata in prova_gioco.gd.
## I guasti vengono da diagnosi.json, i prezzi da listino.json, i tempi da smontaggi.json: niente elenchi qui.

const APRE := 8 * 60
const CHIUDE := 18 * 60
const APERTI := 3          ## Auto in officina nello stesso momento.
const IN_ATTESA := 3       ## Clienti alla porta.
const COLLEGA := 5         ## Minuti per lo strumento, come in DiagnosiAuto.
const COLLAUDO := 15       ## Minuti del giro di prova.
const DIRETTA := 60        ## Minuti per un pezzo che nel gioco non si smonta passo per passo. Stimato.
const RIPOSO := 12         ## Lavori prima che lo stesso guasto possa tornare.
const NOMI := ["Carla", "Marco", "Giulia", "Piero", "Anna", "Tommaso", "Lucia", "Renato", "Sara", "Bruno", "Elena", "Franco", "Marta", "Dario", "Rosa", "Ivano", "Paola", "Nicola", "Teresa", "Fabio"]
const COLORI := ["bianca", "grigia", "rossa", "azzurra", "nera", "verde", "gialla", "blu"]

var soldi := 0.0
var reputazione := 50
var giorno := 1
var minuto := APRE
var fatti := 0
var guadagno := 0.0        ## Di sempre, sui lavori consegnati.
var lavori: Array[Dictionary] = []
var clienti: Array[Dictionary] = []
var movimenti: Array = []  ## [giorno, testo, euro], gli ultimi 30.
var recenti: Array = []    ## Guasti gia' visti da poco.
var prossimo := 1
var visto := {}            ## Avvisi della guida gia' mostrati.
var libero := {}           ## Il lavoro lasciato a meta' in officina libera: {vista, variante, sinistra, passo, viti...}
var caso := RandomNumberGenerator.new()


static func nuova(seme := 0) -> Carriera:
	var c := Carriera.new()
	if seme:
		c.caso.seed = seme
	c.soldi = Listino.stimato("soldi_inizio")
	c.riempi()
	return c


# --- disco ----------------------------------------------------------------------------------------------------------

func in_dati() -> Dictionary:
	return {"soldi": soldi, "reputazione": reputazione, "giorno": giorno, "minuto": minuto, "fatti": fatti, "guadagno": guadagno, "lavori": lavori, "clienti": clienti,
		"movimenti": movimenti, "recenti": recenti, "prossimo": prossimo, "visto": visto, "libero": libero}


## Legge anche dati incompleti o di un gioco con guasti diversi: quello che non torna si lascia fuori, senza fermarsi. `scartati` dice quanti lavori.
static func da_dati(d: Dictionary) -> Carriera:
	var c := Carriera.new()
	c.soldi = _numero(d, "soldi", Listino.stimato("soldi_inizio"))
	c.reputazione = clampi(int(_numero(d, "reputazione", 50)), 0, 100)
	c.giorno = maxi(1, int(_numero(d, "giorno", 1)))
	c.minuto = clampi(int(_numero(d, "minuto", APRE)), APRE, CHIUDE - 1)
	c.fatti = maxi(0, int(_numero(d, "fatti", 0)))
	c.guadagno = _numero(d, "guadagno", 0.0)
	for x in _lista(d, "lavori"):
		var l := _lavoro(x)
		if l.is_empty():
			c.scartati += 1
		else:
			c.lavori.append(l)
	for x in _lista(d, "clienti"):
		var l := _lavoro(x)
		if not l.is_empty():
			c.clienti.append(l)
	c.movimenti = _lista(d, "movimenti").filter(func(m: Variant) -> bool: return m is Array and m.size() == 3)
	c.recenti = _lista(d, "recenti").filter(func(m: Variant) -> bool: return m is String)
	c.prossimo = maxi(int(_numero(d, "prossimo", 1)), (c.lavori + c.clienti).reduce(func(m: int, l: Dictionary) -> int: return maxi(m, l.id + 1), 1))
	c.visto = d.visto if d.get("visto") is Dictionary else {}
	c.libero = d.libero if d.get("libero") is Dictionary else {}
	return c


var scartati := 0


static func _numero(d: Dictionary, k: String, se_manca: float) -> float:
	var v: Variant = d.get(k)
	return float(v) if (v is float or v is int) and is_finite(v) else se_manca


static func _lista(d: Dictionary, k: String) -> Array:
	return d[k] if d.get(k) is Array else []


static func guasto(id: String) -> Dictionary:
	for g in Paziente.dati().guasti:
		if g.id == id:
			return g
	return {}


## Un lavoro riletto dal disco: numeri interi al loro posto, campi mancanti riempiti. Vuoto se il guasto non esiste piu'.
static func _lavoro(x: Variant) -> Dictionary:
	if not x is Dictionary or not x.get("guasto") is String or guasto(x.guasto).is_empty():
		return {}
	var l := _bianco(x.guasto)
	for k: String in l:
		if x.has(k) and typeof(l[k]) == typeof(x[k]):
			l[k] = x[k]
		elif x.has(k) and l[k] is int and x[k] is float:
			l[k] = int(x[k])
	for k: String in l.auto:
		if l.auto[k] is float:
			l.auto[k] = int(l.auto[k])
	var sospetti: Dictionary = Paziente.dati().sospetti
	if l.ordine and not sospetti.has(l.ordine.get("pezzo", "")):
		l.ordine = {}
	if l.montato and not sospetti.has(l.montato):
		l.montato = ""
	l.sbagliati = l.sbagliati.filter(func(s: Variant) -> bool: return sospetti.has(s))
	l.prove = l.prove.filter(func(p: Variant) -> bool: return p is String and not Paziente.scheda_prova(p).is_empty())
	return l


static func _bianco(id_guasto: String) -> Dictionary:
	return {"id": 0, "guasto": id_guasto, "nome": "", "auto": {}, "giorno": 1, "entro": 1, "standard": 60,
		"minuti": 0, "prove": [], "collegato": false, "letti": false,      # diagnosi
		"ordine": {}, "montato": "", "guarito": false, "sbagliati": [], "costi": 0.0, "giuntato": 0.0,  # pezzi; giuntato = euro di materiale, se si e' rifatto il filo invece di cambiare il cablaggio
		"officina": {}, "viti_male": [], "rotte": 0, "collaudato": false}   # smontaggio in corso e collaudo


# --- orologio -------------------------------------------------------------------------------------------------------

func ora() -> String:
	return "%d:%02d" % [minuto / 60, minuto % 60]


## Fa passare il tempo di lavoro. Finita la giornata si riprende la mattina dopo.
func passa(minuti: int) -> void:
	while minuti > 0:
		var resta := CHIUDE - minuto
		if minuti < resta:
			minuto += minuti
			return
		minuti -= resta
		_nuovo_giorno()


func _nuovo_giorno() -> void:
	giorno += 1
	minuto = APRE
	_segna("Spese di officina, giorno %d" % (giorno - 1), -Listino.stimato("spese_giorno"))
	if soldi < 0.0:
		_segna("Interessi sul debito", soldi * Listino.stimato("interesse_giorno"))
	clienti = clienti.filter(func(l: Dictionary) -> bool: return giorno - l.giorno < 3)  # chi aspetta troppo va altrove
	riempi()


func domani() -> void:
	passa(CHIUDE - minuto)


func _segna(testo: String, euro: float) -> void:
	soldi += euro
	movimenti.append([giorno, testo, euro])
	movimenti = movimenti.slice(-30)


# --- clienti --------------------------------------------------------------------------------------------------------

## Minuti che il lavoro dovrebbe prendere: le prove che bastano a trovarlo, piu' lo smontaggio.
static func tempario(g: Dictionary) -> int:
	if _tempi.has(g.id):
		return _tempi[g.id]
	var m := COLLEGA
	for p in g.chiave + g.get("esclude", []):
		m += int(Paziente.scheda_prova(p).minuti)
	_tempi[g.id] = ceili((m + riparazione(g.colpevole)) / 6.0) * 6
	return _tempi[g.id]


static var _tempi := {}


static func riparazione(sospetto: String) -> int:
	return int(strada(sospetto).get("minuti", DIRETTA))


static func strada(sospetto: String) -> Dictionary:
	return Smontaggi.trova(Paziente.dati().sospetti[sospetto].pezzo, sospetto)


## All'inizio lavori corti, poi via via tutti.
func riempi() -> void:
	var occupati: Array = (lavori + clienti).map(func(l: Dictionary) -> String: return l.guasto) + recenti
	var tutti: Array = Paziente.dati().guasti.map(func(g: Dictionary) -> Array: return [tempario(g), g.id])
	tutti.sort()
	var quanti := clampi(int(tutti.size() * (0.25 + 0.03 * fatti)), 8, tutti.size())
	var liberi: Array = tutti.slice(0, quanti).filter(func(x: Array) -> bool: return not x[1] in occupati)
	var porta := IN_ATTESA - (1 if reputazione < 25 else 0)
	while clienti.size() < porta and not liberi.is_empty():
		var x: Array = liberi.pop_at(caso.randi_range(0, liberi.size() - 1))
		var l := _bianco(x[1])
		l.id = prossimo
		prossimo += 1
		l.nome = NOMI[caso.randi_range(0, NOMI.size() - 1)]
		var anno := caso.randi_range(2003, 2012)
		l.auto = {"anno": anno, "km": caso.randi_range(6, 24) * 10000 - caso.randi_range(1, 9999), "colore": COLORI[caso.randi_range(0, COLORI.size() - 1)]}
		l.giorno = giorno
		l.standard = x[0]
		clienti.append(l)


static func vecchia(l: Dictionary) -> bool:
	return l.auto.get("km", 0) >= 150000


## Da una a cinque: quanto e' lungo il lavoro.
static func stelle(l: Dictionary) -> int:
	return 1 + [45, 75, 120, 180].filter(func(m: int) -> bool: return l.standard > m).size()


static func sintomo(l: Dictionary) -> String:
	var g := guasto(l.guasto)
	if g.has("sintomo"):
		return g.sintomo
	for e in Circuito.dati().guasti:
		if e.id == g.get("circuito", ""):
			return e.sintomo
	return ""


func lavoro(id: int) -> Dictionary:
	for l in lavori:
		if l.id == id:
			return l
	return {}


func accetta(id: int) -> bool:
	if lavori.size() >= APERTI:
		return false
	for l in clienti:
		if l.id == id:
			clienti.erase(l)
			l.giorno = giorno
			l.entro = giorno + 1 + l.standard / 120
			lavori.append(l)
			return true
	return false


func rifiuta(id: int) -> void:
	clienti = clienti.filter(func(l: Dictionary) -> bool: return l.id != id)


# --- pezzi ----------------------------------------------------------------------------------------------------------

static func nome_pezzo(sospetto: String) -> String:
	return DiagnosiAuto.nome_di(sospetto)


## Quanto paga l'officina: listino meno lo sconto del ricambista.
static func costo(sospetto: String) -> float:
	return snappedf(Listino.prezzo(Paziente.dati().sospetti[sospetto].pezzo).euro * (1.0 - Listino.stimato("sconto_officina")), 0.01)


## [giorno, minuto]: roba piccola in un'ora e mezza, media in mezza giornata, il resto domattina. Stimato.
func consegna_pezzo(sospetto: String) -> Array:
	var euro: float = Listino.prezzo(Paziente.dati().sospetti[sospetto].pezzo).euro
	var quando := minuto + (90 if euro <= 30.0 else 240 if euro <= 120.0 else 10000)
	return [giorno, quando] if quando < CHIUDE else [giorno + 1, APRE + 30]


func ordina(l: Dictionary, sospetto: String) -> void:
	if l.ordine or l.montato:
		return
	var q := consegna_pezzo(sospetto)
	var euro := costo(sospetto)
	l.ordine = {"pezzo": sospetto, "euro": euro, "giorno": q[0], "minuto": q[1]}
	l.costi += euro
	_segna("%s, per %s" % [nome_pezzo(sospetto), l.nome], -euro)


func arrivato(l: Dictionary) -> bool:
	return not l.ordine.is_empty() and (giorno > l.ordine.giorno or giorno == int(l.ordine.giorno) and minuto >= l.ordine.minuto)


func aspetta(l: Dictionary) -> void:
	while l.ordine and not arrivato(l):
		passa(int(l.ordine.minuto) - minuto if giorno == int(l.ordine.giorno) else CHIUDE - minuto)


## Il pezzo mai montato si rende, ma non al prezzo pagato.
func rendi(l: Dictionary) -> void:
	if l.ordine:
		var euro: float = l.ordine.euro * Listino.stimato("reso")
		l.costi -= euro
		_segna("Reso: %s" % nome_pezzo(l.ordine.pezzo), euro)
		l.ordine = {}


## Il pezzo nuovo e' al suo posto. Se non era lui il difetto resta, e si scopre solo al collaudo.
func monta(l: Dictionary) -> void:
	l.montato = l.ordine.pezzo
	l.guarito = l.montato == guasto(l.guasto).colpevole
	if not l.guarito and not l.montato in l.sbagliati:
		l.sbagliati.append(l.montato)
	l.ordine = {}


## Il filo malato e' stato giuntato durante la diagnosi: niente ricambio, solo un po' di materiale. Resta il collaudo.
func giunta(l: Dictionary, euro: float) -> void:
	l.montato = guasto(l.guasto).colpevole
	l.guarito = true
	l.giuntato = euro
	l.costi += euro
	_segna("Filo, giunti e guaina, per %s" % l.nome, -euro)


# --- fine lavoro ----------------------------------------------------------------------------------------------------

## Smontaggio finito. `viti`: [nome, giudizio] di quelle non a posto; `rotte`: quante si sono spezzate o rovinate.
func rimontata(l: Dictionary, viti: Array, rotte := 0) -> void:
	l.officina = {}
	l.viti_male = viti
	l.rotte = rotte


## Giro di prova. Vero se il difetto e' sparito; se no si torna alla diagnosi.
func collauda(l: Dictionary) -> bool:
	passa(COLLAUDO)
	if l.rotte:
		var euro: float = l.rotte * Listino.stimato("vite_rotta")
		l.costi += euro
		_segna("Viti rotte da rimpiazzare: %d" % l.rotte, -euro)
		l.rotte = 0
	l.collaudato = l.guarito
	l.montato = l.montato if l.guarito else ""
	return l.guarito


## Rifa' le viti segnate dal collaudo: solo tempo.
func rifai_viti(l: Dictionary) -> void:
	passa(4 * l.viti_male.size())
	l.viti_male = []


func tariffa() -> float:
	return Listino.dati().tariffa.valore * (0.85 + 0.3 * reputazione / 100.0)


func ritardo(l: Dictionary) -> int:
	return maxi(0, giorno - l.entro)


## Le righe del conto: [voce, euro]. La somma e' quello che entra; i pezzi sono gia' stati pagati al ricambista.
func conto(l: Dictionary) -> Array:
	var pezzo: float = Listino.prezzo(Paziente.dati().sospetti[guasto(l.guasto).colpevole].pezzo).euro
	if l.giuntato:
		pezzo = snappedf(l.giuntato * 2.0, 0.01)
	var ore: float = l.standard / 60.0
	var righe := [["Manodopera, %s ore a %s" % [Paziente.virgola(ore), Listino.euro(snappedf(tariffa(), 0.01))], snappedf(ore * tariffa(), 0.01)], ["Filo rifatto: materiale" if l.giuntato else nome_pezzo(guasto(l.guasto).colpevole), pezzo]]
	var tardi := mini(ritardo(l), 3)
	if tardi:
		righe.append(["Sconto per %d %s di ritardo" % [ritardo(l), "giorno" if ritardo(l) == 1 else "giorni"], -snappedf((righe[0][1] + pezzo) * 0.1 * tardi, 0.01)])
	if l.viti_male:
		righe.append(["Torna in garanzia: %d %s" % [l.viti_male.size(), "vite da rifare" if l.viti_male.size() == 1 else "viti da rifare"], -minf(15.0 * l.viti_male.size(), 90.0)])
	return righe


func stima_reputazione(l: Dictionary) -> int:
	var perfetto: bool = l.sbagliati.is_empty() and l.viti_male.is_empty() and ritardo(l) == 0
	return (6 if perfetto else 4) - 3 * l.sbagliati.size() - 2 * mini(ritardo(l), 5) - 2 * mini(l.viti_male.size(), 6)


## Il cliente paga e se ne va. {righe, incasso, utile, reputazione}
func consegna(l: Dictionary) -> Dictionary:
	if not l.guarito or not l.collaudato:
		return {}
	var righe := conto(l)
	var incasso: float = righe.reduce(func(s: float, r: Array) -> float: return s + r[1], 0.0)
	var prima := reputazione
	reputazione = clampi(reputazione + stima_reputazione(l), 0, 100)
	_segna("%s paga il conto" % l.nome, incasso)
	fatti += 1
	guadagno += incasso - l.costi
	recenti.append(l.guasto)
	recenti = recenti.slice(-RIPOSO)
	lavori.erase(l)
	return {"righe": righe, "incasso": incasso, "utile": incasso - l.costi, "reputazione": reputazione - prima}


func rinuncia(l: Dictionary) -> void:
	rendi(l)
	reputazione = maxi(0, reputazione - 8)
	lavori.erase(l)
