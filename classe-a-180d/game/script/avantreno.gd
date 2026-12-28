class_name Avantreno
extends Montaggio
## Ruota, freno, montante, mozzo, semiasse, gamba molleggiata, braccio, barra, telaietto e tratto di scocca davanti, con tutti i loro movimenti. I passi li hanno le viste che ne nascono: FrenoAnteriore, SospensioneAnteriore, BraccioAnteriore, SemiasseAnteriore, MozzoAnteriore.
## Origine: asse ruota, piano di mezzo della gomma. Posti e strade di uscita in dati/freno_ant.json e dati/sospensione_ant.json, gli stessi delle prove in tests/.
## Il montante e la ruota stanno fermi davanti alla camera: si muovono pavimento e scocca. La sfera e' un punto fermo: attorno le girano braccio e telaietto.
## I conti di braccio, barra e bielletta sono gli stessi di tests/braccio.py, quelli della semiasse di tests/semiasse.py: cambiarli insieme.
## Il tubo freno resta attaccato alla pinza e si piega con lei. La spia di usura c'e' solo a destra.
## La pinza segue la pastiglia esterna, il pistoncino quella interna: coi pezzi consumati si spostano da soli.

const BULLONI := 5
const ALZATA := 60.0  ## mm: di quanto la ruota si stacca da terra.
const APPESA := 0.55  ## A questo punto dell'alzata la molla e' tutta distesa e la ruota lascia terra.
const DOVE := "res://dati/freno_ant.json"
const DOVE_GAMBA := "res://dati/sospensione_ant.json"

static var _posti := {}
static var _gamba_posti := {}

var _tubo: TuboFlessibile
var _gamba: GambaMolleggiata
var _semiasse: Semiasse
var _spia := "spia"     ## Quale strada fa la spia: col disco consumato c'e' l'orlo, prima si scosta.

var centro := Vector3(-0.02, -0.02, -0.03)
var sporgenza := 0.0    ## Quanto esce il pistoncino, mm.
var scorre := 0.0       ## Quanto e' scivolata la pinza verso l'auto, mm.
## 0 = auto sulle ruote, 1 = alzata. Prima la scocca sale e la molla si distende, poi la ruota lascia terra.
var alzata := 0.0:
	set(v):
		alzata = v
		_sospendi()
var tubo_sganciato := 0.0:
	set(v):
		tubo_sganciato = v
		_segui()
var vite_morsetto_tolta := 0.0:
	set(v):
		vite_morsetto_tolta = v
		_svita("vite morsetto", 80.0 * v, 28.0, 1.5)
		_nascondi("vite morsetto", v)
var dado_bielletta_alto_tolto := 0.0:
	set(v):
		dado_bielletta_alto_tolto = v
		_dadi_bielletta()
var dadi_bielletta_tolti := 0.0:
	set(v):
		dadi_bielletta_tolti = v
		_dadi_bielletta()
## Staccata solo sopra: gira attorno alla sferetta bassa e resta appesa alla barra.
var bielletta_scostata := 0.0:
	set(v):
		bielletta_scostata = v
		_sospendi()
var bielletta_tolta := 0.0:
	set(v):
		bielletta_tolta = v
		_sospendi()
		for n in ["bielletta", "bielletta perno_alto", "bielletta perno_basso"]:
			_nascondi(n, v)
var dado_sfera_tolto := 0.0:
	set(v):
		dado_sfera_tolto = v
		_svita("dado sfera", 45.0 * v, 20.0, 1.5)
		_nascondi("dado sfera", v)
## Il perno esce dal montante: il braccio si spinge giu' con la leva.
var sfera_staccata := 0.0:
	set(v):
		sfera_staccata = v
		_sospendi()
var viti_braccio_tolte := 0.0:
	set(v):
		viti_braccio_tolte = v
		_svita("vite braccio", 130.0 * v, 27.0, 1.5)
		_nascondi("vite braccio", v)
		for i in posti_gamba().viti_staffa_braccio.size():
			_svita("vite staffa %d" % i, 60.0 * v, 26.0, 1.5)
			_nascondi("vite staffa %d" % i, v)
var braccio_tolto := 0.0:
	set(v):
		braccio_tolto = v
		_sospendi()
		for n in ["braccio", "braccio staffa", "braccio perno", "braccio cuffia"]:
			_nascondi(n, v)
var vite_semiasse_tolta := 0.0:
	set(v):
		vite_semiasse_tolta = v
		_svita("vite semiasse", 75.0 * v, 40.0, 1.5)
		_nascondi("vite semiasse", v)
## Il montante si tira in fuori attorno al duomo e il codolo esce dal mozzo: qui si sposta l'auto. Solo con la sfera staccata.
var semiasse_sfilata := 0.0:
	set(v):
		semiasse_sfilata = v
		_sospendi()
var semiasse_tolta := 0.0:
	set(v):
		semiasse_tolta = v
		_sospendi()
		_nascondi("semiasse", v)
var viti_mozzo_tolte := 0.0:
	set(v):
		viti_mozzo_tolte = v
		for n: String in pezzi:
			if n.begins_with("vite mozzo"):
				_svita(n, 50.0 * v, 25.0, 1.5)
				_nascondi(n, v)
