class_name Segnali
extends RefCounted
## Le tensioni e le correnti che cambiano nel tempo, calcolate dallo stato dell'auto (Paziente): un guasto cambia l'onda senza che nessuno la disegni.
## Punti in res://dati/strumenti.json. Angoli in gradi di albero motore, zero = scoppio del cilindro 1; ordine 1-3-4-2.

const SCOPPIO := {1: 0.0, 3: 180.0, 4: 360.0, 2: 540.0}
const ORDINE := [1, 3, 4, 2]
const BUCO := 246.0          ## Dove passano i due denti che mancano: 114 gradi prima dello scoppio 1-4 (manuale Fiat).
const DENTE := 18.0          ## Un dente di cinghia, in gradi di albero motore (stimato: puleggia da 20).
const RISCONTRI := [[30.0, 120.0], [230.0, 60.0], [390.0, 60.0], [560.0, 120.0]]  ## Impulsi del sensore di fase: inizio e larghezza, stimati.
const AVVIO := 250.0         ## Giri in avviamento.
const BIT := 0.02            ## ms per bit a 50 kbit/s: la B-CAN e' una rete lenta.
const SOSPESA := 4.7          ## Volt dei fili dei sensori quando la loro massa comune e' spezzata.
const DENTRO := 2200.0       ## Ohm della resistenza con cui la centralina alimenta il sensore dell'acqua (stimata).
const RUOTE := {"abs_ad": "ruota davanti destra", "abs_as": "ruota davanti sinistra", "abs_pd": "ruota dietro destra", "abs_ps": "ruota dietro sinistra"}

static var _dati := {}

var paz: Paziente
var stato := "fermo"         ## fermo, mar, avvio, minimo, alto
var giri := 0.0
var gas_mosso := false
var scanner := false         ## Lo scanner sta interrogando la centralina.
var acceso := false
var gira := false
var m := {}
var volt := {}
var ampere := {}
var p := {}
var _muto_giri := false
var _muta_rete := false
var _sveglia := false        ## La centralina motore e' alimentata.
var _grado := 0.0            ## Gradi al ms.
var _anticipo := 8.0
var _spenti := {}
var _calda := true


static func dati() -> Dictionary:
	if _dati.is_empty():
		_dati = JSON.parse_string(FileAccess.get_file_as_string("res://dati/strumenti.json"))
	return _dati


static func punto(id: String) -> Dictionary:
	for d: Dictionary in dati().punti:
		if d.id == id:
			return d
	return {}


## Fotografa l'auto in uno stato. "avvio" = motorino che gira e motore che non parte, perche' il sensore di giri viene ignorato.
func prepara(di: Paziente, nuovo: String, caldo := true) -> Segnali:
	paz = di
	stato = nuovo
	p = di.p
	_calda = caldo
	var c := di.circuito
	_muto_giri = c.e.K46.get("muto", false)
	_muta_rete = c.e.CANc.get("muto", false)
	if nuovo == "avvio":
		di.metti("fermo", caldo)
		var era: Variant = c.e.K46.get("muto")
		c.e.K46.muto = true
		c.comanda({"chiave": 2})
		gira = c.gira
		_foto(c)
		if era == null:
			c.e.K46.erase("muto")
		else:
			c.e.K46.muto = era
		acceso = false
		giri = AVVIO if gira else 0.0
		m = {}
	else:
		di.metti(nuovo, caldo)
		acceso = di.acceso
		gira = acceso
		m = di.motore() if acceso else {}
		giri = m.giri if acceso else 0.0
		_foto(c)
	di.metti("fermo")
	_grado = giri * 6.0 / 1000.0
	_anticipo = (28.0 if nuovo == "alto" else 8.0) if acceso else 5.0
	return self


func _foto(c: Circuito) -> void:
	volt = c.volt
	ampere = c.ampere
	_sveglia = c.chiusi.M10r
	_spenti = {"alternatore": c.e.A10.get("spento", false)}


