class_name Sterzo
extends Montaggio
## Lo sterzo intero: volante, piantone elettrico, albero con due cardani, scatola, tiranti e le due ruote.
## Coordinate dell'auto, in mm: +Y = verso la ruota destra, -X = alto, -Z = avanti; origine sulla ruota destra.
## Gli stessi conti, in Python, sono in tests/sterzo.py: cambiarli insieme.

const PIANO := 8.2             ## Dall'asse della cremagliera alla linea di contatto col pignone.
const DAL_PIGNONE := 125.0     ## Dal centro del pignone al giunto basso.
const COLLARE := 11.0          ## Quanto la cuffia copre la scatola.
const BORDO_CUFFIA := 5.9
const PIANO_VITE := -31.95     ## Sotto-testa della vite centrale, dal centro del volante.
const FUORI := [Vector3.ZERO, Vector3(-0.014, 0, 0), Vector3(-0.014, 0, 0.022), Vector3(-0.014, 1.35, 0.022), Vector3(-0.35, 1.35, 0.55), Vector3(-0.30, 0, 0.55)]  ## Scatola: su, indietro, fuori dal passaruota, poi al banco.
const PASSI := [
	["Gira a sinistra", "volante_giro", 1.0, "Tre giri di volante da un fermo all'altro: qui un giro e mezzo. Il pignone spinge la cremagliera a destra di 76 mm; i tiranti stanno dietro l'asse, quindi le ruote vanno a sinistra."],
	["Gira a destra", "volante_giro", -1.0, "Guarda le cuffie: una si allunga, l'altra si schiaccia. E la ruota interna alla curva gira un poco di più."],
	["Raddrizza", "volante_giro", 0.0, "I due giunti cardanici sono sfasati apposta: gli scatti del primo li annulla il secondo. Montati male, il volante indurisce a ogni mezzo giro."],
	["Togli le ruote", "ruote_tolte", 1.0, "Per smontare: ruote dritte, volante bloccato, auto sui cavalletti, batteria staccata per l'airbag."],
	["Stacca le testine", "testine_tolte", 1.0, "Dado da 17, poi estrattore. Prima segna il controdado: conta i giri, ti salva la convergenza."],
	["Svita il giunto", "bullone_snodo_tolto", 1.0, "In abitacolo, ai piedi del guidatore. Il bullone passa in una gola dello stelo: va tolto del tutto. Segna la posizione tra stelo e forcella."],
	["Togli il volante", "volante_tolto", 1.0, "PERICOLO airbag: batteria staccata e attesa prescritta dal manuale. Poi coperchio, vite centrale, volante. Appoggia l'airbag col cuscino verso l'alto."],
	["Togli il piantone", "piantone_tolto", 1.0, "Connettori, due dadi e due bulloni sotto la plancia. Per la sola scatola non serve: basta sfilare il giunto. Tieni bloccata la regolazione."],
	["Svita la scatola", "viti_scatola_tolte", 1.0, "Due viti sulla traversa, con poco spazio. Coppia per il rimontaggio sul manuale d'officina."],
	["Togli la scatola", "scatola_tolta", 1.0, "Alzala dalla traversa e sfilala di lato dal passaruota destro. Attento alle cuffie: si tagliano facilmente."],
	["Svita le testine", "testine_svitate", 1.0, "Al banco. Controdado da 19, poi conta i giri: rimetterli uguali."],
	["Sfila le cuffie", "cuffie_tolte", 1.0, "Taglia le fascette. Se dentro c'è acqua o ruggine la scatola è da cambiare, non basta la cuffia."],
	["Svita i tiranti", "tiranti_tolti", 1.0, "Lo snodo interno si avvita nella cremagliera, M14. Tieni ferma la cremagliera, non farla forzare sul pignone."],
	["Avvita i tiranti", "tiranti_tolti", 0.0, "Filetto pulito e frenafiletti se il ricambio lo chiede. Lo snodo deve muoversi duro ma senza scatti."],
	["Infila le cuffie", "cuffie_tolte", 0.0, "Bordo stretto nella gola del tirante, fascette nuove. La cuffia non deve restare attorcigliata."],
	["Avvita le testine", "testine_svitate", 0.0, "Stessi giri di prima, controdado solo accostato: lo stringe il gommista dopo la convergenza."],
	["Rimetti la scatola", "scatola_tolta", 0.0, "Prima metti la cremagliera a metà corsa: 76 mm per lato. Se sbagli qui, sterzi più da una parte che dall'altra."],
	["Avvita la scatola", "viti_scatola_tolte", 0.0, "Due viti nuove, prima a mano. Coppia dal manuale d'officina."],
	["Rimetti il piantone", "piantone_tolto", 0.0, "Infila la forcella sullo stelo seguendo il segno, poi fissa il piantone senza tensioni."],
	["Rimetti il volante", "volante_tolto", 0.0, "Ruote dritte e razze simmetriche, sul segno. Solo alla fine il coperchio con l'airbag, a batteria ancora staccata."],
	["Stringi il giunto", "bullone_snodo_tolto", 0.0, "Bullone nuovo, passa solo se lo stelo è infilato a fondo. È il pezzo più importante: se esce, il volante gira a vuoto."],
	["Attacca le testine", "testine_tolte", 0.0, "Coni puliti, dadi nuovi: 40 Nm, dal manuale Fiat."],
	["Monta le ruote", "ruote_tolte", 0.0, "Poi convergenza, azzeramento del sensore di sterzo se richiesto e prova: il volante deve tornare dritto da solo."],
]

