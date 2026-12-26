class_name RiparaFilo
extends RefCounted
## Taglio e giunta di un filo: solo i conti. Ogni scelta cambia gli ohm del filo o lascia un difetto, e il collaudo li trova.
## Fili, sezioni, limiti e fonti in res://dati/cavi.json. La vista e' BancoCavi.

const FASI := ["batteria", "taglio", "filo", "guaina", "spela", "giunto", "tira", "scalda", "fissa", "collauda"]
const APERTO := 1e9
const CALDO := [8.0, 16.0]   ## Secondi di aria calda: sotto non sigilla, sopra brucia.

static var _dati := {}

var cavo := {}
var guasto := ""             ## "" = filo sano, "marcio", "rotto", "corto"
var fase := 0
var batteria := true
var scintille := 0
var tagliato := false
var tolto := 0.0             ## mm tolti da ogni parte del punto rotto.
var intero := false          ## Filo nuovo da capo a capo.
var sezione := 0.0
var guaina := false
var spela := 0.0
var tacca := 0.0
var giunto := ""             ## rosso, blu, giallo, stagno, attorcigliato
var sede := ""               ## Sede della pinza.
var tirato := false
var scaldato := 0.0
var fissato := ""            ## fascette, libero


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/cavi.json"))
	return _dati


static func scheda(id: String) -> Dictionary:
	for c: Dictionary in dati().cavi:
		if c.id == id:
			return c
	return {}


## Che cosa ha il filo sull'auto che c'e' sul ponte.
static func malato(id: String, paz: Paziente) -> String:
	if id == "A54":
		return "rotto" if paz.guasto.get("id", "") == "massa_sensori" else ""
	var g := paz.circuito.guasto
	if g.is_empty():
		return ""
	if g.effetto.has("corto"):
		return "corto" if g.effetto.corto[0] == scheda(id).nodi[0] else ""
	if g.colpevole != id:
		return ""
	return "rotto" if g.effetto.get("r", 0.0) >= APERTO else "marcio"


func _init(id: String, paz: Paziente) -> void:
	cavo = scheda(id)
	guasto = malato(id, paz)


static func mohm(sez: float) -> float:
	return dati().mohm_m[str(sez).trim_suffix(".0")]


## "0,75": Lavoro.num si ferma al primo decimale.
static func mmq(sez: float) -> String:
	return str(sez).trim_suffix(".0").replace(".", ",")


## Quanto rame va tolto da ogni parte: il verde corre sotto la guaina, un taglio netto no.
func serve() -> float:
	return dati().gioco.verde_mm if guasto == "marcio" or guasto == "rotto" and not cavo.get("piega", false) else 10.0 if guasto else 0.0


func rame_lucido() -> bool:
	return intero or tolto >= serve()


# --- azioni: ognuna torna quello che si vede o si sente -------------------------------------------------------------

func taglia(mm: float) -> String:
	if batteria:
		scintille += 1
		return "ZAC, e una scintilla: il tronchese ha unito il filo alla scocca. Prima si stacca la batteria."
	tolto = maxf(tolto, mm)
	tagliato = true
	sezione = 0.0
	return "Rame lucido, trefoli rossi e puliti: da qui si può giuntare." if rame_lucido() else "Il rame è ancora verde e nero. Una giunta qui sarebbe marcia da nuova: taglia più indietro."


func scegli(sez: float) -> void:
	sezione = sez
	spela = 0.0
	giunto = ""


func spellato(mm: float, quale_tacca: float) -> String:
	if quale_tacca > sezione:
		return "La tacca è troppo larga: scivola sulla plastica e non toglie niente."
	spela = mm
	tacca = quale_tacca
	if tacca < sezione:
		return "Sul pavimento ci sono dei trefoli: la tacca piccola ha tagliato anche il rame."
	var giusta: Array = dati().spelatura_mm
	return "Pochi millimetri: nel giunto entra poco rame." if mm < giusta[0] else "Troppo: resterà rame scoperto fuori dal giunto." if mm > giusta[1] else "Pulito: tutti i trefoli interi."


func unisci(come: String, quale_sede := "") -> String:
	var campo: Array = dati().giunti.get(come, [])
	if campo and sezione > campo[1]:
		return "Non entra: il giunto %s arriva a %s mm²." % [come, mmq(campo[1])]
	giunto = come
	sede = quale_sede
	tirato = false
	match come:
		"stagno":
			return "Lo stagno cola lucido tra i trefoli."
		"attorcigliato":
			return "Due giri di rame, un giro di nastro. Fatto in un attimo."
	return "Il cricchetto scatta e si apre." if sede == come else "La sede non è la sua: il giunto è schiacciato %s." % ("a metà" if ["rosso", "blu", "giallo"].find(sede) > ["rosso", "blu", "giallo"].find(come) else "e quasi tagliato")


func _tiene() -> bool:
	if giunto == "stagno":
		return rame_lucido()
	var campo: Array = dati().giunti.get(giunto, [])
	return campo != [] and sede == giunto and sezione >= campo[0] and spela >= dati().spelatura_mm[0] and tacca == sezione


func tira() -> String:
	tirato = true
	return "Tiene. Tiri forte e non si muove niente." if _tiene() else "Si sfila! Meglio adesso che in autostrada. Rifai la giunta."


