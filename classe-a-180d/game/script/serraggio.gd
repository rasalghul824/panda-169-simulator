class_name Serraggio
extends RefCounted
## Le regole del lavoro con gli attrezzi: che chiave entra, quanto tira, cosa succede alla vite. Nessun disegno: solo conti, provati in prova_lavoro.gd.
## Dati: res://dati/attrezzi.json e res://dati/lavori.json. Coppie e misure delle viti dalle schede dei pezzi.

const TOLLERANZA := 0.1      ## Buona se entro il 10% della coppia scritta.
const SPEZZA := 2.0          ## Quante volte la coppia giusta prima che la vite si rompa. Stimato.
const SBLOCCO := 1.25        ## Per svitare serve piu' che per stringere. Stimato.
const RUGGINE := 1.5         ## Auto usata, senza sbloccante. Stimato.
const APPENA := 0.3          ## Accostata: gira ancora, ma tocca.
const A_SENTIRE := 5.0       ## Nm: sotto, nessuna dinamometrica misura. Viti piccole nella plastica: basta accostarle.

enum {STRETTA, ALLENTATA, TOLTA, FUORI, IMBOCCATA, ACCOSTATA}

static var _attrezzi := {}
static var _lavori := {}


static func attrezzi() -> Dictionary:
	if _attrezzi.is_empty():
		_attrezzi = JSON.parse_string(FileAccess.get_file_as_string("res://dati/attrezzi.json")).attrezzi
	return _attrezzi


static func lavori() -> Dictionary:
	if _lavori.is_empty():
		_lavori = JSON.parse_string(FileAccess.get_file_as_string("res://dati/lavori.json"))
	return _lavori


static func attrezzo(id: String) -> Dictionary:
	return attrezzi().get(id, {})


static func lunghezza(id: String) -> float:
	return attrezzo(id).quote.lunghezza.valore


## [Nm, da dove]: "manuale" se la scheda lo da' da catalogo, "da confermare", oppure "usuale" quando nessuna fonte lo dice.
static func coppia(id: String, dove := "") -> Array:
	var s: Dictionary = Parte.carica(id).dati.get("serraggi", {})
	if not s.is_empty():
		var c: Dictionary = s[lavori().serraggio.get(dove + "." + id, s.keys()[0])]
		if c.unita == "Nm":
			return [float(c.valore), {"catalogo": "manuale", "misurato": "manuale", "stimato": "usuale"}.get(c.stato, "da confermare")]
	if lavori().usuali.has(id):
		return [float(lavori().usuali[id]), "usuale"]
	var d: float = Parte.carica(id).dati.quote.get("diametro_filetto", {"valore": 8.0}).valore
	for u in lavori().usuali_diametro:
		if d < u[0]:
			return [float(u[1]), "usuale"]
	return [24.0, "usuale"]


## Una vite montata, com'esce di fabbrica.
static func vite(id: String, dove := "", vecchia := false) -> Dictionary:
	var c := coppia(id, dove)
	return {"id": id, "nm": c[0], "fonte": c[1], "coppia": c[0], "stato": STRETTA, "danno": 0.0, "spezzata": false, "vecchia": vecchia, "spruzzata": false, "senza_dinamo": false,
		"angoli": lavori().angoli.get(id, []).size(), "toccata": false}


## Quello che si ha in mano: leva + prolunghe + bussola, oppure una chiave, un attrezzo speciale, o le dita.
static func presa_vuota() -> Dictionary:
	return {"leva": "", "prolunghe": [], "bussola": "", "altra": "", "nm": 20.0}


static func vuole(id: String) -> String:
	var i := Bulloneria.impronta(id)
	return {"esagono": "esagono da %s", "brugola": "esagono incassato da %s", "torx": "Torx T%s", "torx_esterno": "Torx esterno E%s"}[i[0]] % i[1]