func v(a: String, b := "31") -> float:
	return volt[a] - volt[b]


func _rumore(t: float, quanto: float) -> float:
	var x := sin(t * 1271.13 + 3.1) * 43758.547
	return (x - floorf(x) - 0.5) * quanto


## Tensione di un filo della spina rispetto al meno della batteria. `filo` = riga di `fili` in strumenti.json.
func filo(id: String, quale: int, t: float) -> float:
	match punto(id).fili[quale][3]:
		"segnale":
			return valore(id, t)
		"cinque":
			return (5.0 if _sveglia else 0.0) + _rumore(t, 0.01)
		"dodici":
			return (v("a4") if id.begins_with("abs") else v("k1") if id in ["sonda_monte", "sonda_valle", "vapori"] else v("j1")) + _rumore(t, 0.04)
		"massa":
			return (0.01 if p.massa_sensori or not _sveglia else SOSPESA) + _rumore(t, 0.01)
		"scalda":  # la centralina chiude a massa il riscaldatore a motore acceso
			var k: float = ampere.K17 if id == "sonda_monte" else ampere.K18
			return (0.3 if k > 0.3 else v("k1")) + _rumore(t, 0.04)
	return _rumore(t, 0.01)


## Valore del punto al tempo t (ms). `passo` = ms tra due colonne dello schermo: un picco stretto dura almeno quello, o non si vedrebbe.
func valore(id: String, t: float, passo := 0.0) -> float:
	if id.begins_with("n:"):
		return v(id.substr(2)) + _rumore(t, 0.03) + (_ripple(t) if acceso else 0.0)
	match id:
		"giri":
			return _giri(t)
		"fase":
			return _fase(t)
		"bobina14":
			return _bobina(t, 0.0, [1, 4], passo)
		"bobina23":
			return _bobina(t, 180.0, [2, 3], passo)
		"carica14":
			return _carica(t)
		"detonazione":
			return _battito(t)
		"iniettore1", "iniettore2", "iniettore3", "iniettore4":
			return _iniettore(t, int(id[-1]), passo)
		"pompa":
			return _pompa(t)
		"vapori":
			if ampere.L10 < 0.1 and absf(v("k1")) < 6.0:
				return _rumore(t, 0.05)
			if not acceso or not _regola():
				return v("k1") + _rumore(t, 0.05)
			return (v("k1") if fmod(t, 100.0) > (12.0 if stato == "minimo" else 45.0) else 0.3) + _rumore(t, 0.05)
		"sonda_monte":
			return _sonda(t)
		"sonda_valle":
			if not _regola() or ampere.K18 < 0.3:
				return 0.45 + _rumore(t, 0.006)
			return _sonda(t) if p.valle == "oscilla" else 0.65 + 0.02 * sin(t / 900.0) + _rumore(t, 0.006)
		"acqua":
			if not _sveglia:
				return _rumore(t, 0.02)
			return (SOSPESA if not p.massa_sensori else 5.0 * paz.ohm_a(_calda) / (paz.ohm_a(_calda) + DENTRO)) + _rumore(t, 0.01)
		"map":
			return _map(t)
		"farfalla":
			return _farfalla(t)
		"minimo":
			return _passi(t)
		"can_h", "can_l":
			return _rete(t, id == "can_h")
		"linea_k":
			return _linea_k(t)
		"batteria":
			return v("30", "0") + _rumore(t, 0.03) + (_ripple(t) if acceso else -0.9 * _sforzo(t) if gira else 0.0)
		"ondulazione":
			return _ripple(t) + _rumore(t, 0.01)
		"avvio":
			return _avvio(t)
	if RUOTE.has(id):
		return _ruota(t, id)
	return 0.0


# --- rotazione ------------------------------------------------------------------------------------------------------