## Dove guarda la camera in ogni passo: punto (m), distanza, rotazione. Gli altri passi mostrano tutto.
const SGUARDI := {
	"testine_tolte": [Vector3(-0.05, -0.2, 0.1), 0.95, Vector2(-1.1, 0.35)],
	"bullone_snodo_tolto": [Vector3(-0.2, -0.86, 0.2), 0.6, Vector2(-0.9, 0.35)],
	"volante_tolto": [Vector3(-0.6, -0.97, 0.75), 1.2, Vector2(-0.9, 0.35)],
	"viti_scatola_tolte": [Vector3(-0.07, -0.68, 0.1), 0.95, Vector2(-0.9, 0.6)],
	"scatola_tolta": [Vector3(-0.3, -0.68, 0.6), 1.6, Vector2(-1.2, 0.3)],
	"testine_svitate": [Vector3(-0.39, -0.68, 0.67), 1.35, Vector2(-1.2, 0.3)],
	"cuffie_tolte": [Vector3(-0.39, -0.68, 0.67), 1.35, Vector2(-1.2, 0.3)],
	"tiranti_tolti": [Vector3(-0.39, -0.68, 0.67), 1.2, Vector2(-1.2, 0.3)],
}

var centro := Vector3(-0.27, -0.72, 0.33)  ## Punto che la camera osserva, in metri.
var corsa := 0.0         ## mm di cremagliera verso destra.
var gradi := [0.0, 0.0]  ## Sterzata delle ruote destra e sinistra, positiva = a sinistra per chi guida.
var cuffie: Array[Soffietto] = []
var _lati: Array[Node3D] = []
var _ruotano: Array[Node3D] = []
var _nodi := [{}, {}]
var _scatola := Node3D.new()
var _colonna := Node3D.new()
var _q := {}
var _mezzeria: float
var _sfera: Vector3
var _perno: Vector3
var _testina: Vector3
var _snodo: Vector3
var _tirante: float
var _pignone: Vector3
var _raggio: float
var _sbanda: float
var _centro_pignone: Vector3
var _basso: Vector3
var _alto: Vector3
var _albero: Vector3
var _piantone: Vector3
var _perni: Array[Vector3] = []

## -1 = tutto a destra, 1 = tutto a sinistra.
var volante_giro := 0.0:
	set(v):
		volante_giro = v
		_posa()
var ruote_tolte := 0.0:
	set(v):
		ruote_tolte = v
		for n in _nodi:
			n.ruota.position.y = 0.04 + 0.3 * v
			n.ruota.visible = v < 1.0
var testine_tolte := 0.0:
	set(v):
		testine_tolte = v
		_posa()
var bullone_snodo_tolto := 0.0:
	set(v):
		bullone_snodo_tolto = v
		_posa()