## Perche' l'attrezzo non va bene per questa vite; "" se va. `danno` si somma alla vite, `errore` si conta.
static func adatta(v: Dictionary, p: Dictionary) -> Dictionary:
	var no := func(testo: String, danno := 0.0, errore := false) -> Dictionary: return {"testo": testo, "danno": danno, "errore": errore}
	var l := attrezzo(p.leva)
	if l.is_empty():
		return no.call("Mani vuote: apri la cassetta e scegli.")
	if p.leva == "mani":
		return no.call("")
	if l.famiglia == "speciali":
		return no.call("%s non serve su questa vite." % l.nome)
	var id: String = v.id
	var con_chiave: bool = l.famiglia == "chiavi"
	if not con_chiave and p.bussola == "":
		return no.call("Manca la bussola: %s." % vuole(id))
	var t: Dictionary = l if con_chiave else attrezzo(p.bussola)
	if id in lavori().raccordi and not t.get("raccordi", false):
		return no.call("Il tubo passa in mezzo: la bussola non entra. Serve la chiave per raccordi." if not con_chiave else "La bocca aperta prende due spigoli soli e arrotonda il raccordo. Serve la chiave per raccordi, ad anello tagliato.", 0.0 if not con_chiave else 0.35, con_chiave)
	if id in lavori().candele and not t.get("candele", false):
		return no.call("Il corpo della candela è lungo: serve la bussola per candele.")
	if id in lavori().sonde and not (t.get("cava", false) or con_chiave):
		return no.call("Dalla sonda esce il cavo: serve la bussola a cava, o una chiave da 22.")
	var i := Bulloneria.impronta(id)
	var ha: Array = t.impronta
	if ha[0] != i[0]:
		return no.call("Testa sbagliata: qui c'è un %s." % vuole(id))
	var piu: float = ha[1] - i[1]
	var fuori: bool = i[0] in ["esagono", "torx_esterno"]
	if not fuori:  # impronta incassata: l'attrezzo piccolo entra ma balla
		piu = -piu / (5.0 if i[0] == "torx" else 1.0)
	if piu < 0.0:
		return no.call("Non entra: la misura è troppo %s." % ("piccola" if fuori else "grande"))
	if piu > 1.1:
		return no.call("Gira a vuoto: la misura è troppo %s." % ("grande" if fuori else "piccola"))
	if piu > 0.1:
		return no.call("Balla di un millimetro e mangia gli spigoli. FERMATI: cerca la misura giusta.", 0.4, true)
	if l.get("impulsi", false):
		if id in lavori().no_avvitatore:
			return no.call("Qui MAI l'avvitatore: a mano.", 0.0, true)
		if not t.get("impatto", false):
			return no.call("Bussola cromata sull'avvitatore: si spezza e le schegge volano negli occhi. Serve quella nera.", 0.0, true)
		for x in p.prolunghe:
			if attrezzo(x).get("snodo", false):
				return no.call("Snodo a mano sull'avvitatore: si rompe. Toglilo.", 0.0, true)
	var c: Array = lavori().contrasto.get(id, [])
	if c and v.stato != FUORI and (attrezzo(p.altra).get("impronta", []).is_empty() or attrezzo(p.altra).impronta[0] != c[0] or absf(attrezzo(p.altra).impronta[1] - c[1]) > 0.1):
		return no.call("Gira tutto insieme. Con l'altra mano tieni fermo l'altro capo: %s da %d." % ["chiave" if c[0] == "esagono" else "brugola", c[1]])
	return no.call("")


## Quanti Nm servono per smuoverla.
static func sblocco(v: Dictionary) -> float:
	if v.coppia < 1.0:
		return 0.5
	var n: int = lavori().angoli.get(v.id, []).size()
	return v.coppia * (1.0 + n) * SBLOCCO * (RUGGINE if v.vecchia and not v.spruzzata and not v.toccata else 1.0)


