class_name Carriera
extends RefCounted
## L'officina: soldi, orologio, reputazione, clienti e lavori aperti. Solo regole e conti, nessun disegno: provata in prova_gioco.gd.
## I guasti vengono da diagnosi.json, i prezzi da listino.json, i tempi da smontaggi.json: niente elenchi qui.

const APRE := 8 * 60
const CHIUDE := 18 * 60
const APERTI := 3          ## Auto in officina nello stesso momento.
const IN_ATTESA := 3       ## Clienti alla porta.
const COLLEGA := 5         ## Minuti per lo strumento, come in DiagnosiAuto.
const COLLAUDO := 15       ## Minuti del giro di prova corto.
const COMPLETA := 40       ## Minuti della prova completa: si rifa' quello che ha descritto il cliente.
const CASI_DA := 6         ## Lavori consegnati prima dei casi difficili (due guasti insieme, o uno che va e viene).
const CASI_QUANTI := 0.2   ## Quanti clienti ne portano uno. Stimato.
const TORNA := 2           ## Giorni prima che torni chi e' ripartito col difetto.
const GAS := 60            ## Minuti di stazione dopo aver aperto il circuito del clima: recupero, vuoto, tenuta, carica. Stimato.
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
var ritorni: Array = []    ## Chi e' ripartito col difetto: [{giorno, lavoro}].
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
	return {"soldi": soldi, "reputazione": reputazione, "giorno": giorno, "minuto": minuto, "fatti": fatti, "guadagno": guadagno, "lavori": lavori, "clienti": clienti, "ritorni": ritorni,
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
	for x in _lista(d, "ritorni"):
		var l := _lavoro(x.get("lavoro")) if x is Dictionary else {}
		if not l.is_empty():
			c.ritorni.append({"giorno": int(_numero(x, "giorno", c.giorno)), "lavoro": l})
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
	if l.caso and DiagnosiAuto.scheda_caso(l.caso).is_empty():
		l.merge({"caso": "", "compare": "", "provate": {}}, true)
	l.riparati = l.riparati.filter(func(s: Variant) -> bool: return s is String and not guasto(s).is_empty())
	l.pezzi = l.pezzi.filter(func(s: Variant) -> bool: return sospetti.has(s))
	l.sbagliati = l.sbagliati.filter(func(s: Variant) -> bool: return sospetti.has(s))
	l.prove = l.prove.filter(func(p: Variant) -> bool: return p is String and not Paziente.scheda_prova(p).is_empty())
	return l


static func _bianco(id_guasto: String) -> Dictionary:
	return {"id": 0, "guasto": id_guasto, "nome": "", "auto": {}, "giorno": 1, "entro": 1, "standard": 60,
		"minuti": 0, "prove": [], "appunti": {}, "misurati": [], "collegato": false, "letti": false,      # diagnosi
		"ordine": {}, "montato": "", "guarito": false, "sbagliati": [], "costi": 0.0, "giuntato": 0.0,  # pezzi; giuntato = euro di materiale, se si e' rifatto il filo invece di cambiare il cablaggio
		"officina": {}, "viti_male": [], "rotte": 0, "collaudato": false, "completo": false,
		"caso": "", "riparati": [], "pezzi": [], "torna": false, "rimborso": "", "compare": "", "provate": {}, "filo": ""}   # casi difficili, clienti tornati; filo = il pezzo di cui si e' rifatto il filo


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
	for l in clienti.duplicate():  # chi aspetta troppo va altrove
		if giorno - l.giorno >= 3:
			rifiuta(l.id)
	for x: Dictionary in ritorni.duplicate():
		if giorno >= x.giorno:
			ritorni.erase(x)
			x.lavoro.id = prossimo
			prossimo += 1
			x.lavoro.giorno = giorno
			clienti.push_front(x.lavoro)
			reputazione = maxi(0, reputazione - 8)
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


## Per un caso difficile: le prove e i lavori di tutti i guasti che restano, piu' il tempo di far comparire il difetto.
static func tempario_di(l: Dictionary) -> int:
	if not l.caso:
		return tempario(guasto(l.guasto))
	var m := 0
	for i: String in restano(l):
		m += tempario(guasto(i)) - (COLLEGA if m else 0)
	var c := DiagnosiAuto.scheda_caso(l.caso)
	if c.has("quando"):
		m += int(DiagnosiAuto.prova_per(c.quando).minuti)
	return ceili(m / 6.0) * 6


## I guasti che l'auto ha ancora.
static func restano(l: Dictionary) -> Array:
	var tutti: Array = DiagnosiAuto.scheda_caso(l.caso).get("guasti", [l.guasto]) if l.caso else [l.guasto]
	return tutti.filter(func(i: String) -> bool: return not i in l.riparati)


static func colpevoli(l: Dictionary) -> Array:
	return restano(l).map(func(i: String) -> String: return guasto(i).colpevole)


static var _tempi := {}


static func riparazione(sospetto: String) -> int:
	return int(strada(sospetto).get("minuti", DIRETTA)) + gas(sospetto)


static func gas(sospetto: String) -> int:
	return GAS if sospetto in RicaricaClima.APRONO else 0


static func strada(sospetto: String) -> Dictionary:
	return Smontaggi.trova(Paziente.dati().sospetti[sospetto].pezzo, sospetto)


## All'inizio lavori corti, poi via via tutti.
func riempi() -> void:
	var occupati: Array = recenti.duplicate()
	for l in lavori + clienti + ritorni.map(func(x: Dictionary) -> Dictionary: return x.lavoro):
		occupati.append_array(restano(l) + ["caso:" + l.caso])
	var difficili: Array = DiagnosiAuto.casi().casi.filter(func(x: Dictionary) -> bool: return not "caso:" + x.id in occupati and not x.get("guasti", [x.get("guasto", "")]).any(func(i: String) -> bool: return i in occupati)) if fatti >= CASI_DA else []
	var tutti: Array = Paziente.dati().guasti.map(func(g: Dictionary) -> Array: return [tempario(g), g.id])
	tutti.sort()
	var quanti := clampi(int(tutti.size() * (0.25 + 0.03 * fatti)), 8, tutti.size())
	var liberi: Array = tutti.slice(0, quanti).filter(func(x: Array) -> bool: return not x[1] in occupati)
	var porta := IN_ATTESA - (1 if reputazione < 25 else 0)
	while clienti.size() < porta and not liberi.is_empty():
		var l: Dictionary
		if difficili and caso.randf() < CASI_QUANTI:
			var d: Dictionary = difficili.pop_at(caso.randi_range(0, difficili.size() - 1))
			var suoi: Array = d.get("guasti", [d.get("guasto", "")])
			l = _bianco(suoi[0])
			l.caso = d.id
			liberi = liberi.filter(func(y: Array) -> bool: return not y[1] in suoi)
			difficili = difficili.filter(func(y: Dictionary) -> bool: return not y.get("guasti", [y.get("guasto", "")]).any(func(i: String) -> bool: return i in suoi))
		else:
			var x: Array = liberi.pop_at(caso.randi_range(0, liberi.size() - 1))
			l = _bianco(x[1])
			difficili = difficili.filter(func(y: Dictionary) -> bool: return not x[1] in y.get("guasti", [y.get("guasto", "")]))
		l.id = prossimo
		prossimo += 1
		l.nome = NOMI[caso.randi_range(0, NOMI.size() - 1)]
		var anno := caso.randi_range(2003, 2012)
		l.auto = {"anno": anno, "km": caso.randi_range(6, 24) * 10000 - caso.randi_range(1, 9999), "colore": COLORI[caso.randi_range(0, COLORI.size() - 1)]}
		l.giorno = giorno
		l.standard = tempario_di(l)
		clienti.append(l)


static func vecchia(l: Dictionary) -> bool:
	return l.auto.get("km", 0) >= 150000


## Da una a cinque: quanto e' lungo il lavoro.
static func stelle(l: Dictionary) -> int:
	return 1 + [45, 75, 120, 180].filter(func(m: int) -> bool: return l.standard > m).size()


static func sintomo(l: Dictionary) -> String:
	if l.get("caso", ""):
		var c := DiagnosiAuto.scheda_caso(l.caso)
		# il secondo guasto si scopre solo dopo il collaudo: appena rimontata l'auto il racconto e' ancora quello di prima
		var cambiato: bool = l.riparati and (l.torna or guasto(l.riparati[-1]).colpevole != l.montato)
		return c.dopo[restano(l)[0]] if cambiato else c.sintomo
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
	if clienti.any(func(l: Dictionary) -> bool: return l.id == id and l.torna):  # era tornato per colpa nostra
		reputazione = maxi(0, reputazione - 6)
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
	if gas(l.montato):
		passa(GAS)
	if l.montato in colpevoli(l):
		_riparato(l)
	elif not l.montato in l.sbagliati:
		l.sbagliati.append(l.montato)
	l.ordine = {}


func _riparato(l: Dictionary) -> void:
	l.pezzi.append(l.montato)
	if l.caso and restano(l).size() > 1:
		l.riparati.append(restano(l).filter(func(i: String) -> bool: return guasto(i).colpevole == l.montato)[0])
		l.guasto = restano(l)[0]
	else:
		l.guarito = true


## Il filo malato e' stato giuntato durante la diagnosi: niente ricambio, solo un po' di materiale. Resta il collaudo.
## Vale anche per la carica del gas rifatta con la stazione: `pezzo` dice quale lavoro.
func giunta(l: Dictionary, euro: float, pezzo := "") -> void:
	var coi_fili := restano(l).filter(func(i: String) -> bool: return guasto(i).has("circuito") or i == "massa_sensori")
	l.montato = pezzo if pezzo else guasto(coi_fili[0] if coi_fili else l.guasto).colpevole
	_riparato(l)
	l.giuntato += euro
	l.filo = l.montato
	l.costi += euro
	_segna("%s, per %s" % ["Gas e olio" if pezzo else "Filo, giunti e guaina", l.nome], -euro)


# --- fine lavoro ----------------------------------------------------------------------------------------------------

## Smontaggio finito. `viti`: [nome, giudizio] di quelle non a posto; `rotte`: quante si sono spezzate o rovinate.
func rimontata(l: Dictionary, viti: Array, rotte := 0) -> void:
	l.officina = {}
	l.viti_male = viti
	l.rotte = rotte


## Giro di prova: "sparito", "resta" (il pezzo era buono) o "meta" (uno dei due guasti c'e' ancora). Negli ultimi due si torna alla diagnosi.
## Il giro corto puo' ingannare: non fa vedere un guasto rimasto, ne' uno che va e viene. Chi consegna cosi' vede tornare il cliente.
func collauda(l: Dictionary, completo := false) -> String:
	passa(COMPLETA if completo and not l.collaudato else COMPLETA - COLLAUDO if completo else COLLAUDO)
	if l.rotte:
		var euro: float = l.rotte * Listino.stimato("vite_rotta")
		l.costi += euro
		_segna("Viti rotte da rimpiazzare: %d" % l.rotte, -euro)
		l.rotte = 0
	l.completo = completo
	var giusto: bool = l.montato in l.pezzi and not l.montato in l.sbagliati
	l.collaudato = l.guarito or not completo and l.caso != "" and (giusto or DiagnosiAuto.scheda_caso(l.caso).has("guasto"))
	if l.collaudato:
		return "sparito"
	var pezzo: String = l.montato
	l.montato = ""
	if giusto:  # l'auto adesso e' un'altra: le misure di prima non valgono piu'
		var prima := Paziente.new("+".join(DiagnosiAuto.scheda_caso(l.caso).guasti))
		for i: String in l.prove:
			l.appunti["Prima di cambiare %s: %s" % [nome_pezzo(pezzo), Paziente.scheda_prova(i).nome]] = prima.prova(i)
		l.merge({"prove": [], "letti": false, "misurati": [], "compare": "", "provate": {}}, true)
	return "meta" if giusto else "resta"


## Rifa' le viti segnate dal collaudo: solo tempo.
func rifai_viti(l: Dictionary) -> void:
	passa(4 * l.viti_male.size())
	l.viti_male = []


func tariffa() -> float:
	return Listino.dati().tariffa.valore * (0.85 + 0.3 * reputazione / 100.0)


func ritardo(l: Dictionary) -> int:
	return maxi(0, giorno - l.entro)


static func _coi_giunti(l: Dictionary, pezzo: String) -> bool:
	return l.giuntato > 0.0 and l.filo in ["", pezzo]


## I pezzi che si sa di aver cambiato per niente: l'ultimo montato si giudica solo dopo il collaudo.
static func per_niente(l: Dictionary) -> Array:
	return l.sbagliati.filter(func(p: String) -> bool: return p != l.montato)


## Le righe del conto: [voce, euro]. La somma e' quello che entra; i pezzi sono gia' stati pagati al ricambista.
func conto(l: Dictionary) -> Array:
	var montati: Array = l.pezzi if l.pezzi else [l.montato] if l.montato else [guasto(l.guasto).colpevole]
	var ore: float = l.standard / 60.0
	if l.caso and l.pezzi and not l.guarito:  # si paga solo quello che si e' fatto
		ore = l.pezzi.reduce(func(s: int, p: String) -> int: return s + riparazione(p), 60) / 60.0
	var righe := [["Manodopera, %s ore a %s" % [Paziente.virgola(ore), Listino.euro(snappedf(tariffa(), 0.01))], snappedf(ore * tariffa(), 0.01)]]
	var pezzo := 0.0
	for p: String in montati:
		var euro: float = snappedf(l.giuntato * 2.0, 0.01) if _coi_giunti(l, p) else Listino.prezzo(Paziente.dati().sospetti[p].pezzo).euro
		righe.append(["Gas e olio" if p == "carica_gas" else "Filo rifatto: materiale" if _coi_giunti(l, p) else nome_pezzo(p), euro])
		pezzo += euro
	if l.torna:
		righe.append(["Era già stata qui: metà manodopera", -snappedf(righe[0][1] / 2.0, 0.01)])
	if l.rimborso:
		righe.append(["Rimborso, era buono: %s" % nome_pezzo(l.rimborso), -Listino.prezzo(Paziente.dati().sospetti[l.rimborso].pezzo).euro])
	var tardi := mini(ritardo(l), 3)
	if tardi:
		righe.append(["Sconto per %d %s di ritardo" % [ritardo(l), "giorno" if ritardo(l) == 1 else "giorni"], -snappedf((righe[0][1] + pezzo) * 0.1 * tardi, 0.01)])
	if l.viti_male:
		righe.append(["Torna in garanzia: %d %s" % [l.viti_male.size(), "vite da rifare" if l.viti_male.size() == 1 else "viti da rifare"], -minf(15.0 * l.viti_male.size(), 90.0)])
	return righe


func stima_reputazione(l: Dictionary) -> int:
	var male := per_niente(l).size()
	var perfetto: bool = male == 0 and l.viti_male.is_empty() and ritardo(l) == 0
	return (6 if perfetto else 4) - 3 * male - 2 * mini(ritardo(l), 5) - 2 * mini(l.viti_male.size(), 6)


## Chi riparte col difetto torna tra due giorni, col lavoro che resta.
func _tornera(l: Dictionary) -> void:
	var n := _bianco(restano(l)[0])
	n.merge({"nome": l.nome, "auto": l.auto.duplicate(), "caso": l.caso, "riparati": l.riparati.duplicate(), "torna": true, "rimborso": "" if l.pezzi else l.montato}, true)
	n.standard = tempario_di(n)
	ritorni.append({"giorno": giorno + TORNA, "lavoro": n})


## Il cliente paga e se ne va. {righe, incasso, utile, reputazione}
func consegna(l: Dictionary) -> Dictionary:
	if not l.collaudato:
		return {}
	var righe := conto(l)
	var incasso: float = righe.reduce(func(s: float, r: Array) -> float: return s + r[1], 0.0)
	var prima := reputazione
	reputazione = clampi(reputazione + stima_reputazione(l), 0, 100)
	_segna("%s paga il conto" % l.nome, incasso)
	fatti += 1
	guadagno += incasso - l.costi
	if not l.guarito:
		_tornera(l)
	recenti.append_array(["caso:" + l.caso] + DiagnosiAuto.scheda_caso(l.caso).get("guasti", [l.guasto]) if l.caso else [l.guasto])
	recenti = recenti.slice(-RIPOSO)
	lavori.erase(l)
	return {"righe": righe, "incasso": incasso, "utile": incasso - l.costi, "reputazione": reputazione - prima}


func rinuncia(l: Dictionary) -> void:
	rendi(l)
	reputazione = maxi(0, reputazione - 8)
	lavori.erase(l)