var volante_tolto := 0.0:
	set(v):
		volante_tolto = v
		_posa()
var piantone_tolto := 0.0:
	set(v):
		piantone_tolto = v
		var via := Avantreno.lungo([Vector3.ZERO, _pignone * 0.035, _pignone * 0.035 + _piantone * 0.25, _pignone * 0.035 + _piantone * 0.7], v)
		_colonna.position = via
		_colonna.visible = v < 1.0
var viti_scatola_tolte := 0.0:
	set(v):
		viti_scatola_tolte = v
		for i in 2:
			_svita("Vite scatola %d" % i, 90.0 * clampf(v * 2.0 - i, 0.0, 1.0), 22.0, 1.25)
			_nascondi("Vite scatola %d" % i, v)
var scatola_tolta := 0.0:
	set(v):
		scatola_tolta = v
		_posa()
var testine_svitate := 0.0:
	set(v):
		testine_svitate = v
		_posa()
var cuffie_tolte := 0.0:
	set(v):
		cuffie_tolte = v
		_posa()
var tiranti_tolti := 0.0:
	set(v):
		tiranti_tolti = v
		_posa()


func _quota(id: String, nome: String) -> float:
	if not _q.has(id):
		_q[id] = Parte.carica(id)
	return _q[id].quota(nome)


func monta(usato: bool) -> void:
	_punti()
	_scatola.name = "Scatola"
	_colonna.name = "Colonna"
	add_child(_scatola)
	add_child(_colonna)
	_parti("scatola", "scatola_sterzo_ant", _stato("scatola_sterzo_ant", usato), _scatola)
	_aggiungi("Traversa", "traversa_ant", usato)
	_parti("albero", "albero_sterzo", "nuovo", _colonna)
	_parti("piantone", "piantone_sterzo", _stato("piantone_sterzo", usato), _colonna)
	_parti("volante", "volante", "nuovo", _colonna)
	_aggiungi("Bullone giunto", "bullone_snodo_sterzo", usato, Transform3D(), _colonna)
	_aggiungi("Vite volante", "vite_volante", usato, Transform3D(), _colonna)
	var c := Punti.punto("cremagliera")
	for i in 2:
		var lato := 1.0 if i == 0 else -1.0
		var testa := Vector3(c.x + 14.0 - _quota("scatola_sterzo_ant", "altezza_orecchie") / 2.0 - 0.05, _mezzeria + lato * _quota("scatola_sterzo_ant", "distanza_fori") / 2.0, c.z + _quota("scatola_sterzo_ant", "indietro_fori"))
		_aggiungi("Vite scatola %d" % i, "vite_scatola_sterzo", usato, Transform3D(Basis(Vector3.BACK, PI / 2.0), testa))
		_monta_lato(i, usato)
	_posa()


func _punti() -> void:
	_mezzeria = Punti.numero("mezzeria")
	var a := Avantreno.new()
	var f := FrenoAnteriore.new()
	var g := f._posa_gamba()
	var gamba := GambaMolleggiata.new()
	gamba.monta(false, false)
	a._gamba = Transform3D(g.basis, g.origin * 1000.0)
	a._punti(false, gamba.spallamento * 1000.0)
	_sfera = a._sfera
	_perno = (a._cima - a._sfera).normalized()
	_testina = a._testina
	_snodo = a._snodo
	_tirante = a._tirante()
	for n in [a, f, gamba]:
		n.free()
	var inc := deg_to_rad(Punti.numero("inclinazione_pignone"))
	_sbanda = deg_to_rad(Punti.numero("sbandamento_pignone"))
	_pignone = Vector3(-cos(inc) * cos(_sbanda), -sin(_sbanda), sin(inc) * cos(_sbanda))
	_raggio = _quota("scatola_sterzo_ant", "corsa") / _quota("scatola_sterzo_ant", "giri_volante") * cos(_sbanda) / TAU
	var c := Punti.punto("cremagliera")
	_centro_pignone = Vector3(c.x, Punti.numero("pignone_y"), c.z) + Vector3(-sin(inc), 0, -cos(inc)) * (PIANO + _raggio)
	_basso = _centro_pignone + _pignone * DAL_PIGNONE
	_alto = Punti.punto("piantone_basso")
	_albero = (_alto - _basso).normalized()
	_piantone = (Punti.punto("volante") - _alto).normalized()
	var p1 := _pignone.cross(_albero).normalized()
	var p3 := _albero.cross(_albero.cross(_piantone)).normalized()
	_perni = [p1, _albero.cross(p1), p3, _piantone.cross(p3)]