func _giri(t: float) -> float:
	if _muto_giri or _grado == 0.0:
		return _rumore(t, 0.04)
	var alto: float = 0.01085 * giri * p.segnale_giri
	var x := fposmod(t * _grado - BUCO + 6.0, 360.0)
	if x < 12.0:  # i due denti che mancano: una mezza onda lenta
		return -alto * 0.45 * sin(PI * x / 12.0) + _rumore(t, 0.04)
	var a := alto * (1.25 if x < 18.0 else 1.0)
	if p.segnale_giri < 0.5:  # limatura sulla punta: denti irregolari
		a *= 0.7 + 0.5 * absf(sin(floorf(x / 6.0) * 2.39))
	return a * sin(TAU * x / 6.0) + _rumore(t, 0.04 + 0.02 * alto)


func _fase(t: float) -> float:
	if not p.massa_sensori and _sveglia:
		return SOSPESA + _rumore(t, 0.02)
	if p.fase_muta or not _sveglia:
		return _rumore(t, 0.03)
	var su := false
	if _grado > 0.0 and p.denti < 5:  # con la cinghia rotta la camma e' ferma
		var x := fposmod(t * _grado - DENTE * p.denti, 720.0)
		su = RISCONTRI.any(func(r: Array) -> bool: return x >= r[0] and x < r[0] + r[1])
	return (4.8 if su else 0.2) + _rumore(t, 0.05)


# --- accensione -----------------------------------------------------------------------------------------------------

func _accende() -> bool:
	return gira and _sveglia and not _muto_giri and not _muta_rete and (acceso or p.segnale_giri >= 0.3)


## ms passati dall'ultima scintilla della coppia (gradi dello scoppio: 0 o 180).
func _da_scintilla(t: float, dove: float) -> float:
	return fposmod(t * _grado - dove + _anticipo, 360.0) / _grado


func _bobina(t: float, dove: float, coppia: Array, passo: float) -> float:
	var rete := v("j1")
	if coppia.all(func(c: int) -> bool: return p.scintilla[c - 1] == 0):
		return _rumore(t, 0.3)  # primario interrotto: dalla parte della centralina non arriva niente
	if rete < 6.0 or not _accende():
		return rete + _rumore(t, 0.3)
	var giro := 360.0 / _grado
	var x := _da_scintilla(t, dove)
	if giro - x < 3.5:
		return 0.9 + 0.35 * (3.5 - giro + x) + _rumore(t, 0.3)  # si carica
	var picco := 320.0
	var brucia := 1.3
	var gradino := 38.0
	if p.scintilla_debole:  # elettrodi lontani: serve piu' tensione e ne resta meno per bruciare
		picco = 400.0
		brucia = 0.6
		gradino = 58.0
	elif int(p.candela_crepata) in coppia:  # la scintilla scappa lungo la crepa
		picco = 130.0
		brucia = 2.3
		gradino = 24.0
	elif coppia.any(func(c: int) -> bool: return p.compressione[c - 1] < 5.0):  # poca pressione: scocca facile
		picco = 230.0
		brucia = 1.7
	if x < maxf(0.06, passo):
		return picco
	if x < brucia:
		return gradino * (1.0 + 0.25 * exp(-x / 0.15)) + 6.0 * x / brucia + _rumore(t, 3.0)
	var dopo := x - brucia
	return rete + 24.0 * exp(-dopo / 0.35) * cos(TAU * dopo / 0.28) + _rumore(t, 0.3)


func _carica(t: float) -> float:
	if v("j1") < 6.0 or not _accende() or p.scintilla[0] == 0 and p.scintilla[3] == 0:
		return _rumore(t, 0.05)
	var dopo := _da_scintilla(t, 0.0) - 360.0 / _grado + 3.5
	return v("j1") / 0.85 * (1.0 - exp(-dopo / 5.0)) + _rumore(t, 0.05) if dopo > 0.0 else _rumore(t, 0.05)