var mozzo_tolto := 0.0:
	set(v):
		mozzo_tolto = v
		_via("mozzo", v)
		_nascondi("mozzo", v)
## Il montante scende e l'ammortizzatore esce dal suo morsetto: qui sale la scocca, con la gamba appesa.
var montante_abbassato := 0.0:
	set(v):
		montante_abbassato = v
		_sospendi()
var viti_duomo_tolte := 0.0:
	set(v):
		viti_duomo_tolte = v
		for i in 3:
			_svita("vite duomo %d" % i, 60.0 * v, 18.0, 1.5)
			_nascondi("vite duomo %d" % i, v)
var gamba_tolta := 0.0:
	set(v):
		gamba_tolta = v
		_sospendi()
		_nascondi("gamba", v)
var bulloni_ruota_tolti := 0.0:
	set(v):
		bulloni_ruota_tolti = v
		for i in BULLONI:
			_svita("bullone ruota %d" % i, 70.0 * v, 13.0, 1.5)
			_nascondi("bullone ruota %d" % i, v)
var ruota_tolta := 0.0:
	set(v):
		ruota_tolta = v
		_via("ruota", v)
		_nascondi("ruota", v)
var spia_tolta := 0.0:
	set(v):
		spia_tolta = v
		_via("spia", v, Vector3.ZERO, _spia)
		_nascondi("spia", v)
var viti_parapolvere_tolte := 0.0:
	set(v):
		viti_parapolvere_tolte = v
		for i in posti().viti_parapolvere.size():
			_svita("vite parapolvere %d" % i, 40.0 * v, 10.0, 1.0)
			_nascondi("vite parapolvere %d" % i, v)
var parapolvere_tolto := 0.0:
	set(v):
		parapolvere_tolto = v
		_via("parapolvere", v)
		_nascondi("parapolvere", v)
var vite_sensore_tolta := 0.0:
	set(v):
		vite_sensore_tolta = v
		_svita("vite sensore", 40.0 * v, 10.0, 1.0)
		_nascondi("vite sensore", v)
var sensore_tolto := 0.0:
	set(v):
		sensore_tolto = v
		_via("sensore", v)
		_nascondi("sensore", v)
## Il tubo rigido si tira indietro ma resta li': e' della scocca.
var raccordo_tubo_svitato := 0.0:
	set(v):
		raccordo_tubo_svitato = v
		_svita("raccordo", 24.0 * v, 11.0, 1.0)
var vite_tubo_tolta := 0.0:
	set(v):
		vite_tubo_tolta = v
		_svita("vite tubo", 50.0 * v, 9.0, 1.0)
		for n in ["vite tubo", "rondella 0", "rondella 1"]:
			_nascondi(n, v)
var tubo_tolto := 0.0:
	set(v):
		tubo_tolto = v
		_segui()
		_via("tubo", clampf(v * 1.25 - 0.25, 0.0, 1.0))
		_nascondi("tubo", v)
var viti_pinza_tolte := 0.0:
	set(v):
		viti_pinza_tolte = v
		for l in ["alta", "bassa"]:
			_svita("vite pinza " + l, 45.0 * v, 18.0, 1.25)
			_nascondi("vite pinza " + l, v)
var pinza_tolta := 0.0:
	set(v):
		pinza_tolta = v
		_via("pinza", v, Vector3(0, -scorre, 0) * clampf(v * 5.0 - 4.0, 0.0, 1.0))
		_segui()
		_nascondi("gancio", 0.0 if v > 0.9 else 1.0)
var pistoncino_dentro := 0.0:
	set(v):
		pistoncino_dentro = v
		_sposta("pistoncino", Vector3(0, -sporgenza * v / 1000.0, 0))
var pastiglie_tolte := 0.0:
	set(v):
		pastiglie_tolte = v
		for p in ["interna", "esterna"]:
			_via(p, v)
			_nascondi(p, v)
var perni_tolti := 0.0:
	set(v):
		perni_tolti = v
		_perni()
var viti_supporto_tolte := 0.0:
	set(v):
		viti_supporto_tolte = v
		for l in ["alta", "bassa"]:
			_svita("vite supporto " + l, 60.0 * v, 18.0, 1.5)
			_nascondi("vite supporto " + l, v)
var supporto_tolto := 0.0:
	set(v):
		supporto_tolto = v
		_via("supporto", v)
		_nascondi("supporto", v)
		_perni()
var vite_disco_tolta := 0.0:
	set(v):
		vite_disco_tolta = v
		_svita("vite disco", 60.0 * v, 11.0, 1.25)
		_nascondi("vite disco", v)
var disco_tolto := 0.0:
	set(v):
		disco_tolto = v
		_via("disco", v)
		_nascondi("disco", v)


## Perni e cuffie escono da soli, oppure restano nel supporto e se ne vanno con lui.
func _perni() -> void:
	var col_supporto := _lungo("supporto", supporto_tolto)
	for n in ["perno alto", "perno basso", "cuffia alta", "cuffia bassa"]:
		_via(n, perni_tolti, col_supporto, "perno")
		_nascondi(n, maxf(perni_tolti, supporto_tolto))