func scalda(secondi: float) -> String:
	scaldato = secondi
	if not guaina:
		return "Non c'è niente da scaldare: la guaina andava infilata prima di giuntare."
	return "La guaina è ancora larga: l'acqua entra." if secondi < CALDO[0] else "Fuma e si buca: troppo calore." if secondi > CALDO[1] else "Si stringe, e dai bordi esce un filo di colla: è sigillata."


# --- risultato ------------------------------------------------------------------------------------------------------

## Ohm del filo com'e' adesso.
func ohm() -> float:
	if tagliato and giunto == "":
		return APERTO
	if not tagliato:
		return cavo.lunghezza * mohm(cavo.sezione) / 1000.0
	var k: Dictionary = dati().gioco.ohm
	var uno := 0.0
	if giunto in ["stagno", "attorcigliato"]:
		uno = k[giunto]
	else:
		var campo: Array = dati().giunti[giunto]
		uno = k.largo if sezione < campo[0] else k.schiacciato_male if sede != giunto else k.buono
		uno += k.corto_di_spelatura if spela < dati().spelatura_mm[0] else 0.0
	uno += (0.0 if rame_lucido() else k.verde) + (k.fili_tagliati if tacca < sezione else 0.0)
	var nuovo: float = cavo.lunghezza if intero else tolto * 2.0 / 1000.0
	return (nuovo * mohm(sezione) + (cavo.lunghezza - nuovo) * mohm(cavo.sezione)) / 1000.0 + 2.0 * uno


## Tutto quello che non va, dal piu' grave. Vuoto = lavoro da officina.
func difetti() -> Array:
	var out := []
	if not rame_lucido():
		out.append("Hai giuntato rame verde: la giunta scalda e continua a marcire.")
	if giunto == "attorcigliato":
		out.append("Fili attorcigliati e nastro: tiene una settimana. Con le vibrazioni si allenta.")
	elif not _tiene():
		out.append("La giunta si sfila tirando.")
	if tacca < sezione and giunto:
		out.append("Trefoli tagliati spelando: lì passa meno corrente, e il filo si spezza.")
	if sezione < cavo.sezione:
		out.append("Filo più sottile dell'originale: scalda, e il fusibile non lo protegge più.")
	if giunto == "stagno" and cavo.get("piega", false):
		out.append("Stagno in un soffietto: lo rende rigido, e si spezza accanto alla giunta.")
	if not guaina:
		out.append("Giunta scoperta: con l'acqua torna verde.")
	elif scaldato < CALDO[0]:
		out.append("Guaina non sigillata.")
	elif scaldato > CALDO[1]:
		out.append("Guaina bruciata.")
	if spela > dati().spelatura_mm[1]:
		out.append("Rame scoperto fuori dal giunto.")
	if fissato != "fascette":
		out.append("Filo lasciato libero: sfrega e si consuma di nuovo.")
	return out


func minuti() -> int:
	return int(dati().gioco.minuti_intero if intero else dati().gioco.minuti)


func euro() -> float:
	return dati().gioco.euro_intero if intero else dati().gioco.euro


## Volt che il filo si mangia col suo circuito in funzione. Fatta sul circuito vero, con gli ohm di adesso.
func caduta(id_guasto: String, riparati: Dictionary) -> float:
	if cavo.id == "A54":
		return minf(4.7, cavo.ampere * ohm() + 0.005)
	var c := Circuito.new(id_guasto)
	var r := riparati.duplicate()
	r[cavo.id] = ohm()
	applica(c, r)
	c.comanda(cavo.comandi)
	return absf(c.v(cavo.nodi[0], cavo.nodi[1]))


## Mette in un circuito i fili tagliati o rifatti: {id: ohm}.
static func applica(c: Circuito, riparati: Dictionary) -> void:
	for id: String in riparati:
		if c.e.has(id):
			c.e[id].r = riparati[id]
		var s := scheda(id)
		if c.e.has("corto") and s.nodi and c.guasto.effetto.corto[0] == s.nodi[0]:
			c.e.corto.r = APERTO  # il punto che toccava la lamiera e' stato tolto
			c.bruciati.clear()
	c.calcola()


## Col filo di nuovo buono spariscono anche i difetti che ne venivano: pressione bassa, sensori impazziti.
static func guarisci(id: String, paz: Paziente) -> void:
	if malato(id, paz):
		for k: String in paz.guasto.get("p", {}):
			paz.p[k] = Paziente.dati().sano[k]


## Un passo fatto a regola d'arte, per le lezioni.
func fai_bene(quale: String) -> void:
	match quale:
		"batteria":
			batteria = false
		"taglio":
			taglia(maxf(serve(), 10.0))
		"filo":
			scegli(cavo.sezione)
		"guaina":
			guaina = true
		"spela":
			spellato(8.0, sezione)
		"giunto":
			var come := "rosso" if sezione <= 1.5 else "blu" if sezione <= 2.5 else "giallo"
			unisci(come, come)
		"tira":
			tira()
		"scalda":
			scalda(12.0)
		"fissa":
			fissato = "fascette"
		"collauda":
			batteria = true


## La fase e' stata fatta (bene o male).
func fatta(quale: String) -> bool:
	return {"batteria": not batteria or fase > 0, "taglio": tagliato, "filo": sezione > 0.0, "guaina": guaina or fase > 3, "spela": spela > 0.0, "giunto": giunto != "", "tira": tirato, "scalda": scaldato > 0.0 or fase > 7, "fissa": fissato != "", "collauda": fase == 9 and batteria}[quale]
