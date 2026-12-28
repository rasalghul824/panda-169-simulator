class_name FrenoAnteriore
extends Montaggio
## Ruota e freno anteriore: cerchio, gomma, valvola e bulloni, poi pinza flottante con un pistoncino, supporto, pastiglie, disco, mozzo.
## Origine: asse ruota, piano di mezzo della gomma. Posti e strade di uscita in dati/freno_ant.json, gli stessi delle prove in tests/.
## Il tubo freno resta attaccato alla pinza e si piega con lei. La spia di usura c'e' solo a destra.
## La pinza segue la pastiglia esterna, il pistoncino quella interna: coi pezzi consumati si spostano da soli.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Auto a terra, freno di stazionamento tirato. Mezzo giro per bullone, in diagonale. Poi si alza. Mai sotto l'auto col solo cric: servono i cavalletti."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17. Lasciane per ultimo uno in alto: tiene la ruota mentre togli gli altri."],
	["Togli la ruota", "ruota_tolta", 1.0, "Circa 17 chili: due mani, schiena dritta. Se è incollata, colpi di mazzuolo sulla gomma, mai sul cerchio."],
	["Sfila la spia", "spia_tolta", 1.0, "Solo a DESTRA, nella pastiglia interna: a sinistra questo passo non c'è (da confermare sull'auto). Tira la spina, mai i fili."],
	["Svita la pinza", "viti_pinza_tolte", 1.0, "Due viti dal lato interno: tieni fermo il perno con la chiave da 15."],
	["Togli la pinza", "pinza_tolta", 1.0, "Sfilala in avanti e appendila al gancio: non deve mai pendere dal tubo. Da ora non premere il pedale."],
	["Pistoncino indietro", "pistoncino_dentro", 1.0, "Sporge di %s mm. Rientra piano con l'arretratore. Il liquido torna su nella vaschetta: guarda che non trabocchi."],
	["Togli le pastiglie", "pastiglie_tolte", 1.0, "Restano nel supporto. L'interna esce verso l'auto, l'esterna verso di te. Segna dove stava ognuna."],
	["Sfila i perni", "perni_tolti", 1.0, "Escono a mano, girando. Se uno è duro, è lui che consuma una pastiglia sola."],
	["Svita il supporto", "viti_supporto_tolte", 1.0, "Due viti grosse dal lato interno. Leva lunga: sono strette forte."],
	["Togli il supporto", "supporto_tolto", 1.0, "Esce in avanti. Guarda le quattro mollette e la ruggine che c'è sotto."],
	["Svita il disco", "vite_disco_tolta", 1.0, "Una vite Torx. Pulisci l'impronta prima di infilare l'inserto, o si rovina."],
	["Togli il disco", "disco_tolto", 1.0, "Pesa otto chili: due mani. Se è incollato, mazzuolo di gomma sulla campana, girando."],
	["Svita il parapolvere", "viti_parapolvere_tolte", 1.0, "Tre viti piccole, spesso arrugginite: sbloccante, poi piano. Se si spezzano restano nel montante."],
	["Togli il parapolvere", "parapolvere_tolto", 1.0, "Una C di lamiera: esce verso di te. Occhio ai bordi, tagliano."],
	["Svita il sensore giri", "vite_sensore_tolta", 1.0, "Prima stacca la spina (qui il cavo non c'è ancora). Una vite sola."],
	["Sfila il sensore giri", "sensore_tolto", 1.0, "Giralo piano avanti e indietro mentre tiri. Mai leve: è plastica, e la punta resta dentro."],
	["Svita il tubo rigido", "raccordo_tubo_svitato", 1.0, "Chiave per raccordi, tieni fermo il flessibile. Occhiali e guanti: il liquido rovina occhi, pelle e vernice. Tappo subito sul tubo rigido."],
	["Togli la vite forata", "vite_tubo_tolta", 1.0, "Vaschetta sotto. Due rondelle di rame: si buttano."],
	["Togli il tubo", "tubo_tolto", 1.0, "Si sfila dalle due staffe. Il sistema è aperto: chiudi tutti i fori, o entrano aria e sporco."],
	["Rimetti il tubo", "tubo_tolto", 0.0, "Prima nelle staffe, senza girarlo su se stesso. La riga stampata deve restare dritta."],
	["Stringi la vite forata", "vite_tubo_tolta", 0.0, "Due rondelle NUOVE: una sotto la testa, una contro la pinza. Coppia della casa non trovata: cercala prima di farlo su un'auto vera."],
	["Avvita il tubo rigido", "raccordo_tubo_svitato", 0.0, "Imboccalo a mano per tre giri, poi chiave per raccordi. Da adesso va spurgato."],
	["Rimetti il sensore giri", "sensore_tolto", 0.0, "Foro pulito, niente limatura sulla punta. Anello di tenuta al suo posto."],
	["Avvita il sensore giri", "vite_sensore_tolta", 0.0, "Coppia piccola. La distanza dall'anello non si regola: la dà la flangia."],
	["Rimetti il parapolvere", "parapolvere_tolto", 0.0, "Dritto e pulito. Apertura verso la pinza."],
	["Avvita il parapolvere", "viti_parapolvere_tolte", 0.0, "Poi gira il disco a mano: non deve raschiare."],
	["Rimetti il disco", "disco_tolto", 0.0, "Faccia del mozzo spazzolata fino al metallo. Disco nuovo: togli l'olio col pulitore freni."],
	["Avvita il disco", "vite_disco_tolta", 0.0, "Poca coppia: serve solo a tenerlo fermo finché monti la ruota."],
	["Rimetti il supporto", "supporto_tolto", 0.0, "Sedi pulite e mollette nuove se arrivano con le pastiglie."],
	["Avvita il supporto", "viti_supporto_tolte", 0.0, "Imboccale a mano, poi dinamometrica. Coppia da confermare: è un pezzo di sicurezza."],
	["Rimetti i perni", "perni_tolti", 0.0, "Puliti, con grasso per freni sul gambo. La cuffia deve entrare nella sua gola."],
	["Rimetti le pastiglie", "pastiglie_tolte", 0.0, "L'attrito verso il disco. Devono scorrere nelle guide spingendole col dito."],
	["Rimetti la pinza", "pinza_tolta", 0.0, "Staccala dal gancio e infilala sulle pastiglie. Il tubo non deve essere girato."],
	["Avvita la pinza", "viti_pinza_tolte", 0.0, "Viti nuove. Tieni fermo il perno, o la cuffia si attorciglia."],
	["Premi il pedale", "pistoncino_dentro", 0.0, "Più volte, finché diventa duro: il pistoncino torna contro la pastiglia. Se lo dimentichi, alla prima frenata il pedale va a fondo. Se hai aperto il tubo, prima spurga."],
	["Rimetti la spia", "spia_tolta", 0.0, "Solo a destra. Consumata non si riusa. Il filo passa sopra il ponte, lontano dal cerchio."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Facce di disco e cerchio pulite e asciutte. Il foro centrale la porta, i bulloni la centrano."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "Tutti a mano, SENZA olio né grasso. Poi accostali in diagonale: la coppia si dà a terra."],
	["Stringi a terra", "alzata", 0.0, "Abbassa l'auto. In diagonale, due giri: prima 80 Nm, poi 130. Alla fine controlla la pressione e riavvia il controllo gomme dal menu."],
]
const SGUARDI := {
	"alzata": [Vector3(0.04, 0.02, 0.0), 1.55, Vector2(0.6, 0.12)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(0.4, 0.15)],
	"ruota_tolta": [Vector3(0.0, 0.12, -0.02), 1.75, Vector2(0.85, 0.18)],
	"spia_tolta": [Vector3(0.0, -0.04, -0.17), 0.38, Vector2(1.45, 0.65)],
	"viti_parapolvere_tolte": [Vector3(0.0, -0.01, 0.0), 0.72, Vector2(0.45, 0.2)],
	"parapolvere_tolto": [Vector3(0.0, 0.05, 0.0), 0.95, Vector2(0.6, 0.2)],
	"vite_sensore_tolta": [Vector3(-0.055, -0.03, 0.06), 0.42, Vector2(-2.55, 0.35)],
	"sensore_tolto": [Vector3(-0.06, -0.04, 0.07), 0.5, Vector2(-2.5, 0.35)],
	"raccordo_tubo_svitato": [Vector3(-0.38, -0.29, -0.10), 0.5, Vector2(2.3, 0.15)],
	"vite_tubo_tolta 1": [Vector3(-0.23, -0.10, -0.25), 0.42, Vector2(2.6, 0.1)],
	"vite_tubo_tolta 0": [Vector3(-0.23, -0.10, -0.25), 0.42, Vector2(2.6, 0.1)],
	"tubo_tolto": [Vector3(-0.25, -0.15, -0.15), 0.85, Vector2(2.2, 0.15)],
	"viti_pinza_tolte": [Vector3(0.0, -0.05, -0.14), 0.62, Vector2(2.55, 0.25)],
	"pinza_tolta": [Vector3(-0.12, -0.03, -0.16), 1.15, Vector2(0.75, 0.2)],
	"pistoncino_dentro 1": [Vector3(-0.245, -0.04, -0.24), 0.55, Vector2(0.95, 0.1)],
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

var _tubo: TuboFlessibile
var _spia := "spia"     ## Quale strada fa la spia: col disco consumato c'e' l'orlo, prima si scosta.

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
		_via("tubo", v)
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
	_impianti(usato, sinistra, interna)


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
	_aggiungi("raccordo", "raccordo_tubo_ant", usato, Transform3D(_asse(verso), qui(t.capo[0], t.capo[1], t.capo[2]) - verso * tubo.quota("lunghezza_filetto_femmina")))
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


## Il tubo va dall'occhiello sulla pinza, dovunque sia, alle due staffe ferme.
func _segui() -> void:
	if _tubo == null:
		return
	var t: Dictionary = posti().tubo
	var sotto := Parte.carica("rondella_tubo_ant").quota("spessore") + Parte.carica("tubo_freno_ant").quota("spessore_occhiello") / 2.0
	var occhiello: Vector3 = pezzi["pinza"].position * 1000.0 + _g(t.attacco) - Vector3(0, sotto, 0)
	_tubo.piega(occhiello, _g(t.verso).normalized(), qui(t.gommino[0], t.gommino[1], t.gommino[2]), _g(t.verso_gommino).normalized(),
			qui(t.capo[0], t.capo[1], t.capo[2]), _g(t.verso_capo).normalized(), Vector3.UP)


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