static func posti() -> Dictionary:
	if _posti.is_empty():
		_posti = JSON.parse_string(FileAccess.get_file_as_string(DOVE))
	return _posti


static func posti_gamba() -> Dictionary:
	if _gamba_posti.is_empty():
		_gamba_posti = JSON.parse_string(FileAccess.get_file_as_string(DOVE_GAMBA))
	return _gamba_posti


## Dal sistema del disco (x basso, y avanti, z ruota) a quello della vista. mm.
static func qui(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z + posti().asse_disco, -y)


func monta(usato: bool, sinistra := false) -> void:
	mano = -1.0 if sinistra else 1.0
	var p := posti()
	var d := Parte.carica("disco_freno_ant")
	var past := Parte.carica("pastiglia_int_ant")
	var pinza := Parte.carica("pinza_freno_ant")
	var spesso: float = d.dati.varianti[_stato("disco_freno_ant", usato)].spessore
	var logoro := (d.quota("spessore_nuovo") - spesso) / 2.0
	var alta: float = past.quota("spessore_lamierino") + past.quota("spessore_piastra") + past.dati.varianti[_stato("pastiglia_int_ant", usato)].spessore + 0.05
	var interna := logoro - alta
	var esterna := d.quota("spessore_nuovo") - logoro + alta
	var rp: float = p.pistone[0]
	scorre = esterna - (p.pistone[1] + pinza.quota("apertura_gola"))
	var bocca: float = p.pistone[1] + scorre
	sporgenza = interna - bocca
	var fermo := Basis()
	var girata := Basis(Vector3.RIGHT, PI)  ## Viti con la testa verso l'auto.
	_sospensione(usato, sinistra)
	_braccio(usato)
	_ruota(usato)
	_semiasse = Semiasse.new()
	_semiasse.monta(_stato("semiasse_ant", usato), sinistra)
	_metti("semiasse", _semiasse, Transform3D())
	_aggiungi("montante", "montante_ant", usato, Transform3D(fermo, qui(0, 0, 0)))
	_aggiungi("mozzo", "mozzo_ant", usato, Transform3D(fermo, qui(0, 0, p.mozzo)))
	_aggiungi("disco", "disco_freno_ant", usato, Transform3D(fermo, qui(0, 0, 0)))
	_aggiungi("supporto", "supporto_pinza_ant", usato, Transform3D(fermo, qui(0, 0, 0)))
	_aggiungi("interna", "pastiglia_int_ant", usato, Transform3D(fermo, qui(0, rp, interna)))
	_aggiungi("esterna", "pastiglia_est_ant", usato, Transform3D(Basis(Vector3.BACK, PI), qui(0, rp, esterna)))
	_metti("pinza", Node3D.new(), Transform3D(fermo, qui(0, rp, bocca)))
	_aggiungi("corpo pinza", "pinza_freno_ant", usato, Transform3D(), pezzi["pinza"])
	_aggiungi("pistoncino", "pistoncino_freno_ant", usato, Transform3D(fermo, Vector3(0, sporgenza, 0)), pezzi["pinza"])
	var m := Parte.carica("mozzo_ant")
	var a := deg_to_rad(m.quota("angolo_vite_disco"))
	var r := m.quota("interasse_fori") / 2.0
	_aggiungi("vite disco", "vite_disco_ant", usato, Transform3D(fermo, qui(r * cos(a), r * sin(a), d.quota("altezza_totale") - p.incasso_vite_disco)))
	var codolo: float = posti_gamba().semiasse.battuta + Parte.carica("semiasse_ant").quota("lunghezza_codolo")
	_aggiungi("vite semiasse", "vite_semiasse_ant", usato, Transform3D(fermo, qui(0, 0, codolo + 2.0)))
	var g := m.quota("angolo_viti")
	for k: float in [g, 180.0 - g, 180.0 + g, -g]:
		var q := deg_to_rad(k)
		_aggiungi("vite mozzo %d" % k, "vite_mozzo_ant", usato, Transform3D(girata, qui(m.quota("raggio_viti") * cos(q), m.quota("raggio_viti") * sin(q), p.vite_mozzo_z)))
	var tira: float = (p.torre_z - (p.perno_z + scorre) - p.collare_perno) / Parte.carica("cuffia_perno_ant").quota("lunghezza")
	for s: float in [-1.0, 1.0]:
		var alto := s < 0.0
		var x: float = s * p.perni[0]
		var y: float = p.perni[1]
		var z: float = p.perno_z + scorre
		_aggiungi("perno " + ("alto" if alto else "basso"), "perno_guida_ant", usato, Transform3D(fermo, qui(x, y, z)))
		_aggiungi("cuffia " + ("alta" if alto else "bassa"), "cuffia_perno_ant", usato, Transform3D(Basis.from_scale(Vector3(1, tira, 1)), qui(x, y, p.torre_z - 0.02)))
		_aggiungi("vite pinza " + ("alta" if alto else "bassa"), "vite_pinza_ant", usato, Transform3D(girata, qui(x, y, z - pinza.quota("spessore_orecchie"))))
		_aggiungi("vite supporto " + ("alta" if alto else "bassa"), "vite_supporto_ant", usato, Transform3D(girata, qui(s * p.viti_supporto[0], p.viti_supporto[1], p.vite_supporto_z)))
	_impianti(usato, sinistra, interna)
	alzata = alzata
	pinza_tolta = pinza_tolta


