class_name FrenoAnteriore
extends Montaggio
## Ruota e freno anteriore: cerchio, gomma, valvola e bulloni, poi pinza flottante con un pistoncino, supporto, pastiglie, disco, mozzo.
## Origine: asse ruota, piano di mezzo della gomma. Posti e strade di uscita in dati/freno_ant.json, gli stessi delle prove in tests/.
## La pinza segue la pastiglia esterna, il pistoncino quella interna: coi pezzi consumati si spostano da soli.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Auto a terra, freno di stazionamento tirato. Mezzo giro per bullone, in diagonale. Poi si alza. Mai sotto l'auto col solo cric: servono i cavalletti."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17. Lasciane per ultimo uno in alto: tiene la ruota mentre togli gli altri."],
	["Togli la ruota", "ruota_tolta", 1.0, "Circa 17 chili: due mani, schiena dritta. Se è incollata, colpi di mazzuolo sulla gomma, mai sul cerchio."],
	["Svita la pinza", "viti_pinza_tolte", 1.0, "Due viti dal lato interno: tieni fermo il perno con la chiave da 15."],
	["Togli la pinza", "pinza_tolta", 1.0, "Sfilala in avanti e appendila al gancio: non deve mai pendere dal tubo. Da ora non premere il pedale."],
	["Pistoncino indietro", "pistoncino_dentro", 1.0, "Sporge di %s mm. Rientra piano con l'arretratore. Il liquido torna su nella vaschetta: guarda che non trabocchi."],
	["Togli le pastiglie", "pastiglie_tolte", 1.0, "Restano nel supporto. L'interna esce verso l'auto, l'esterna verso di te. Segna dove stava ognuna."],
	["Sfila i perni", "perni_tolti", 1.0, "Escono a mano, girando. Se uno è duro, è lui che consuma una pastiglia sola."],
	["Svita il supporto", "viti_supporto_tolte", 1.0, "Due viti grosse dal lato interno. Leva lunga: sono strette forte."],
	["Togli il supporto", "supporto_tolto", 1.0, "Esce in avanti. Guarda le quattro mollette e la ruggine che c'è sotto."],
	["Svita il disco", "vite_disco_tolta", 1.0, "Una vite Torx. Pulisci l'impronta prima di infilare l'inserto, o si rovina."],
	["Togli il disco", "disco_tolto", 1.0, "Pesa otto chili: due mani. Se è incollato, mazzuolo di gomma sulla campana, girando."],
	["Rimetti il disco", "disco_tolto", 0.0, "Faccia del mozzo spazzolata fino al metallo. Disco nuovo: togli l'olio col pulitore freni."],
	["Avvita il disco", "vite_disco_tolta", 0.0, "Poca coppia: serve solo a tenerlo fermo finché monti la ruota."],
	["Rimetti il supporto", "supporto_tolto", 0.0, "Sedi pulite e mollette nuove se arrivano con le pastiglie."],
	["Avvita il supporto", "viti_supporto_tolte", 0.0, "Imboccale a mano, poi dinamometrica. Coppia da confermare: è un pezzo di sicurezza."],
	["Rimetti i perni", "perni_tolti", 0.0, "Puliti, con grasso per freni sul gambo. La cuffia deve entrare nella sua gola."],
	["Rimetti le pastiglie", "pastiglie_tolte", 0.0, "L'attrito verso il disco. Devono scorrere nelle guide spingendole col dito."],
	["Rimetti la pinza", "pinza_tolta", 0.0, "Staccala dal gancio e infilala sulle pastiglie. Il tubo non deve essere girato."],
	["Avvita la pinza", "viti_pinza_tolte", 0.0, "Viti nuove. Tieni fermo il perno, o la cuffia si attorciglia."],
	["Premi il pedale", "pistoncino_dentro", 0.0, "Più volte, finché diventa duro: il pistoncino torna contro la pastiglia. Se lo dimentichi, alla prima frenata il pedale va a fondo."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Facce di disco e cerchio pulite e asciutte. Il foro centrale la porta, i bulloni la centrano."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "Tutti a mano, SENZA olio né grasso. Poi accostali in diagonale: la coppia si dà a terra."],
	["Stringi a terra", "alzata", 0.0, "Abbassa l'auto. In diagonale, due giri: prima 80 Nm, poi 130. Alla fine controlla la pressione e riavvia il controllo gomme dal menu."],
]
const SGUARDI := {
	"alzata": [Vector3(0.04, 0.02, 0.0), 1.55, Vector2(0.6, 0.12)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(0.4, 0.15)],
	"ruota_tolta": [Vector3(0.0, 0.12, -0.02), 1.75, Vector2(0.85, 0.18)],
	"viti_pinza_tolte": [Vector3(0.0, -0.05, -0.14), 0.62, Vector2(2.55, 0.25)],
	"pinza_tolta": [Vector3(-0.05, -0.02, -0.17), 1.0, Vector2(0.75, 0.25)],
	"pistoncino_dentro 1": [Vector3(-0.09, -0.04, -0.30), 0.55, Vector2(0.95, 0.1)],
	"pistoncino_dentro 0": [Vector3(0.0, -0.02, -0.13), 0.5, Vector2(2.2, 0.55)],
	"pastiglie_tolte": [Vector3(0.0, 0.01, -0.13), 0.6, Vector2(1.0, 0.3)],
	"perni_tolti": [Vector3(0.0, -0.05, -0.14), 0.62, Vector2(2.4, 0.3)],
	"viti_supporto_tolte": [Vector3(0.0, -0.05, -0.10), 0.62, Vector2(2.55, 0.2)],
	"supporto_tolto": [Vector3(0.0, 0.0, -0.13), 0.85, Vector2(0.8, 0.25)],
	"vite_disco_tolta": [Vector3(0.0, 0.03, 0.0), 0.6, Vector2(0.35, 0.2)],
	"disco_tolto": [Vector3(-0.02, 0.05, -0.04), 1.05, Vector2(0.6, 0.22)],
}
const BULLONI := 5
const ALZATA := 60.0  ## mm: di quanto sale il cavalletto, cioe' di quanto scende il pavimento.
const DOVE := "res://dati/freno_ant.json"