static func svita(v: Dictionary, p: Dictionary) -> Dictionary:
	if v.spezzata or v.danno >= 1.0:
		if p.leva == "estrattore_viti":
			return {"ok": true, "testo": "Venuta via. Questa è da buttare: se ne monta una nuova.", "secondi": 240, "errore": false}
		return {"ok": false, "testo": "Testa rovinata: nessuna chiave prende più. Serve l'estrattore per viti, tra gli speciali.", "errore": false}
	var a := adatta(v, p)
	if a.testo:
		v.danno += a.danno
		return {"ok": false, "testo": a.testo + (" Spigoli arrotondati: serve l'estrattore per viti." if v.danno >= 1.0 else ""), "errore": a.errore}
	var l := attrezzo(p.leva)
	if l.has("dinamometrica"):
		return {"ok": false, "testo": "La dinamometrica non si usa per svitare: perde la taratura. Prendi cricchetto o snodato.", "errore": true}
	var serve := sblocco(v)
	if l.coppia_max < serve:
		return {"ok": false, "testo": "Non si muove. " + ("È arrugginita: spruzza lo sbloccante, oppure prendi una leva più lunga." if v.vecchia and not v.spruzzata else "Ci vuole una leva più lunga." if p.leva != "mani" else "Con le dita no: serve una chiave."), "errore": false}
	return {"ok": true, "testo": {"avvitatore": "Fuori in un attimo.", "mani": "Era già libera: viene con le dita."}.get(p.leva, "Sbloccata: un colpo secco, poi gira libera." if serve > 60.0 else "Via."),
		"secondi": 6 if l.get("impulsi", false) else 40 if l.famiglia == "chiavi" else 20, "errore": false}