## Gamba molleggiata, tratto di scocca e le loro viti. Tutto quello che sta sulla scocca e' figlio di "scocca", e si muove con lei.
func _sospensione(usato: bool, sinistra: bool) -> void:
	var g := posti_gamba()
	var s := Parte.carica("supporto_ammortizzatore_ant")
	var inclina := Basis(Vector3.BACK, deg_to_rad(g.gamba[2]))
	_gamba = GambaMolleggiata.new()
	_gamba.monta(usato, sinistra)
	_metti("gamba", _gamba, Transform3D(inclina, qui(g.gamba[0], 0, g.gamba[1])))
	_metti("scocca", Node3D.new(), Transform3D(Basis(), qui(0, 0, 0)))
	_metti("attacco tubo", Node3D.new(), Transform3D(), pezzi["scocca"])
	_aggiungi("duomo", "duomo_ant", usato, Transform3D(), pezzi["scocca"])
	var a: float = s.quota("interasse_fori_corto")
	var b: float = s.quota("interasse_fori_lungo")
	var r := b * b / (2.0 * sqrt(b * b - a * a / 4.0))
	var dritta := inclina * Basis(Vector3(0, 1, 0), Vector3(-1, 0, 0), Vector3(0, 0, 1))
	var alto: float = _gamba.spallamento + Parte.carica("duomo_ant").quota("spessore")
	for i in 3:
		var t: float = [0.0, PI - asin(a / 2.0 / r), asin(a / 2.0 / r) - PI][i]
		var qua := qui(g.gamba[0], 0, g.gamba[1]) + dritta * Vector3(-r * cos(t), alto, -r * sin(t))
		_aggiungi("vite duomo %d" % i, "vite_duomo_ant", usato, Transform3D(dritta, qua - qui(0, 0, 0)), pezzi["scocca"])
	var v: Array = g.vite_morsetto
	var dove := qui(g.gamba[0], 0, g.gamba[1]) + dritta * Vector3(v[1], v[0], -v[2])
	_aggiungi("vite morsetto", "vite_morsetto_ant", usato, Transform3D(dritta * Basis(Vector3.RIGHT, PI / 2.0), dove))
	_aggiungi("staffa", "staffa_tubo_ant", usato, Transform3D(Basis(), qui(0, 0, 0)))
	_aggiungi("gancio", "gancio_pinza", false, Transform3D(Basis(), qui(0, 0, 0)))


## Quanto la ruota e' staccata da terra, mm.
func _staccata() -> float:
	return ALZATA * clampf((alzata - APPESA) / (1.0 - APPESA), 0.0, 1.0)


## Di quanto si e' spostata la scocca rispetto al montante, lungo lo stelo verso l'alto. mm.
func _scocca() -> float:
	return posti_gamba().abbassa * montante_abbassato - _gamba.corsa


## Verso dello stelo, all'insu', negli assi della vista.
static func _stelo() -> Vector3:
	var a := deg_to_rad(posti_gamba().gamba[2])
	return Vector3(-cos(a), -sin(a), 0)


func _sospendi() -> void:
	if _gamba == null:
		return
	var g := posti_gamba()
	_gamba.corsa = g.corsa_a_terra * (1.0 - clampf(alzata / APPESA, 0.0, 1.0))
	_sposta("scocca", _stelo() * _scocca() / 1000.0)
	var via := Vector3.ZERO  # strada della gamba, nel suo sistema: verso la ruota, avanti, lungo lo stelo
	var punti: Array = g.percorsi.gamba
	var lungo := 0.0
	for i in punti.size() - 1:
		lungo += _v3(punti[i]).distance_to(_v3(punti[i + 1]))
	var resta := lungo * gamba_tolta
	for i in punti.size() - 1:
		var tratto := _v3(punti[i]).distance_to(_v3(punti[i + 1]))
		via = _v3(punti[i]).lerp(_v3(punti[i + 1]), minf(1.0, resta / tratto))
		if resta <= tratto:
			break
		resta -= tratto
	var fuori := Vector3(_stelo().y, -_stelo().x, 0)
	_sposta("gamba", (_stelo() * (g.abbassa * montante_abbassato + via.z) + fuori * via.x + Vector3(0, 0, -via.y)) / 1000.0)
	_posa_braccio()
	_segui()


# --- Braccio, barra e bielletta ---------------------------------------------------------------------------------------
## Ogni gruppo ha i suoi pezzi gia' al posto che hanno a ruota sollevata; il nodo del gruppo dice di quanto si sono spostati.
var _sfera := Vector3.ZERO    ## Centro della sfera, mm.
var _silent := Vector3.ZERO   ## Centro del silent block davanti.
var _alto := Vector3.ZERO     ## Le due sferette della bielletta.
var _basso := Vector3.ZERO
var _duomo := Vector3.ZERO    ## Attorno a qui si inclina l'auto.
var _gira_attacco := Transform3D()  ## Quanto si inclina con lei l'attacco del tubo freno, mm.