static var _posti := {}

var centro := Vector3(-0.02, -0.02, -0.03)
var sporgenza := 0.0    ## Quanto esce il pistoncino, mm.
var scorre := 0.0       ## Quanto e' scivolata la pinza verso l'auto, mm.
## 0 = la ruota poggia a terra, 1 = alzata. Si muove il pavimento, col basamento del cavalletto: il resto sta fermo davanti alla camera.
var alzata := 0.0:
	set(v):
		alzata = v
		_sposta("cavalletto base", Vector3(ALZATA * v / 1000.0, 0, 0))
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
	_parti("cavalletto", "cavalletto_freno", "nuova", self, Transform3D(fermo, qui(0, 0, 0)))
	_ruota(usato)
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


func _via(nome: String, v: float, in_piu := Vector3.ZERO, strada := "") -> void:
	_sposta(nome, (_lungo(strada if strada else nome, v) + in_piu) / 1000.0)


## Punto della strada di uscita, a velocita' costante. mm, assi della vista.
static func _lungo(strada: String, v: float) -> Vector3:
	var punti: Array = posti().percorsi[strada].map(func(q: Array) -> Vector3: return Vector3(q[0], q[2], -q[1]))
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


## Il cavalletto poggia a terra: -X e' l'alto.
func suolo() -> float:
	return (Parte.carica("cavalletto_freno").quota("altezza_asse") + ALZATA * alzata) / 1000.0


## Ombra sotto la gomma: c'e' solo quando poggia.
func impronta() -> Array:
	return [Vector3(suolo(), 0, 0), 1.0 - alzata] if ruota_tolta == 0.0 else []
