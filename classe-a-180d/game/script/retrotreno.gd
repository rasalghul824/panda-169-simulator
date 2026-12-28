class_name Retrotreno
extends Montaggio
## Ruota e freno dietro, coi loro movimenti. I passi li hanno le viste che ne nascono: FrenoPosteriore, MozzoPosteriore.
## Posti e strade di uscita in dati/freno_post.json, gli stessi delle prove in tests/test_freno_post.py. Da questa parte x = ALTO e y = INDIETRO:
## i pezzi stanno sotto un nodo, "lato", girato di mezzo giro rispetto al davanti. Cosi' la pinza finisce dietro l'asse.
## L'asse vero arriva al passo 4: "attacco" e' un segnaposto. Qui la sospensione non lavora: per alzare la ruota scende il pavimento.
## La pinza segue la pastiglia esterna, il pistoncino quella interna: coi pezzi consumati si spostano da soli.
## La madrevite del freno di stazionamento sta contro il pistoncino; in modo officina il motorino la tira indietro.

const BULLONI := 5
const ALZATA := 60.0  ## mm: di quanto la ruota si stacca da terra.
const DOVE := "res://dati/freno_post.json"
const DORSO := 1.5    ## mm d'aria che restano in fondo al cilindro con la madrevite tutta indietro.

static var _posti := {}

var centro := Vector3(-0.02, -0.02, 0.03)
var sporgenza := 0.0    ## Quanto esce il pistoncino, mm.
var scorre := 0.0       ## Quanto e' scivolata la pinza verso l'auto, mm.
var _tubo: TuboFlessibile
var _da_velare := []

## 0 = auto sulle ruote, 1 = alzata.
var alzata := 0.0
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
## Il motorino tira indietro la madrevite. Mentre si muove pinza e motorino diventano trasparenti, per vedere dentro.
var modo_officina := 0.0:
	set(v):
		modo_officina = v
		_madrevite()
		_vela_pinza(v)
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
## La pinza si porta via, col tubo gia' staccato. Il motorino, se c'e' ancora, va con lei.
var pinza_staccata := 0.0:
	set(v):
		pinza_staccata = v
		_via("pinza", v, Vector3.ZERO, "pinza_via")
		_nascondi("pinza", v)
## Le due viti dietro la pinza: tengono solo il motorino, il freno non si apre.
var viti_motorino_tolte := 0.0:
	set(v):
		viti_motorino_tolte = v
		for i in posti().viti_motorino.size():
			_svita("vite motorino %d" % i, 40.0 * v, 12.0, 1.0)
			_nascondi("vite motorino %d" % i, v)
var motorino_tolto := 0.0:
	set(v):
		motorino_tolto = v
		_via("motorino", v)
		_nascondi("motorino", v)
## L'alberino girato a mano, senza motorino: la madrevite torna indietro come in modo officina. Al ritorno lo gira il motorino.
var alberino_girato := 0.0:
	set(v):
		alberino_girato = v
		_madrevite()
		_vela_pinza(v)
## Il tubo rigido si tira indietro ma resta li': e' dell'auto.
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
## L'occhiello staccato dalla pinza e tenuto in alto.
var tubo_scostato := 0.0:
	set(v):
		tubo_scostato = v
		_segui()
var tubo_tolto := 0.0:
	set(v):
		tubo_tolto = v
		_via("tubo", v)
		_nascondi("tubo", v)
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
var vite_sensore_tolta := 0.0:
	set(v):
		vite_sensore_tolta = v
		_svita("vite sensore", 30.0 * v, 11.0, 1.0)
		_nascondi("vite sensore", v)
## Esce dalla torretta del coperchio, verso il centro dell'auto.
var sensore_tolto := 0.0:
	set(v):
		sensore_tolto = v
		_via("sensore", v)
		_nascondi("sensore", v)
## Quattro viti da dietro l'asse: tengono insieme mozzo e parapolvere.
var viti_mozzo_tolte := 0.0:
	set(v):
		viti_mozzo_tolte = v
		for k in 4:
			_svita("vite mozzo %d" % k, 60.0 * v, 18.0, 1.5)
			_nascondi("vite mozzo %d" % k, v)
var mozzo_tolto := 0.0:
	set(v):
		mozzo_tolto = v
		_via("mozzo", v)
		_nascondi("mozzo", v)
var parapolvere_tolto := 0.0:
	set(v):
		parapolvere_tolto = v
		_via("parapolvere", v)
		_nascondi("parapolvere", v)