func _braccio(usato: bool) -> void:
	var g := posti_gamba()
	var a := Parte.carica("ammortizzatore_ant")
	var b := Parte.carica("braccio_ant")
	var inclina := Basis(Vector3.BACK, deg_to_rad(g.gamba[2]))
	var piede := qui(g.gamba[0], 0, g.gamba[1])
	_sfera = qui(g.sfera[0], 0, g.sfera[1])
	_silent = qui(g.braccio.anteriore[0], g.braccio.anteriore[1], g.braccio.anteriore[2])
	_basso = qui(g.barra.fine[0], g.barra.fine[1], g.barra.fine[2] + g.barra.mezza_fine + g.bielletta.sporge)
	_alto = piede + inclina * Vector3(-a.quota("quota_attacco_barra"), -2.0 - g.bielletta.sporge, a.quota("distanza_attacco_barra"))
	_duomo = piede + inclina * Vector3(-_gamba.spallamento, 0, 0)
	for n in ["braccio", "bielletta", "telaio", "barra"]:
		_metti(n, Node3D.new(), Transform3D())
	var qua := Transform3D(Basis(), _sfera)
	var parti := Parte.separa(b.modello(_stato("braccio_ant", usato)))
	for m: String in parti:
		_metti("braccio " + m, parti[m], qua, self if m in ["staffa", "perno", "cuffia"] else pezzi["braccio"])
	parti = Parte.separa(Parte.carica("bielletta_ant").modello(_stato("bielletta_ant", usato)))
	for m: String in parti:
		_metti("bielletta " + m, parti[m], Transform3D(Basis(), _basso), self if m.begins_with("perno") else pezzi["bielletta"])
	parti = Parte.separa(Parte.carica("barra_ant").modello(_stato("barra_ant", usato)))
	for m: String in parti:
		_metti("barra " + m, parti[m], Transform3D(Basis(), qui(0, 0, 0)), pezzi["barra"] if m == "vernice" else pezzi["telaio"])
	for i in ["telaietto_ant", "longherone_ant"]:
		_aggiungi(i.trim_suffix("_ant"), i, usato, Transform3D(Basis(), qui(0, 0, 0)), pezzi["telaio"])
	var p := deg_to_rad(g.perno_sfera)
	var perno := _asse(Vector3(-cos(p), sin(p), 0))
	_aggiungi("bussola sfera", "bussola_sfera_ant", usato, Transform3D(perno, _sfera))
	_aggiungi("dado sfera", "dado_sfera_ant", usato, Transform3D(perno, _sfera + perno.y * float(g.cono_sfera[2])))
	_aggiungi("vite braccio", "vite_braccio_ant", usato, Transform3D(_asse(Vector3.FORWARD), _silent + Vector3.FORWARD * (b.quota("lunghezza_silent_ant") / 2.0 + 5.0)), pezzi["telaio"])
	for i in g.viti_staffa_braccio.size():
		var v: Array = g.viti_staffa_braccio[i]
		_aggiungi("vite staffa %d" % i, "vite_staffa_braccio_ant", usato, Transform3D(_asse(Vector3.RIGHT), qui(g.piano_telaietto[1] + 5.2, v[0], v[1])), pezzi["telaio"])
	for i in 4:
		var y: float = g.barra.asse[1] + (i % 2 - 0.5) * Parte.carica("barra_ant").quota("interasse_viti")
		var z: float = Punti.numero("mezzeria") - posti().asse_disco + (1.0 if i < 2 else -1.0) * g.barra.gommini
		_aggiungi("vite barra %d" % i, "vite_barra_ant", usato, Transform3D(_asse(Vector3.LEFT), qui(g.piano_telaietto[0] - 2.6, y, z)), pezzi["telaio"])
	_aggiungi("dado bielletta alto", "dado_bielletta_ant", usato, Transform3D(_asse(inclina.y), _alto + inclina.y * (float(g.bielletta.sporge) + 4.0)))
	_aggiungi("dado bielletta basso", "dado_bielletta_ant", usato, Transform3D(_asse(Vector3.DOWN), qui(g.barra.fine[0], g.barra.fine[1], g.barra.fine[2] - g.barra.mezza_fine)), pezzi["barra"])


func _dadi_bielletta() -> void:
	var su := maxf(dado_bielletta_alto_tolto, dadi_bielletta_tolti)
	_svita("dado bielletta alto", 40.0 * su, 20.0, 1.5)
	_nascondi("dado bielletta alto", su)
	_svita("dado bielletta basso", 40.0 * dadi_bielletta_tolti, 20.0, 1.5)
	_nascondi("dado bielletta basso", dadi_bielletta_tolti)


## Rotazione attorno a un asse che passa per un punto, mm.
static func _attorno(asse: Vector3, angolo: float, punto: Vector3) -> Transform3D:
	var r := Basis(asse, angolo)
	return Transform3D(r, punto - r * punto)