func _monta_lato(i: int, usato: bool) -> void:
	var sinistra := i == 1
	var lato := Node3D.new()
	lato.name = "Lato sinistro" if sinistra else "Lato destro"
	if sinistra:
		lato.transform = Montaggio.specchio(_mezzeria)
	add_child(lato)
	_lati.append(lato)
	var gira := Node3D.new()
	gira.name = "Sterzante"
	lato.add_child(gira)
	_ruotano.append(gira)
	var n: Dictionary = _nodi[i]
	for p in [["montante", "montante_ant", 0.0], ["mozzo", "mozzo_ant", 33.0], ["disco", "disco_freno_ant", 0.0]]:
		n[p[0]] = Parte.carica(p[1]).modello(_stato(p[1], usato))
		n[p[0]].position.y = p[2] / 1000.0
		gira.add_child(n[p[0]])
	var gamba := GambaMolleggiata.new()
	gamba.name = "Gamba"
	gamba.monta(usato, sinistra)
	var f := FrenoAnteriore.new()
	gamba.transform = f._posa_gamba()
	f.free()
	gira.add_child(gamba)
	var ruota := Node3D.new()
	ruota.name = "Ruota"
	ruota.add_child(Parte.carica("cerchio_ant").modello("arrugginito" if usato else "nuovo"))
	var gomma := Parte.carica("pneumatico_ant").modello("consumato" if usato else "nuovo")
	gomma.scale.z = -1.0 if sinistra else 1.0  # le scritte non si specchiano
	ruota.add_child(gomma)
	ruota.position.y = 0.04
	gira.add_child(ruota)
	n.ruota = ruota
	# Braccio e culla: fermi, servono a capire dove sta tutto.
	var boccola := _sfera + Vector3(-Avantreno.SALITA_BRACCIO, -sqrt(pow(_quota("braccio_ant", "lunghezza"), 2) - pow(Avantreno.SALITA_BRACCIO, 2)), 0)
	n.braccio = Parte.carica("braccio_ant").modello(_stato("braccio_ant", usato))
	n.braccio.transform = Transform3D(Basis(Vector3.BACK, Avantreno._verso(_sfera, boccola)), _sfera / 1000.0)
	n.culla = Parte.carica("culla_ant").modello("nuova")
	n.culla.position = boccola / 1000.0
	n.dado = Parte.carica("dado_testina_ant").modello("nuovo")
	for k in ["braccio", "culla", "dado"]:
		lato.add_child(n[k])
	# Tirante, testina e cuffia seguono la scatola quando la si toglie.
	var fuori := Node3D.new()
	fuori.name = "Tirante"
	lato.add_child(fuori)
	n.fuori = fuori
	for p in [["testina", "testina_sterzo_ant"], ["tirante", "tirante_sterzo_ant"]]:
		var parti := Parte.separa(Parte.carica(p[1]).modello(_stato(p[1], usato)))
		for k in parti:
			n[p[0] + " " + k] = parti[k]
			fuori.add_child(parti[k])
	var s := Soffietto.new()
	s.name = "Cuffia"
	s.prepara(_stato("cuffia_sterzo_ant", usato))
	fuori.add_child(s)
	cuffie.append(s)


## Gradi di sterzo della ruota per uno spostamento dello snodo (mm): il tirante non cambia lunghezza.
func _sterzata(spinta: float) -> float:
	var basso := -0.96
	var alto := 0.96
	var c := _snodo + Vector3(0, spinta, 0)
	var scarto := func(g: float) -> float: return (_gira(g) * _testina).distance_to(c) - _tirante
	var segno := signf(scarto.call(alto))
	for i in 40:
		var m := (basso + alto) / 2.0
		if signf(scarto.call(m)) == segno:
			alto = m
		else:
			basso = m
	return (basso + alto) / 2.0


