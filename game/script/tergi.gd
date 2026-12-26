class_name Tergi
extends GruppoAuto
## Tergicristallo davanti e lavavetri: tiranteria che gira, bracci che seguono il vetro, serbatoio nel passaruota. Posizioni e tabella dei moti da res://dati/tergi.json (blender/tergi.py).
## Stessi conti di tests/tergi.py: cambiarli insieme.

const ATTORNO := {
	"carrozzeria": ["cofano_ant", "parafango_ant", "ossatura_parafango", "passaruota_ant", "paraurti_ant", "vite_autofilettante"],
	"scocca": ["longherone_ant", "traversa_superiore_ant"],
	"cellula": ["paratia"],
	"porte": ["parabrezza", "griglia_parabrezza"],
	"elettrico": ["motorino_tergicristallo", "pompa_lavavetri", "faro_ant", "cablaggio_anteriore"],
}
const FUORI := Vector3(-0.8077, 0, -0.5896)   ## Dal vetro verso fuori: la direzione dei perni.
const MOSSE := {
	"spazzole_tolte": [["spazzola_tergicristallo", DX * 330, 0.35, 1.0]],
	"bracci_tolti": [["dado_tergicristallo", "dado", 0.0, 0.4], ["braccio_tergicristallo", FUORI * 200, 0.4, 1.0]],
	"griglia_tolta": [["griglia_parabrezza", FUORI * 60, 0.0, 0.3], ["griglia_parabrezza", SU * 260, 0.3, 1.0]],
	"tiranteria_tolta": [["vite_tergicristallo telaio", "vite", 0.0, 0.3], ["tiranteria_tergicristallo", -DIETRO * 70, 0.3, 0.5], ["tiranteria_tergicristallo", SU * 330, 0.5, 1.0], ["motorino_tergicristallo", -DIETRO * 70, 0.3, 0.5], ["motorino_tergicristallo", SU * 330, 0.5, 1.0],
		["vite_tergicristallo motorino", -DIETRO * 70, 0.3, 0.5], ["vite_tergicristallo motorino", SU * 330, 0.5, 1.0]],
	"motorino_tolto": [["vite_tergicristallo motorino", "vite", 0.0, 0.4], ["motorino_tergicristallo", -FUORI * 180, 0.4, 1.0]],
	"ugelli_tolti": [["ugello_lavacristallo", SU * 160, 0.0, 1.0]],
	"ruota_tolta": [["ruota davanti destra", DX * 420, 0.0, 1.0]],
	"passaruota_tolto": [["vite_autofilettante passaruota destro", "vite", 0.0, 0.4], ["passaruota_ant destro", DX * 330, 0.4, 1.0]],
	"pompa_tolta": [["pompa_lavavetri", SU * 14, 0.0, 0.15], ["pompa_lavavetri", DX * 16 - DIETRO * 24, 0.15, 0.35], ["pompa_lavavetri", -SU * 120, 0.35, 0.7], ["pompa_lavavetri", -DX * 20, 0.7, 0.8], ["pompa_lavavetri", -SU * 120, 0.8, 1.0]],
	"serbatoio_tolto": [["vite_lavavetri", "vite", 0.0, 0.3], ["serbatoio_lavavetri", -SU * 350, 0.3, 1.0]],
}
const ALZATO := -35.0  ## Gradi: per cambiare le spazzole il braccio si alza dal vetro.
const PASSI := [
	["Aziona i tergicristalli", "giri", 3.0, "Un motorino che gira sempre nello stesso verso e due aste: la manovella fa un giro, i due perni vanno e tornano. Le spazzole seguono il vetro perché una molla nel braccio le preme."],
	["Fermali", "giri", 0.0, "Si fermano sempre in basso, da soli: un contatto nel motorino toglie corrente solo in quel punto. Se si fermano a caso, è quel contatto."],
	["Apri il cofano", "cofano_aperto", 1.0, "Prima di alzare il cofano le spazzole devono essere a riposo: a metà corsa i bracci lo toccano e graffiano la vernice."],
	["Togli le spazzole", "spazzole_tolte", 1.0, "Alza il braccio, gira la spazzola di traverso, premi il fermaglio e tirala verso il perno. Sul vetro metti uno straccio piegato: se il braccio scatta giù senza spazzola, lo rompe."],
	["Togli i bracci", "bracci_tolti", 1.0, "Batteria staccata. Cappuccio, dado M8, poi l'estrattore: il braccio è incastrato sul millerighe. Prima un pezzo di nastro sul vetro, dove riposa la spazzola."],
	["Togli la griglia", "griglia_tolta", 1.0, "Si passa da qui per tutto il resto. Foglie e scarichi tappati fanno ristagnare l'acqua proprio sui perni."],
	["Togli la tiranteria", "tiranteria_tolta", 1.0, "Spina N15, due viti M6, poi si sfila il piolo dalla sua sede sulla scocca. Viene fuori intera, col motorino."],
	["Stacca il motorino", "motorino_tolto", 1.0, "Al banco. Dado della manovella, poi le viti. Segna la posizione della manovella: rimontata storta, le spazzole si fermano a metà vetro."],
	["Togli gli ugelli", "ugelli_tolti", 1.0, "A scatto, da sopra, con una leva di plastica. Poi sfila il tubo. Se il getto è debole prima prova con uno spillo."],
	["Togli la ruota destra", "ruota_tolta", 1.0, "Il serbatoio è dietro il paraurti, davanti alla ruota. Auto sui cavalletti, mai solo sul cric."],
	["Togli il passaruota", "passaruota_tolto", 1.0, "Cinque viti. Da qui in poi si vede tutto il lavavetri."],
	["Sfila la pompa", "pompa_tolta", 1.0, "Un secchio sotto: esce tutto. Spina N22, due tubi, e la pompa si tira in su dal suo gommino. Segna quale tubo va davanti."],
	["Togli il serbatoio", "serbatoio_tolto", 1.0, "Due viti sul longherone. Esce verso il basso, col suo collo lungo. Tiene 1,8 litri."],
	["Rimetti il serbatoio", "serbatoio_tolto", 0.0, "Dentro deve essere pulito: le alghe tappano la pompa. Viti a mano, poi poca forza: tengono plastica."],
	["Rimetti la pompa", "pompa_tolta", 0.0, "Gommino bagnato d'acqua, mai d'olio. Versa un litro e guarda sotto PRIMA di chiudere."],
	["Rimetti il passaruota", "passaruota_tolto", 0.0, "Il bordo va dietro l'orlo del parafango. I tubi non devono toccare la gomma."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Bulloni a mano, auto a terra, poi in croce con la dinamometrica."],
	["Rimetti gli ugelli", "ugelli_tolti", 0.0, "Tubo a fondo, poi premi fino allo scatto. Aziona: il getto deve cadere in alto sul vetro, non sul tetto."],
	["Rimonta il motorino", "motorino_tolto", 0.0, "Prima fallo andare e fermare da solo, con la spina attaccata: così è a riposo. POI la manovella sui segni."],
	["Rimetti la tiranteria", "tiranteria_tolta", 0.0, "Un velo di grasso sui perni e sugli snodi. Prima il piolo nella sede, poi le due M6 a 10 Nm, dal manuale Fiat."],
	["Rimetti la griglia", "griglia_tolta", 0.0, "I due perni passano nei loro fori senza toccare. Versa un bicchiere d'acqua: deve uscire sotto l'auto."],
	["Rimetti i bracci", "bracci_tolti", 0.0, "Aziona e ferma il motorino PRIMA. Poi le spazzole sul nastro, dado M8 a 16 Nm, cappuccio."],
	["Rimetti le spazzole", "spazzole_tolte", 0.0, "Quella lunga dalla parte di chi guida. Devono scattare: tirale per prova."],
	["Chiudi il cofano", "cofano_aperto", 0.0, "Bagna il vetro e prova tutte le velocità. A secco no: righi il vetro e sforzi il motorino."],
]
const VETRO := [Vector3(-0.95, -0.68, 0.35), 2.6, Vector2(2.6, 0.5)]
const VASCA := [Vector3(-0.8, -0.68, 0.0), 1.45, Vector2(-1.45, 1.25)]
const RUOTA := [Vector3(-0.15, -0.05, -0.35), 1.35, Vector2(-0.45, 0.0)]
const SGUARDI := {
	"giri": VETRO, "cofano_aperto": VETRO, "spazzole_tolte": VETRO, "bracci_tolti": VETRO, "griglia_tolta": VASCA, "tiranteria_tolta": VASCA, "motorino_tolto": VASCA, "ugelli_tolti": VETRO,
	"ruota_tolta": RUOTA, "passaruota_tolto": RUOTA, "pompa_tolta": RUOTA, "serbatoio_tolto": RUOTA,
}

var centro := Vector3(-0.6, -0.68, 0.0)
var _cerniera := {}
## Giri della manovella: a numero intero le spazzole sono a riposo.
var giri := 0.0:
	set(v):
		giri = v
		_posa()
var cofano_aperto := 0.0:
	set(v):
		cofano_aperto = v
		_posa()


func file() -> String:
	return "tergi"


func mosse() -> Dictionary:
	return MOSSE


func attorno() -> Dictionary:
	return ATTORNO


func esclusi() -> Array:
	return ["vite_autofilettante passaruota sinistro", "vite_autofilettante cornice", "vite_autofilettante faretto", "vite_autofilettante targa", "vite_autofilettante griglia"]


## Tolta la griglia si lavora nella vasca: il cofano aperto la coprirebbe, si guarda attraverso.
func _posa() -> void:
	super()
	vela(["cofano_ant"], _stato_passi.get("griglia_tolta", 0.0))


func resta(passo: String) -> bool:
	return passo == "tiranteria_tolta"


func monta(usato: bool) -> void:
	_cerniera = _dati("carrozzeria").moti
	_ruote(Vector3(0, 40, 0), "davanti")
	super(usato)


## Riga della tabella: manovella, leva e asta di guida, leva e asta del passeggero, alzate dei due bracci. Gradi.
func fase() -> Array:
	var f: Array = moti.fasi
	var k := fposmod(giri, 1.0) * (f.size() - 1)
	var i := mini(int(k), f.size() - 2)
	var out := []
	for j in f[i].size():
		out.append(lerpf(f[i][j], f[i + 1][j], k - i))
	return out


func moto(nome: String) -> Transform3D:
	if nome.begins_with("cofano_ant") or nome.begins_with("ugello_lavacristallo") or nome == "tubo_lavacristallo cofano":
		return giro(_cerniera.perno_cofano, DX, _cerniera.apertura * smoothstep(0.0, 1.0, cofano_aperto))
	if moti.is_empty() or not ("tergicristallo" in nome):
		return Transform3D()
	var f := fase()
	var asse := _v(moti.asse).normalized()
	if nome in ["motorino_tergicristallo manovella", "motorino_tergicristallo perno"]:
		return giro(moti.manovella, asse, f[0])
	for x in [["guida", 1, 5], ["pass", 3, 6]]:
		var k: String = x[0]
		var d: Dictionary = moti[k]
		var leva := giro(d.perno, asse, f[x[1]])
		if nome.ends_with("leva_" + k) or nome in ["braccio_tergicristallo_%s attacco" % k, "dado_tergicristallo %s zinco" % k]:
			return leva
		if nome.begins_with("braccio_tergicristallo_" + k) or nome.begins_with("spazzola_tergicristallo_" + k):
			return leva * giro(d.cerniera, _v(d.asse_cerniera).normalized(), f[x[2]] + ALZATO * clampf(get("spazzole_tolte") / 0.35, 0.0, 1.0))
		if nome.ends_with("asta_" + k):
			var p := _v(d.perno_asta)
			var t := Transform3D(Basis(), giro(moti.manovella, asse, f[0]) * p - p)
			return t * giro(d.perno_asta, asse, f[x[1] + 1])
	return Transform3D()