## Di quanto girare `punto` attorno a `centro` perche' stia a `distanza` da `meta`: la soluzione piu' vicina a dov'e' adesso.
static func _gira_a(centro: Vector2, punto: Vector2, meta: Vector2, distanza: float) -> float:
	var v := punto - centro
	var w := meta - centro
	var ora := v.angle_to(w)
	return ora - signf(ora) * acos(clampf((v.length_squared() + w.length_squared() - distanza * distanza) / (2.0 * v.length() * w.length()), -1.0, 1.0))


static func _piano(p: Vector3) -> Vector2:
	return Vector2(p.x, p.y)


## Assi: BACK = da x verso la ruota (nel disco: da x verso z), UP = da x in avanti (da x verso y).
func _posa_braccio() -> void:
	if not pezzi.has("telaio"):
		return
	var g := posti_gamba()
	var giu := Transform3D(Basis(), _stelo() * _scocca())
	var t := giu * _duomo
	var b := giu * _silent
	var libera := sfera_staccata > 0.0
	var presto: float = g.semiasse.presto
	var abbassato := montante_abbassato
	var fuori_ := semiasse_sfilata * (1.0 - clampf((abbassato - presto) / (1.0 - presto), 0.0, 1.0))  # legata la semiasse, scendendo il montante torna diritto
	var inclina := -deg_to_rad(g.montante_fuori) * fuori_ if libera else _gira_a(_piano(t), _piano(b), _piano(_sfera), _piano(_silent).distance_to(_piano(_sfera)))
	var auto := _attorno(Vector3.BACK, inclina, t) * giu
	b = auto * _silent
	_gira_attacco = _attorno(Vector3.BACK, inclina, t) if libera else Transform3D()
	var qua_ := qui(0, 0, 0) + _stelo() * _scocca()
	_gruppo("attacco tubo", Transform3D(Basis(), -qua_) * _gira_attacco * Transform3D(Basis(), qua_))
	var prima := _attorno(Vector3.BACK, -deg_to_rad(g.montante_fuori) * semiasse_sfilata, _duomo)
	_posa_semiasse(auto, prima, clampf(abbassato / presto, 0.0, 1.0))
	var braccio: Transform3D
	var perno := Transform3D()
	if libera:
		braccio = _attorno(Vector3.BACK, -deg_to_rad(g.sfera_staccata * sfera_staccata + g.braccio_giu * montante_abbassato), b) * auto
		perno.origin = braccio * _sfera - _sfera  # la sferetta e' libera: il perno resta parallelo a se stesso
	else:
		braccio = _attorno(Vector3.BACK, _piano(_silent - _sfera).angle_to(_piano(b - _sfera)), _sfera)
	var via := Transform3D(Basis(), _strada("braccio", braccio_tolto))
	_gruppo("telaio", auto)
	_gruppo("braccio", via * braccio)
	var qua := Transform3D(Basis(), _sfera)
	_gruppo("braccio staffa", via * auto * qua)
	_gruppo("braccio perno", via * perno * qua)
	_gruppo("braccio cuffia", via * perno * _attorno(Vector3.BACK, braccio.basis.get_euler().z / 2.0, _sfera) * qua)
	# Barra: gira nei gommini finche' la bielletta torna lunga uguale. Vale con le due ruote alla stessa altezza.
	var sfila := minf(1.0, 4.0 * bielletta_tolta)
	var fuori := sfila if sfila > 0.0 else minf(1.0, 2.0 * bielletta_scostata)
	var verso := Vector3(_stelo().y, -_stelo().x, 0)  # il perno alto, verso la ruota
	var su := auto.affine_inverse() * _alto if fuori == 0.0 else _alto - verso * float(g.bielletta_sfila[0]) * fuori
	var piede := _basso + Vector3(0, g.bielletta_sfila[1] * sfila, 0)
	var asse := qui(g.barra.asse[0], g.barra.asse[1], 0)
	var lunga := sqrt(_alto.distance_squared_to(_basso) - pow(su.y - piede.y, 2))
	var gira := _attorno(Vector3.UP, _gira_a(Vector2(asse.x, -asse.z), Vector2(piede.x, -piede.z), Vector2(su.x, -su.z), lunga), asse)
	var barra := auto * gira
	_gruppo("barra", barra)
	b = gira * piede
	var r := Basis(Quaternion((_alto - _basso).normalized(), (su - b).normalized()))
	var asta := Transform3D(r, b - r * _basso)
	if bielletta_tolta > 0.0:
		asta = Transform3D(Basis(), _strada("bielletta", maxf(0.0, 4.0 * bielletta_tolta - 1.0) / 3.0)) * asta
	elif bielletta_scostata > 0.0:
		asta = _attorno(Vector3.UP, deg_to_rad(g.bielletta_indietro * maxf(0.0, 2.0 * bielletta_scostata - 1.0)), b) * asta
	asta = auto * asta
	_gruppo("bielletta", asta)
	# I perni non girano con l'asta: ognuno resta dritto nel suo foro.
	_gruppo("bielletta perno_alto", Transform3D(Basis(), asta * _alto - _alto + _basso))
	_gruppo("bielletta perno_basso", Transform3D(Basis(), asta * _basso) if bielletta_tolta > 0.0 else barra * Transform3D(Basis(), _basso))