func _gira(angolo: float) -> Transform3D:
	var b := Basis(_perno, angolo)
	return Transform3D(b, _sfera - b * _sfera)


## Rotazione attorno a un asse passante per p, in mm -> nodo.
static func _attorno(p: Vector3, b: Basis) -> Transform3D:
	return Transform3D(b, (p - b * p) / 1000.0)


static func _angolo(v: Vector3, asse: Vector3, partenza: Vector3) -> float:
	return atan2(partenza.cross(v).dot(asse), partenza.dot(v))


## Angoli di pignone, albero e piantone: ogni crociera ha i due perni ad angolo retto, e da qui viene tutto il resto.
func angoli() -> Array:
	var a := corsa * cos(_sbanda) / _raggio * signf(_pignone.cross(Punti.punto("cremagliera") * Vector3(1, 0, 1) - _centro_pignone * Vector3(1, 0, 1)).y)
	var p1 := Basis(_pignone, a) * _perni[0]
	var b := _angolo(_albero.cross(p1).normalized(), _albero, _perni[1])
	var p3 := Basis(_albero, b) * _perni[2]
	return [a, b, _angolo(_piantone.cross(p3).normalized(), _piantone, _perni[3])]


static func _croce(p: Vector3, q: Vector3, p2: Vector3, q2: Vector3) -> Basis:
	return Basis(p2, q2, p2.cross(q2)) * Basis(p, q, p.cross(q)).inverse()


func _posa() -> void:
	if cuffie.size() < 2:
		return
	corsa = _quota("scatola_sterzo_ant", "corsa") / 2.0 * volante_giro
	var ang := angoli()
	var gp := Basis(_pignone, ang[0])
	var ga := Basis(_albero, ang[1])
	var gv := Basis(_piantone, ang[2])
	pezzi["scatola cremagliera"].position = Vector3(0, corsa / 1000.0, 0)
	pezzi["scatola pignone"].transform = _attorno(_centro_pignone, gp)
	pezzi["albero forcella_pignone"].transform = _attorno(_basso, gp)
	pezzi["albero asta"].transform = _attorno(_basso, ga)
	pezzi["albero forcella_piantone"].transform = _attorno(_alto, gv)
	pezzi["piantone albero"].transform = _attorno(_alto, gv)
	pezzi["albero crociera_bassa"].transform = _attorno(_basso, _croce(_perni[0], _perni[1], gp * _perni[0], ga * _perni[1]))
	pezzi["albero crociera_alta"].transform = _attorno(_alto, _croce(_perni[3], _perni[2], gv * _perni[3], ga * _perni[2]))
	# Bullone del giunto: si sfila lungo il proprio asse.
	var asse := _pignone.cross(_perni[0]).normalized()
	var testa := _basso - _pignone * _quota("albero_sterzo", "distanza_bullone") + _perni[0] * 10.0 + asse * (13.05 + 60.0 * bullone_snodo_tolto)
	var b := _base(asse)
	pezzi["Bullone giunto"].transform = _attorno(_basso, gp) * Transform3D(b * Basis(Vector3.UP, TAU * minf(60.0 * bullone_snodo_tolto, 18.0) / 1.25), testa / 1000.0)
	_nascondi("Bullone giunto", bullone_snodo_tolto)
	# Volante: coperchio, vite, corona con le razze.
	var giro := _attorno(_alto, gv)
	var t := volante_tolto * 3.0
	for p in [["volante coperchio", 0.0, 0.16], ["volante corona", 2.0, 0.25], ["volante razze", 2.0, 0.25]]:
		pezzi[p[0]].transform = giro.translated(_piantone * p[2] * clampf(t - p[1], 0.0, 1.0))
		pezzi[p[0]].visible = t < p[1] + 1.0
	var v := clampf(t - 1.0, 0.0, 1.0)
	pezzi["Vite volante"].transform = giro * Transform3D(_base(_piantone) * Basis(Vector3.UP, TAU * minf(80.0 * v, 25.0) / 1.5), (Punti.punto("volante") + _piantone * (PIANO_VITE + 80.0 * v)) / 1000.0)
	pezzi["Vite volante"].visible = v < 1.0
	var via := Avantreno.lungo(FUORI, scatola_tolta)
	_scatola.position = via
	for i in 2:
		_posa_lato(i, 1.0 if i == 0 else -1.0, via)