## Perni e cuffie escono da soli, oppure restano nel supporto e se ne vanno con lui.
func _perni() -> void:
	var col_supporto := _lungo("supporto", supporto_tolto)
	for n in ["perno alto", "perno basso", "cuffia alta", "cuffia bassa"]:
		_via(n, perni_tolti, col_supporto, "perno")
		_nascondi(n, maxf(perni_tolti, supporto_tolto))


## Quanta strada fa la madrevite prima di fermarsi in fondo al cilindro, mm.
func corsa_madrevite() -> float:
	var fronte := Parte.carica("pistoncino_freno_post").quota("spessore_fronte")
	return sporgenza - fronte - Parte.carica("madrevite_freno_post").quota("lunghezza") + Parte.carica("pinza_freno_post").quota("profondita_cilindro") - DORSO


## La madrevite arretra dello stesso tanto, chiunque giri l'alberino. Lui gira sul posto.
func _madrevite() -> void:
	var quanto := corsa_madrevite() * maxf(modo_officina, alberino_girato)
	_sposta("madrevite", Vector3(0, -quanto / 1000.0, 0))
	if pezzi.has("alberino"):
		pezzi["alberino"].transform = _sede[pezzi["alberino"]] * Transform3D(Basis(Vector3.UP, mano * TAU * quanto / Parte.carica("alberino_freno_post").quota("passo_vite")), Vector3.ZERO)


func _vela_pinza(v: float) -> void:
	if _da_velare:
		_vela_mesh(_da_velare, 0.8 * clampf(minf(v, 1.0 - v) * 8.0, 0.0, 1.0))


static func posti() -> Dictionary:
	if _posti.is_empty():
		_posti = JSON.parse_string(FileAccess.get_file_as_string(DOVE))
	return _posti


## Dal sistema del disco (x alto, y indietro, z ruota) a quello del nodo "lato". mm.
static func qui(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z + posti().asse_disco, -y)


## Un verso dal sistema del disco a quello del nodo "lato".
static func _g(v: Array) -> Vector3:
	return Vector3(v[0], v[2], -v[1])


## Base con Y lungo `verso`.
static func _asse(verso: Vector3) -> Basis:
	return Basis(Quaternion(Vector3.UP, verso))