func _battito(t: float) -> float:
	if p.battito_muto or not acceso:
		return _rumore(t, 1.0)
	var x := fposmod(t * _grado - 12.0, 180.0) / _grado
	var chi: int = ORDINE[int(fposmod(t * _grado - 12.0, 720.0) / 180.0)]
	var forza := (30.0 + giri / 60.0) * (0.25 if chi in paz.mancano() else 1.0)
	return forza * exp(-x / 1.4) * sin(TAU * x * 6.5) + _rumore(t, 6.0)


# --- iniezione ------------------------------------------------------------------------------------------------------

func _iniettore(t: float, chi: int, passo: float) -> float:
	var rete := v("j1")
	if p.iniettori[chi - 1] == 0:
		return _rumore(t, 0.1)
	if rete < 6.0 or not _accende():
		return rete + _rumore(t, 0.08)
	var tempo: float = m.tempo if acceso else 6.0
	var x := fposmod(t * _grado - SCOPPIO[chi] - 300.0, 720.0) / _grado
	if x < tempo:
		return 0.4 + _rumore(t, 0.08)
	x -= tempo
	if x < maxf(0.08, passo):
		return 62.0
	return rete + 40.0 * exp(-x / 0.22) - 2.5 * exp(-pow((x - 1.0) / 0.12, 2.0)) + _rumore(t, 0.08)


func _pompa(t: float) -> float:
	var a: float = ampere.N40
	if a < 0.5:
		return _rumore(t, 0.05)
	var lamella := t * 0.55
	var quale := int(lamella) % 8
	var fiacca := 0.45 if p.pressione < 3.0 and quale == 5 else 1.0
	return a * (0.92 + 0.14 * absf(sin(PI * lamella)) * fiacca - (0.13 if fiacca < 1.0 else 0.0)) + _rumore(t, 0.08)


# --- aria -----------------------------------------------------------------------------------------------------------

func _regola() -> bool:
	return acceso and m.get("chiusa", false)


func _sonda(t: float) -> float:
	if not _regola():
		return 0.45 + _rumore(t, 0.006)
	if absf(m.correzione) >= Paziente.LIMITE - 0.5:  # non riesce piu' a correggere
		return (0.09 if m.correzione > 0.0 else 0.86) + _rumore(t, 0.02)
	if p.sonda == "lenta":
		return 0.45 + 0.15 * sin(TAU * t / 2900.0) + _rumore(t, 0.008)
	var giro := 380.0 if stato == "alto" else 1050.0
	return 0.45 + 0.36 * tanh(3.2 * sin(TAU * t / giro)) + _rumore(t, 0.012)


func _map(t: float) -> float:
	if v("m16") < 6.0:
		return _rumore(t, 0.02)
	if not p.massa_sensori:
		return SOSPESA + _rumore(t, 0.02)
	var mbar: float = m.collettore if acceso else 1013.0 + p.map_piu - (25.0 if gira else 0.0)
	if gira:
		var a := fposmod(t * _grado - 360.0, 720.0)
		var chi: int = ORDINE[int(a / 180.0)]
		mbar -= (16.0 if acceso else 9.0) * sin(PI * fmod(a, 180.0) / 180.0) * clampf(p.compressione[chi - 1] / 12.0, 0.05, 1.1)
	return clampf(4.5 * mbar / 1013.0 + 0.1, 0.0, 4.95) + _rumore(t, 0.012)


func _farfalla(t: float) -> float:
	if v("m16") < 6.0:
		return _rumore(t, 0.02)
	if not p.massa_sensori:
		return SOSPESA + _rumore(t, 0.02)
	var gas := 0.1 if stato == "alto" and acceso else 0.0
	if gas_mosso:
		gas = 1.0 - absf(fmod(t, 4000.0) / 2000.0 - 1.0)
	if p.farfalla_salta and (gas > 0.10 and gas < 0.13 or gas > 0.17 and gas < 0.185 or gas == 0.1 and fmod(t, 370.0) < 40.0):
		return 0.08 + _rumore(t, 0.2)
	return 0.5 + 4.0 * gas + _rumore(t, 0.015)