func _posa_semiasse(auto: Transform3D, prima: Transform3D, legata: float) -> void:
	var g: Dictionary = posti_gamba().semiasse
	var ruota := qui(0, 0, g.battuta - Parte.carica("semiasse_ant").quota("centro_giunto_ruota"))
	var lato := _g([g.interno[0], g.interno[1], 0])
	var dentro := ruota + lato - Vector3(0, sqrt(pow(_semiasse.corda, 2) - lato.length_squared()), 0)
	var via := Transform3D()
	if semiasse_tolta > 0.0:
		_semiasse.piega(auto, ruota, dentro, semiasse_sfilata, prima, legata)
		var mezzo: Vector3 = (_semiasse.pose["barra"] * _semiasse._c1 * 2.0 - _semiasse.pose["barra"].basis.y * _semiasse.corda) / 2.0
		var s := _tappa(g.esce_sinistra if mano < 0.0 else g.esce, semiasse_tolta)
		var r := Basis(Vector3.RIGHT, deg_to_rad(s[3])) * Basis(Vector3.BACK, -deg_to_rad(s[4]))
		via = Transform3D(r, mezzo - r * mezzo + _g(s))
	_semiasse.piega(auto, ruota, dentro, semiasse_sfilata, prima, legata, via)


## Strada con due giri: [x basso, y avanti, z ruota, gradi attorno a x, gradi attorno a y]. Tre mm valgono un grado.
static func _tappa(tappe: Array, v: float) -> Array:
	var lunghi := []
	for i in tappe.size() - 1:
		var d := 0.0
		for k in 5:
			d += pow((tappe[i + 1][k] - tappe[i][k]) * (1.0 if k < 3 else 3.0), 2)
		lunghi.append(sqrt(d))
	var resta: float = lunghi.reduce(func(a: float, b: float) -> float: return a + b, 0.0) * v
	for i in lunghi.size():
		if resta <= lunghi[i] or i == lunghi.size() - 1:
			var k := minf(1.0, resta / lunghi[i])
			return range(5).map(func(j: int) -> float: return lerpf(tappe[i][j], tappe[i + 1][j], k))
		resta -= lunghi[i]
	return tappe[-1]


## Trasformazione in mm su un nodo in metri.
func _gruppo(nome: String, t: Transform3D) -> void:
	pezzi[nome].transform = Transform3D(t.basis, t.origin / 1000.0)


## Punto di una strada di sospensione_ant.json (x basso, y avanti, z ruota), a velocita' costante. mm, assi della vista.
static func _strada(nome: String, v: float) -> Vector3:
	return _punto_lungo(posti_gamba().percorsi[nome], v)


static func _v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


## Cerchio, gomma e valvola escono insieme; i bulloni prima, da soli.
func _ruota(usato: bool) -> void:
	var p := posti()
	var c := Parte.carica("cerchio_ant")
	var r := c.quota("interasse_fori") / 2.0
	_metti("ruota", Node3D.new(), Transform3D(Basis(), qui(0, 0, p.ruota)))
	_aggiungi("cerchio", "cerchio_ant", usato, Transform3D(), pezzi["ruota"])
	_aggiungi("gomma", "pneumatico_ant", usato, Transform3D(Basis.from_scale(Vector3(1, 1, mano)), Vector3.ZERO), pezzi["ruota"])  # a sinistra le scritte non si specchiano
	_aggiungi("valvola", "valvola_ruota", usato, Transform3D(Basis(Vector3.BACK, deg_to_rad(p.valvola[2])), Vector3(p.valvola[0], p.valvola[1], 0)), pezzi["ruota"])
	for i in BULLONI:
		var a := TAU * i / BULLONI
		_aggiungi("bullone ruota %d" % i, "bullone_ruota", usato, Transform3D(Basis(), qui(r * cos(a), r * sin(a), p.ruota + p.sede_bullone)))