func monta(usato: bool, sinistra := false) -> void:
	mano = -1.0 if sinistra else 1.0
	var p := posti()
	var d := Parte.carica("disco_freno_post")
	var past := Parte.carica("pastiglia_freno_post")
	var pinza := Parte.carica("pinza_freno_post")
	var spesso: float = d.dati.varianti[_stato("disco_freno_post", usato)].spessore
	var logoro := (d.quota("spessore_nuovo") - spesso) / 2.0
	var alta: float = past.quota("spessore_lamierino") + past.quota("spessore_piastra") + past.dati.varianti[_stato("pastiglia_freno_post", usato)].spessore + 0.05
	var interna := logoro - alta
	var esterna := d.quota("spessore_nuovo") - logoro + alta
	var rp: float = p.pistone[0]
	scorre = esterna - (p.pistone[1] + pinza.quota("apertura_gola"))
	var bocca: float = p.pistone[1] + scorre
	sporgenza = interna - bocca
	var fermo := Basis()
	var girata := Basis(Vector3.RIGHT, PI)  ## Viti con la testa verso l'auto.
	_metti("lato", Node3D.new(), Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO))
	var lato: Node3D = pezzi["lato"]
	_ruota(usato, lato)
	for x in [["attacco", "attacco_post"], ["parapolvere", "parapolvere_post"], ["disco", "disco_freno_post"], ["supporto", "supporto_pinza_post"]]:
		_aggiungi(x[0], x[1], usato, Transform3D(fermo, qui(0, 0, 0)), lato)
	_aggiungi("mozzo", "mozzo_post", usato, Transform3D(fermo, qui(0, 0, p.mozzo)), lato)
	_aggiungi("interna", "pastiglia_freno_post", usato, Transform3D(fermo, qui(0, rp, interna)), lato)
	_aggiungi("esterna", "pastiglia_freno_post", usato, Transform3D(Basis(Vector3.BACK, PI), qui(0, rp, esterna)), lato)
	_metti("pinza", Node3D.new(), Transform3D(fermo, qui(0, rp, bocca)), lato)
	_aggiungi("corpo pinza", "pinza_freno_post", usato, Transform3D(), pezzi["pinza"])
	_aggiungi("motorino", "motorino_freno_post", usato, Transform3D(), pezzi["pinza"])
	_aggiungi("alberino", "alberino_freno_post", usato, Transform3D(), pezzi["pinza"])
	var testa := pinza.quota("lunghezza_corpo") + Parte.carica("motorino_freno_post").quota("gioco_appoggio") + Parte.carica("motorino_freno_post").quota("spessore_orecchie")
	for i in p.viti_motorino.size():
		_aggiungi("vite motorino %d" % i, "vite_motorino_post", usato, Transform3D(girata, _g([p.viti_motorino[i][0], p.viti_motorino[i][1], -testa])), pezzi["pinza"])
	_aggiungi("pistoncino", "pistoncino_freno_post", usato, Transform3D(fermo, Vector3(0, sporgenza, 0)), pezzi["pinza"])
	_aggiungi("madrevite", "madrevite_freno_post", usato, Transform3D(fermo, Vector3(0, sporgenza - Parte.carica("pistoncino_freno_post").quota("spessore_fronte") - 0.02, 0)), pezzi["pinza"])
	var m := Parte.carica("mozzo_post")
	var a := deg_to_rad(m.quota("angolo_vite_disco"))
	var r := m.quota("interasse_fori") / 2.0
	_aggiungi("vite disco", "vite_disco_ant", usato, Transform3D(fermo, qui(r * cos(a), r * sin(a), d.quota("altezza_totale") - p.incasso_vite_disco)), lato)
	r = m.quota("raggio_viti")
	for k in 4:
		a = deg_to_rad(m.quota("angolo_viti") + 90.0 * k)
		_aggiungi("vite mozzo %d" % k, "vite_mozzo_post", usato, Transform3D(girata, qui(r * cos(a), r * sin(a), p.vite_mozzo_z)), lato)
	# Sensore giri: la flangia appoggia in cima alla torretta del coperchio, l'orecchia guarda il centro del mozzo.
	a = deg_to_rad(p.sensore_angolo)
	r = m.quota("raggio_sensore")
	var verso := Vector2(cos(a), sin(a))
	var z_sensore: float = p.mozzo + m.quota("altezza_centraggio") - m.quota("altezza_totale")
	var dietro := Basis(Vector3.UP, a) * Basis(Vector3.BACK, PI)
	_aggiungi("sensore", "sensore_giri_post", usato, Transform3D(dietro, qui(r * verso.x, r * verso.y, z_sensore)), lato)
	r -= m.quota("distanza_vite_sensore")
	_aggiungi("vite sensore", "vite_sensore_ant", usato, Transform3D(dietro, qui(r * verso.x, r * verso.y, z_sensore - Parte.carica("sensore_giri_post").quota("spessore_flangia"))), lato)
	var tira: float = (p.torre_z - (p.perno_z + scorre) - p.collare_perno) / Parte.carica("cuffia_perno_ant").quota("lunghezza")
	for s: float in [-1.0, 1.0]:
		var alto := s > 0.0
		var x: float = s * p.perni[0]
		var y: float = p.perni[1]
		var z: float = p.perno_z + scorre
		_aggiungi("perno " + ("alto" if alto else "basso"), "perno_guida_ant", usato, Transform3D(fermo, qui(x, y, z)), lato)
		_aggiungi("cuffia " + ("alta" if alto else "bassa"), "cuffia_perno_ant", usato, Transform3D(Basis.from_scale(Vector3(1, tira, 1)), qui(x, y, p.torre_z - 0.02)), lato)
		_aggiungi("vite pinza " + ("alta" if alto else "bassa"), "vite_pinza_post", usato, Transform3D(girata, qui(x, y, z - pinza.quota("spessore_orecchie"))), lato)
		_aggiungi("vite supporto " + ("alta" if alto else "bassa"), "vite_supporto_post", usato, Transform3D(girata, qui(s * p.viti_supporto[0], p.viti_supporto[1], p.vite_supporto_z)), lato)
	_impianto(usato, lato)
	_aggiungi("gancio", "gancio_pinza_post", false, Transform3D(fermo, qui(0, 0, 0)), lato)
	pinza_tolta = pinza_tolta


## Dopo che il Visore ha dato i materiali: si ricordano, per farli tornare finita la trasparenza.
func rivestito() -> void:
	_da_velare = mesh_di(pezzi["corpo pinza"]) + mesh_di(pezzi["motorino"]) + mesh_di(pezzi["pistoncino"])
	_ricorda(_da_velare)