func _passi(t: float) -> float:
	var rete := v("30")
	if not _sveglia:
		return _rumore(t, 0.05)
	if not acceso:
		return rete + _rumore(t, 0.05)
	var muove: bool = p.attuatore_bloccato or m.passi < 5.0 or fmod(t, 1400.0) < 90.0
	return (rete if not muove or fmod(t, 16.0) < 8.0 else 0.4) + _rumore(t, 0.08)


# --- reti e ruote ---------------------------------------------------------------------------------------------------

## Un messaggio ogni 10 ms, lungo circa 110 bit. I bit li sceglie un conto fisso, cosi' i due fili dicono la stessa cosa.
## Rete lenta: a riposo un filo sta a 0 e l'altro a 5 volt; chi parla li porta a 3,6 e 1,4.
func _rete(t: float, alto: bool) -> float:
	if not _sveglia:
		return _rumore(t, 0.02)
	var quale := floorf(t / 10.0)
	var bit := floorf((t - quale * 10.0) / BIT)
	var parla := false
	if bit < 112.0 and not _muta_rete:  # rete interrotta: nessuno risponde, i fili restano a riposo
		var x := sin(bit * 12.9898 + quale * 78.233) * 43758.5453
		parla = bit < 1.0 or x - floorf(x) > 0.5
	return ((3.6 if alto else 1.4) if parla else 0.0 if alto else 5.0) + _rumore(t, 0.06)


func _linea_k(t: float) -> float:
	var su := v("o1")
	if su < 9.0:
		return _rumore(t, 0.05)
	if not scanner or v("15") < 6.0:
		return su + _rumore(t, 0.05)
	var x := fmod(t, 60.0)
	var domanda := x < 6.0
	var risponde := x > 26.0 and x < 44.0 and _sveglia and not _muta_rete
	if domanda or risponde:
		var y := sin(floorf(x / 0.096) * 7.77 + floorf(t / 60.0)) * 9973.1
		if y - floorf(y) > 0.5:
			return 0.4 + _rumore(t, 0.05)
	return su + _rumore(t, 0.05)


func _ruota(t: float, id: String) -> float:
	if v("a4") < 9.0 or v("15") < 6.0:
		return _rumore(t, 0.02)
	var y := t * 0.028  # la ruota girata a mano: circa mezzo giro al secondo
	var su := y - floorf(y) > 0.5
	if p.abs == RUOTE[id]:
		if id.begins_with("abs_p"):  # filo spezzato nel cavo: sparisce del tutto, a tratti
			return (1.5 if su else 0.75) + _rumore(t, 0.03) if fmod(t, 900.0) < 260.0 else _rumore(t, 0.04)
		su = su and int(y) % 5 != 2  # limatura sulla punta: denti persi
	return (1.5 if su else 0.75) + _rumore(t, 0.03)


# --- corrente -------------------------------------------------------------------------------------------------------

func _ripple(t: float) -> float:
	if not acceso or _spenti.alternatore:
		return 0.0
	var gobba := t * giri * 2.6 / 60000.0 * 36.0  # puleggia 2,6 volte piu' veloce, sei poli, sei gobbe
	var x := absf(sin(PI * gobba)) - 0.64
	if p.ondulazione > 0.1 and int(gobba) % 6 < 2:
		return -p.ondulazione * 0.75 * sin(PI * fmod(gobba, 6.0) / 2.0)
	return x * minf(p.ondulazione * 1.2, 0.18)


## Quanto fatica il motorino: 1 = compressione piena. Il punto piu' duro e' poco prima dello scoppio.
func _sforzo(t: float) -> float:
	if giri == 0.0:
		return 0.0
	var a := fposmod(t * _grado + 90.0, 720.0)
	var chi: int = ORDINE[int(a / 180.0)]
	return pow(sin(PI * fmod(a, 180.0) / 180.0), 2.0) * p.compressione[chi - 1] / 12.0