## Un passo di montaggio: fuori -> imboccata -> accostata -> a coppia -> gradi. `solo_accosta`: la coppia si da' dopo.
static func avvita(v: Dictionary, p: Dictionary, solo_accosta := false) -> Dictionary:
	var esito := func(ok: bool, testo: String, secondi := 0, errore := false) -> Dictionary: return {"ok": ok, "testo": testo, "secondi": secondi, "errore": errore}
	if v.spezzata:
		return esito.call(false, "Si è spezzata: togli il moncone con l'estrattore per viti.")
	if v.stato == FUORI:
		if p.leva == "mani":
			v.stato = IMBOCCATA
			v.coppia = 0.0
			v.angoli = 0
			return esito.call(true, "Imboccata: gira libera per tre giri.", 8)
		return esito.call(false, "Prima si IMBOCCA con le dita: se parte storta, la chiave rovina il filetto.", 0, true)
	if p.leva == "mani":
		return esito.call(false, "Con le dita più di così non va: ora una chiave." if v.stato == IMBOCCATA else "Questa è già accostata.")
	var a := adatta(v, p)
	if a.testo:
		v.danno += a.danno
		return esito.call(false, a.testo, 0, a.errore)
	var l := attrezzo(p.leva)
	var angoli: Array = lavori().angoli.get(v.id, [])
	if l.get("impulsi", false):
		v.stato = ACCOSTATA
		v.coppia = v.nm * (2.6 if Parte.carica(v.id).dati.quote.diametro_filetto.valore < 9.0 else 1.8)
		if v.coppia > v.nm * SPEZZA:
			v.spezzata = true
			return esito.call(true, "SPEZZATA. L'avvitatore non sa quando fermarsi: sulle viti piccole mai, in serraggio.", 10, true)
		return esito.call(true, "Stretta, ma quanto? L'avvitatore non misura. Allentala e rifai con la dinamometrica.", 6, true)
	if v.stato == IMBOCCATA:
		if l.has("dinamometrica"):
			return esito.call(false, "La dinamometrica serve solo per la stretta finale: avvicina prima con cricchetto o giravite.")
		v.stato = ACCOSTATA
		if v.nm < A_SENTIRE:
			v.coppia = v.nm
			return esito.call(true, "Appoggiata: basta così. Regge poca coppia, un quarto di giro in più e si spana.", 18)
		v.coppia = v.nm * APPENA
		return esito.call(true, "Accostata." + (" Basta così: la coppia si dà con l'auto a terra." if solo_accosta else ""), 40 if l.famiglia == "chiavi" else 18)
	if solo_accosta:
		return esito.call(false, "Ferma così: la coppia si dà alla fine, con l'auto a terra.")
	# Accostata: si stringe.
	if p.altra == "goniometro" and angoli:
		if v.coppia < v.nm * (1.0 - TOLLERANZA):
			return esito.call(false, "Prima la coppia col clic, poi i gradi.")
		if l.has("dinamometrica"):
			return esito.call(false, "I gradi si danno con lo snodato o col cricchetto: la dinamometrica farebbe clic e basta.")
		if l.coppia_max < v.nm * (1.5 + v.angoli):
			return esito.call(false, "Troppo dura per questa leva: prendi lo snodato.")
		if v.angoli >= angoli.size():
			v.spezzata = true
			return esito.call(true, "SPEZZATA: i gradi erano già dati. Quante volte si gira va contato, vite per vite.", 60, true)
		v.angoli += 1
		return esito.call(true, "Altri %d gradi. %s" % [angoli[v.angoli - 1], "Finita: questa vite non si riusa." if v.angoli == angoli.size() else "Falle tutte, poi il secondo giro."], 30)
	if l.has("dinamometrica"):
		var d: Array = l.dinamometrica
		if p.nm < d[0] or p.nm > d[1]:
			return esito.call(false, "Questa dinamometrica va da %d a %d Nm." % d)
		for x in p.prolunghe:
			if attrezzo(x).get("snodo", false):
				return esito.call(false, "Con lo snodo la dinamometrica sbaglia: usa una prolunga dritta.", 0, true)
		if v.coppia > p.nm * 1.05:
			return esito.call(true, "Clic subito, senza girare: era già più stretta di così. Va allentata e rifatta.", 5, true)
		var primo: float = lavori().primo_giro.get(v.id, 0.0)
		var subito: bool = primo > 0.0 and v.coppia < primo * 0.9 and p.nm > primo * 1.05
		v.coppia = p.nm
		if v.coppia > v.nm * SPEZZA:
			v.spezzata = true
			return esito.call(true, "SPEZZATA a %s Nm. Rileggi la coppia prima di regolare." % Lavoro.num(p.nm), 30, true)
		if primo > 0.0 and absf(p.nm - primo) < 1.0:
			return esito.call(true, "CLIC a %s Nm. È il primo giro: fallo su tutti, in diagonale. Poi il secondo a %s." % [Lavoro.num(p.nm), Lavoro.num(v.nm)], 20)
		if subito and giusta(v, true):
			return esito.call(true, "CLIC a %s Nm. La coppia è giusta, ma il manuale vuole due giri: prima %s, poi %s. Così il cerchio appoggia piano." % [Lavoro.num(p.nm), Lavoro.num(primo), Lavoro.num(v.nm)], 20)
		return esito.call(true, "CLIC a %s Nm.%s" % [Lavoro.num(p.nm), "" if giusta(v, true) else " Ma la coppia non è quella giusta."] + (" Adesso i gradi: snodato, e goniometro nell'altra mano." if angoli else ""), 20)
	if l.famiglia == "chiavi" and v.senza_dinamo and v.coppia < v.nm * 0.5:
		v.coppia = v.nm
		return esito.call(true, "Stretta a mano ferma. Qui la dinamometrica non arriva: in officina si usa una bocca ad angolo, la zampa di gallina.", 20)
	if v.coppia >= v.nm * 0.5 and l.coppia_max < v.coppia * 1.2:
		return esito.call(false, "Con questa leva di più non viene.")
	v.coppia += v.nm * 0.3
	if v.coppia > v.nm * SPEZZA:
		v.spezzata = true
		return esito.call(true, "SPEZZATA. A occhio si finisce sempre qui: serve la dinamometrica.", 15, true)
	return esito.call(true, "Un altro po', a occhio. Quanti Nm siano non lo sai: per saperlo c'è la dinamometrica.", 10)


static func giusta(v: Dictionary, senza_gradi := false) -> bool:
	return not v.spezzata and absf(v.coppia / v.nm - 1.0) <= TOLLERANZA + 0.001 and (senza_gradi or v.angoli == lavori().angoli.get(v.id, []).size())


## Frase per il collaudo.
static func giudizio(v: Dictionary) -> String:
	if v.spezzata:
		return "spezzata"
	if v.stato in [FUORI, TOLTA]:
		return "manca"
	if v.stato == IMBOCCATA:
		return "solo imboccata: si sfila da sola"
	if v.coppia < v.nm * (1.0 - TOLLERANZA) - 0.01:
		return "lenta: %s Nm invece di %s" % [Lavoro.num(v.coppia), Lavoro.num(v.nm)]
	if v.coppia > v.nm * (1.0 + TOLLERANZA) + 0.01:
		return "troppo stretta: %s Nm invece di %s" % [Lavoro.num(v.coppia), Lavoro.num(v.nm)]
	if v.angoli < lavori().angoli.get(v.id, []).size():
		return "mancano i gradi"
	return "a posto" if v.danno < 0.4 else "a posto, ma coi spigoli rovinati: cambiala"