## Base con +Y lungo y.
static func _base(y: Vector3) -> Basis:
	var x := y.cross(Vector3.BACK).normalized()
	return Basis(x, y, x.cross(y))


func _posa_lato(i: int, segno: float, via: Vector3) -> void:
	var n: Dictionary = _nodi[i]
	var spinta := corsa * segno
	var g := _sterzata(spinta)
	gradi[i] = rad_to_deg(g) * segno
	var t := _gira(g)
	_ruotano[i].transform = Transform3D(t.basis, t.origin / 1000.0)
	var dado := clampf(testine_tolte * 2.0, 0.0, 1.0)
	var su := Vector3(-42.0 * clampf(testine_tolte * 2.0 - 1.0, 0.0, 1.0), 0, 0)
	var sede: Vector3 = t * _testina
	var testina := sede + su
	var mano_lato := segno
	n.dado.transform = Transform3D(t.basis * Basis(Vector3.BACK, PI / 2.0) * Basis(Vector3.UP, -mano_lato * TAU * minf(40.0 * dado, 12.0) / 1.25), (t * (_testina + Vector3(_quota("testina_sterzo_ant", "altezza_sfera") + 21.2 + 40.0 * dado, 0, 0))) / 1000.0)
	n.dado.visible = testine_tolte < 1.0
	# Con la scatola fuori tutto il tirante la segue: nel lato specchiato lo spostamento di traverso cambia segno.
	n.fuori.position = Vector3(via.x, via.y * segno, via.z)
	var snodo := _snodo + Vector3(0, spinta, 0)
	var y := (testina - snodo).normalized()
	var x := y.cross(Vector3.BACK).normalized()
	var b := Basis(x, y, x.cross(y))
	var lungo := _quota("tirante_sterzo_ant", "lunghezza")
	var svita := testine_svitate
	var fuori_testina := y * (90.0 * svita)
	var centro_testina := snodo + y * _tirante + fuori_testina
	var vite := Basis(Vector3.UP, mano_lato * TAU * minf(90.0 * svita, 20.0) / 1.5)
	n["testina fusione"].transform = Transform3D(b * vite, centro_testina / 1000.0)
	var dritta: Basis = t.basis if testine_svitate == 0.0 else b * vite * b.inverse() * t.basis
	for k in ["perno", "cuffia"]:
		n["testina " + k].transform = Transform3D(dritta, centro_testina / 1000.0)
	for k in ["fusione", "perno", "cuffia"]:
		n["testina " + k].visible = testine_svitate < 1.0
	var r := tiranti_tolti
	var sfila := Vector3(0, 60.0 * r, 0)
	var gira := Basis(Vector3.UP, mano_lato * TAU * minf(60.0 * r, 14.0) / 1.5)
	n["tirante snodo"].transform = Transform3D(gira, (snodo + Vector3(0, lungo, 0) + sfila) / 1000.0)
	for k in ["asta", "zinco"]:
		n["tirante " + k].transform = Transform3D(b, (snodo + y * lungo + sfila) / 1000.0)
	for k in ["asta", "zinco", "snodo"]:
		n["tirante " + k].visible = r < 1.0
	var c := Punti.punto("cremagliera")
	var tolta := cuffie_tolte
	var capo := Vector3(c.x, _mezzeria + _quota("scatola_sterzo_ant", "lunghezza_corpo") / 2.0 - COLLARE, c.z)
	var coda := snodo + y * (_quota("tirante_sterzo_ant", "posizione_gola") + BORDO_CUFFIA)
	var scorre := y * 330.0 * tolta
	cuffie[i].piega(Transform3D(Basis().slerp(b, minf(tolta * 4.0, 1.0)), capo + scorre), Transform3D(b, coda + scorre))
	cuffie[i].visible = tolta < 1.0