func _avvio(t: float) -> float:
	var a: float = ampere.A20m
	if stato != "avvio" or a < 1.0:
		return _rumore(t, 1.0)
	if not gira:
		return a + _rumore(t, 3.0)  # inchiodato: corrente ferma
	return a * (0.55 + 0.55 * _sforzo(t)) + _rumore(t, 5.0)


# --- quello che ne ricava un multimetro -----------------------------------------------------------------------------

## [media, efficace della parte alternata, frequenza in Hz]. Guarda una finestra abbastanza lunga per i segnali lenti.
## `rosso` e `nero` = fili della spina su cui stanno i puntali; -1 = il filo del segnale, -2 = il meno della batteria.
func misura(id: String, da := 0.0, rosso := -1, nero := -2) -> Array:
	var d := punto(id)
	var finestra: float = clampf(d.get("tdiv", 10.0) * 20.0, 4.0, 400.0)
	var n := 1600
	var passo := finestra / n
	var campioni := PackedFloat32Array()
	campioni.resize(n)
	var somma := 0.0
	for i in n:
		var t := da + i * passo
		campioni[i] = (valore(id, t) if rosso == -1 else 0.0 if rosso == -2 else filo(id, rosso, t)) - (0.0 if nero == -2 else filo(id, nero, t))
		somma += campioni[i]
	var media := somma / n
	var quadri := 0.0
	var alto := -INF
	var basso := INF
	for x in campioni:
		quadri += (x - media) * (x - media)
		alto = maxf(alto, x)
		basso = minf(basso, x)
	var salite := 0
	var meta := (alto + basso) / 2.0
	var isteresi := (alto - basso) * 0.2
	var su := campioni[0] > meta
	for x in campioni:
		if su and x < meta - isteresi:
			su = false
		elif not su and x > meta + isteresi:
			su = true
			salite += 1
	return [media, sqrt(quadri / n), salite / finestra * 1000.0 if alto - basso > 0.1 * maxf(d.get("vdiv", 1.0), 0.1) * 4.0 else 0.0]


## Ohm tra due fili della spina staccata, dalla parte del pezzo. -2 = massa della batteria.
func ohm_tra(id: String, a: int, b: int) -> float:
	if a == b:
		return 0.0
	if a == -2 or b == -2:
		return -1.0 if ohm(id) < 0.0 else INF  # il pezzo non deve essere in contatto con la massa
	var compiti := [punto(id).fili[a][3], punto(id).fili[b][3]]
	if id == "farfalla":
		return 1200.0 if not "segnale" in compiti else 1150.0 if "cinque" in compiti else 60.0
	if id.begins_with("sonda"):
		if not "dodici" in compiti or not "scalda" in compiti:
			return -1.0
	return ohm(id)


## Ohm del componente a spina staccata. INF = interrotto, -1 = non si misura cosi'.
func ohm(id: String) -> float:
	match id:
		"giri":
			return INF if _muto_giri else 1260.0
		"bobina14":
			return INF if p.scintilla[0] == 0 and p.scintilla[3] == 0 else 0.57
		"bobina23":
			return INF if p.scintilla[1] == 0 and p.scintilla[2] == 0 else 0.57
		"iniettore1", "iniettore2", "iniettore3", "iniettore4":
			return 14.5 if p.iniettori[int(id[-1]) - 1] else INF
		"detonazione":
			return INF if p.battito_muto else 560.0
		"farfalla":
			return 1200.0
		"acqua":
			return paz.ohm_a(_calda) if p.massa_sensori else paz.ohm_buono(_calda)
		"sonda_monte":
			return 12.0
		"sonda_valle":
			return 12.0
		"vapori":
			return INF if paz.circuito.e.L10.get("r", 0.0) >= 1e9 else 24.0
	return -1.0