func _impianti(usato: bool, sinistra: bool, interna: float) -> void:
	var p := posti()
	var t: Dictionary = p.tubo
	var tubo := Parte.carica("tubo_freno_ant")
	var ro := Parte.carica("rondella_tubo_ant").quota("spessore")
	var so := tubo.quota("spessore_occhiello")
	var girata := Basis(Vector3.RIGHT, PI)
	var sulla_pinza := _g(t.attacco)
	_aggiungi("rondella 0", "rondella_tubo_ant", usato, Transform3D(Basis(), sulla_pinza - Vector3(0, ro, 0)), pezzi["pinza"])
	_aggiungi("rondella 1", "rondella_tubo_ant", usato, Transform3D(Basis(), sulla_pinza - Vector3(0, ro * 2.0 + so, 0)), pezzi["pinza"])
	_aggiungi("vite tubo", "vite_tubo_ant", usato, Transform3D(girata, sulla_pinza - Vector3(0, ro * 2.0 + so, 0)), pezzi["pinza"])
	_tubo = TuboFlessibile.new()
	_tubo.prepara(tubo, _stato("tubo_freno_ant", usato), tubo.quota("fine_occhiello"))
	_metti("tubo", _tubo, Transform3D())
	var verso := _g(t.verso_capo).normalized()
	_aggiungi("raccordo", "raccordo_tubo_ant", usato, Transform3D(_asse(verso), qui(t.capo[0], t.capo[1], t.capo[2]) - verso * tubo.quota("lunghezza_filetto_femmina") - qui(0, 0, 0)), pezzi["attacco tubo"])
	_segui()
	# sensore giri: Y = lungo la sonda verso fuori, X = verso la sua vite
	var a := deg_to_rad(p.sensore[1])
	var lungo := _g([cos(a), sin(a), 0])
	var orecchia := _g([sin(a), -cos(a), 0])
	var sede := Transform3D(Basis(orecchia, lungo, orecchia.cross(lungo)), qui(p.sensore[0] * cos(a), p.sensore[0] * sin(a), p.sensore[2]))
	var sensore := Parte.carica("sensore_giri_ant")
	_aggiungi("sensore", "sensore_giri_ant", usato, sede)
	_aggiungi("vite sensore", "vite_sensore_ant", usato, sede * Transform3D(Basis(), Vector3(sensore.quota("distanza_vite"), sensore.quota("spessore_flangia"), 0)))
	_aggiungi("parapolvere", "parapolvere_ant", usato, Transform3D(Basis(), qui(0, 0, 0)))
	for i in p.viti_parapolvere.size():
		var q: Array = p.viti_parapolvere[i]
		_aggiungi("vite parapolvere %d" % i, "vite_parapolvere_ant", usato, Transform3D(Basis(), qui(q[0], q[1], p.parapolvere_z + Parte.carica("parapolvere_ant").quota("spessore"))))
	_spia = "spia_finita" if usato else "spia"
	if not sinistra:
		_aggiungi("spia", "spia_pastiglie_ant", usato, Transform3D(Basis(), qui(0, p.pistone[0], interna)))


## Un verso dal sistema del disco a quello della vista.
static func _g(v: Array) -> Vector3:
	return Vector3(v[0], v[2], -v[1])


## Base con Y lungo `verso`.
static func _asse(verso: Vector3) -> Basis:
	return Basis(Quaternion(Vector3.UP, verso))


## Il tubo va dall'occhiello sulla pinza alla staffa del montante e poi alla scocca, dovunque siano. Gli stessi conti in tests/tubo.py.
func _segui() -> void:
	if _tubo == null or not pezzi.has("raccordo"):
		return
	var t: Dictionary = posti().tubo
	var sotto := Parte.carica("rondella_tubo_ant").quota("spessore") + Parte.carica("tubo_freno_ant").quota("spessore_occhiello") / 2.0
	var occhiello: Vector3 = pezzi["pinza"].position * 1000.0 + _g(t.attacco) - Vector3(0, sotto, 0)
	occhiello += _g(posti().tubo_stacco) * minf(1.0, tubo_tolto * 5.0)  # prima si scosta dalla pinza, poi si sfila dalle staffe
	_tubo.piega(occhiello, _g(t.verso).normalized(), qui(t.gommino[0], t.gommino[1], t.gommino[2]), _g(t.verso_gommino).normalized(),
			_gira_attacco * (qui(t.capo[0], t.capo[1], t.capo[2]) + _stelo() * _scocca()), _gira_attacco.basis * _g(t.verso_capo).normalized(), Vector3.UP, tubo_sganciato)


func _via(nome: String, v: float, in_piu := Vector3.ZERO, strada := "") -> void:
	_sposta(nome, (_lungo(strada if strada else nome, v) + in_piu) / 1000.0)


## Punto della strada di uscita, a velocita' costante. mm, assi della vista.
static func _lungo(strada: String, v: float) -> Vector3:
	return _punto_lungo(posti().percorsi[strada], v)


static func _punto_lungo(strada: Array, v: float) -> Vector3:
	var punti: Array = strada.map(func(q: Array) -> Vector3: return Vector3(q[0], q[2], -q[1]))
	var lungo := 0.0
	for i in punti.size() - 1:
		lungo += punti[i].distance_to(punti[i + 1])
	var resta := lungo * v
	for i in punti.size() - 1:
		var tratto: float = punti[i].distance_to(punti[i + 1])
		if resta <= tratto:
			return punti[i].lerp(punti[i + 1], resta / tratto)
		resta -= tratto
	return punti[-1]


func valori(proprieta: String) -> String:
	return ("%.1f" % sporgenza).replace(".", ",") if proprieta == "pistoncino_dentro" else ""


## Altezza del pavimento: -X e' l'alto.
func suolo() -> float:
	return (posti().altezza_asse + _staccata()) / 1000.0


## Ombra sotto la gomma: c'e' solo quando poggia.
func impronta() -> Array:
	return [Vector3(suolo(), 0, 0), 1.0 - _staccata() / ALZATA] if ruota_tolta == 0.0 else []