## Cerchio, gomma e valvola sono quelli davanti: escono insieme; i bulloni prima, da soli.
func _ruota(usato: bool, lato: Node3D) -> void:
	var p := posti()
	var r := Parte.carica("cerchio_ant").quota("interasse_fori") / 2.0
	_metti("ruota", Node3D.new(), Transform3D(Basis(), qui(0, 0, p.ruota)), lato)
	_aggiungi("cerchio", "cerchio_ant", usato, Transform3D(), pezzi["ruota"])
	_aggiungi("gomma", "pneumatico_ant", usato, Transform3D(Basis.from_scale(Vector3(1, 1, mano)), Vector3.ZERO), pezzi["ruota"])  # a sinistra le scritte non si specchiano
	_aggiungi("valvola", "valvola_ruota", usato, Transform3D(Basis(Vector3.BACK, deg_to_rad(p.valvola[2])), Vector3(p.valvola[0], p.valvola[1], 0)), pezzi["ruota"])
	for i in BULLONI:
		var a := TAU * i / BULLONI
		_aggiungi("bullone ruota %d" % i, "bullone_ruota", usato, Transform3D(Basis(), qui(r * cos(a), r * sin(a), p.ruota + p.sede_bullone)), lato)


## Tubo del freno: occhiello sul dorso della pinza, vite forata verso l'asse ruota, l'altro capo sulla staffa dell'asse.
func _impianto(usato: bool, lato: Node3D) -> void:
	var t: Dictionary = posti().tubo
	var tubo := Parte.carica("tubo_freno_post")
	var ro := Parte.carica("rondella_tubo_ant").quota("spessore")
	var so := tubo.quota("spessore_occhiello")
	var fuori := _asse(Vector3.FORWARD)
	var sulla_pinza := _g(t.attacco)
	_aggiungi("rondella 0", "rondella_tubo_ant", usato, Transform3D(fuori, sulla_pinza), pezzi["pinza"])
	_aggiungi("rondella 1", "rondella_tubo_ant", usato, Transform3D(fuori, sulla_pinza + Vector3.FORWARD * (ro + so)), pezzi["pinza"])
	_aggiungi("vite tubo", "vite_tubo_ant", usato, Transform3D(fuori, sulla_pinza + Vector3.FORWARD * (ro * 2.0 + so)), pezzi["pinza"])
	_tubo = TuboFlessibile.new()
	_tubo.prepara(tubo, _stato("tubo_freno_post", usato), tubo.quota("fine_occhiello"))
	_metti("tubo", _tubo, Transform3D(), lato)
	var verso := _g(t.verso_capo).normalized()
	_aggiungi("raccordo", "raccordo_tubo_ant", usato, Transform3D(_asse(verso), qui(t.capo[0], t.capo[1], t.capo[2]) - verso * tubo.quota("lunghezza_filetto_femmina")), lato)
	_segui()


## Gli stessi conti in tests/tubo_post.py.
func _segui() -> void:
	if _tubo == null or not pezzi.has("raccordo"):
		return
	var t: Dictionary = posti().tubo
	var sopra := Parte.carica("rondella_tubo_ant").quota("spessore") + Parte.carica("tubo_freno_post").quota("spessore_occhiello") / 2.0
	var occhiello := _g(t.attacco) + Vector3.FORWARD * sopra
	var sulla_pinza: Vector3 = pezzi["pinza"].position * 1000.0 + occhiello
	if tubo_scostato > 0.0:  # la pinza puo' andarsene: il tubo resta dov'e'. Il parcheggio non dipende dal consumo
		sulla_pinza = _sede[pezzi["pinza"]].origin * 1000.0 + occhiello - Vector3(0, scorre * tubo_scostato, 0)
		sulla_pinza += Avantreno._punto_lungo(posti().tubo_scostato, tubo_scostato)
	_tubo.piega_libera(sulla_pinza, _g(t.verso).normalized(),
			qui(t.capo[0], t.capo[1], t.capo[2]), _g(t.verso_capo).normalized(), Vector3.FORWARD)


func _via(nome: String, v: float, in_piu := Vector3.ZERO, strada := "") -> void:
	_sposta(nome, (_lungo(strada if strada else nome, v) + in_piu) / 1000.0)


## Punto della strada di uscita, a velocita' costante. mm, assi del nodo "lato".
static func _lungo(strada: String, v: float) -> Vector3:
	return Avantreno._punto_lungo(posti().percorsi[strada], v)


func valori(proprieta: String) -> String:
	return ("%.1f" % sporgenza).replace(".", ",") if proprieta == "pistoncino_dentro" else ""


## Altezza del pavimento: -X e' l'alto.
func suolo() -> float:
	return (posti().altezza_asse + ALZATA * alzata) / 1000.0


## Ombra sotto la gomma: c'e' solo quando poggia.
func impronta() -> Array:
	return [Vector3(suolo(), 0, 0), 1.0 - alzata] if ruota_tolta == 0.0 else []
