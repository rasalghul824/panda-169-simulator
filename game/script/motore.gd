class_name Motore
extends Montaggio
## Motore 1.2 8v completo: gira davvero, si apre, si smonta e si rimonta.
## Posizioni e moti da res://dati/motore.json, scritto da blender/motore.py. Stessi conti di tests/motore.py: cambiarli insieme.
## Sistema del motore, mm: x = basso, y = distribuzione (lato destro dell'auto), z = indietro.

const CON_ALBERO := ["albero_motore", "volano", "vite_volano", "ingranaggio_albero_motore", "vite_ingranaggio", "puleggia_albero_motore", "vite_puleggia"]
const CON_CAMME := ["albero_camme", "puleggia_camme", "vite_puleggia_camme"]
## Materiali che si muovono rispetto al resto del pezzo.
const MOBILI := {"pompa_acqua": ["puleggia", "girante"], "tenditore": ["rullo"], "alternatore": ["puleggia", "tacca"], "pompa_olio": ["rotore_interno", "rotore_esterno"], "biella": ["cappello"]}
const ECCENTRICITA_POMPA := -2.6
const VELATI := ["sonda_lambda", "sonda_valle", "blocco_motore", "testata", "coperchio_punterie", "coppa_olio", "carter_distribuzione", "collettore_aspirazione", "collettore_scarico", "corpo_farfallato", "rampa_iniettori",
	"bobina_accensione", "alternatore", "motorino_avviamento", "supporto_motore", "termostato", "astina_olio", "filtro_olio", "pompa_olio", "valvola_olio", "flangia_paraolio", "vite_accessori", "vite_coppa", "vite_pompa_olio"]
const FASI := ["scoppio", "scarico", "aspirazione", "compressione"]
const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)

## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a]. Le viti escono verso la loro testa, i dadi dalla parte opposta.
const MOSSE := {
	"termostato_tolto": [["termostato", -DX * 120, 0.0, 1.0]],
	"servizi_tolti": [["vite_accessori alternatore", "vite", 0.0, 0.4], ["cinghia_servizi", DX * 160, 0.3, 0.7], ["alternatore", -DIETRO * 220, 0.5, 1.0]],
	"accensione_tolta": [["bobina_accensione", (SU - DIETRO) * 170, 0.0, 0.5], ["candela", "vite", 0.4, 1.0]],
	"aspirazione_tolta": [["rampa_iniettori", SU * 170, 0.0, 0.4], ["corpo_farfallato", SU * 170, 0.1, 0.5], ["vite_accessori aspirazione", "vite", 0.3, 0.7], ["collettore_aspirazione", DIETRO * 230, 0.6, 1.0]],
	"scarico_tolto": [["sonda_lambda", "vite", 0.0, 0.4], ["sonda_valle", -DX * 110, 0.0, 0.4], ["dado_collettore", "vite", 0.2, 0.7], ["collettore_scarico", -DIETRO * 230, 0.6, 1.0]],
	"puleggia_tolta": [["sensore_giri", DIETRO * 90, 0.0, 0.3], ["vite_puleggia ", "vite", 0.2, 0.6], ["puleggia_albero_motore", DX * 180, 0.5, 1.0]],
	"carter_tolto": [["vite_accessori supporto", "vite", 0.0, 0.4], ["supporto_motore", (DX + DIETRO) * 130, 0.3, 0.7], ["vite_carter", "vite", 0.3, 0.7], ["carter_distribuzione", DX * 180, 0.6, 1.0]],
	"cinghia_tolta": [["dado_tenditore", "vite", 0.0, 0.4], ["cinghia_distribuzione", DX * 160, 0.3, 0.8], ["tenditore", DX * 150, 0.5, 1.0]],
	"pompa_tolta": [["vite_pompa_acqua", "vite", 0.0, 0.5], ["pompa_acqua", DX * 170, 0.4, 1.0]],
	"coperchio_tolto": [["sensore_fase", SU * 90, 0.0, 0.3], ["vite_coperchio", "vite", 0.1, 0.5], ["coperchio_punterie", SU * 200, 0.4, 1.0]],
	"camme_tolte": [["vite_puleggia_camme", "vite", 0.0, 0.3], ["puleggia_camme", DX * 150, 0.2, 0.5], ["vite_camme", "vite", 0.4, 0.7], ["cappello_camme", SU * 150, 0.6, 0.85], ["albero_camme", SU * 200, 0.7, 1.0]],
	"punterie_tolte": [["punteria", SU * 160, 0.0, 1.0]],
	"testata_tolta": [["vite_testata", "vite", 0.0, 0.5], ["testata", SU * 230, 0.5, 1.0, true], ["valvola", SU * 230, 0.5, 1.0, true], ["paraolio_valvola", SU * 230, 0.5, 1.0, true], ["molla_valvola", SU * 230, 0.5, 1.0, true], ["piattello_valvola", SU * 230, 0.5, 1.0, true]],
	"valvole_tolte": [["piattello_valvola", SU * 150, 0.0, 0.35], ["molla_valvola", SU * 130, 0.15, 0.5], ["paraolio_valvola", SU * 120, 0.3, 0.6], ["valvola", -SU * 130, 0.4, 0.8], ["testata", SU * 200, 0.8, 1.0], ["guarnizione_testata", SU * 150, 0.8, 1.0]],
	"olio_scolato": [["tappo_coppa", "vite", 0.0, 1.0]],
	"filtro_olio_tolto": [["filtro_olio", "filtro", 0.0, 1.0]],
	"coppa_tolta": [["astina_olio", SU * 150, 0.1, 0.4], ["vite_coppa", "vite", 0.2, 0.6], ["coppa_olio", -SU * 200, 0.5, 0.8], ["pescante_olio", -SU * 160, 0.7, 1.0]],
	"pistoni_tolti": [["vite_biella", "vite", 0.0, 0.4], ["biella cappello", -SU * 130, 0.3, 0.6], ["semicuscinetto_biella basso", -SU * 110, 0.3, 0.6], ["biella", SU * 330, 0.5, 1.0], ["semicuscinetto_biella alto", SU * 330, 0.5, 1.0], ["pistone", SU * 330, 0.5, 1.0], ["fasce_pistone", SU * 330, 0.5, 1.0]],
	"volano_tolto": [["motorino_avviamento", DIETRO * 170, 0.0, 0.4], ["vite_volano", "vite", 0.2, 0.7], ["volano", -DX * 170, 0.5, 1.0]],
	"valvola_olio_tolta": [["valvola_olio", -DIETRO * 130, 0.0, 1.0]],
	"pompa_olio_tolta": [["vite_ingranaggio", "vite", 0.0, 0.3], ["ingranaggio_albero_motore", DX * 120, 0.2, 0.5], ["vite_pompa_olio", "vite", 0.3, 0.7], ["pompa_olio", DX * 140, 0.6, 1.0], ["flangia_paraolio", -DX * 140, 0.6, 1.0]],
	"albero_tolto": [["vite_banco", "vite", 0.0, 0.4], ["cappello_banco", -SU * 160, 0.3, 0.7], ["semicuscinetto_banco basso", -SU * 140, 0.3, 0.7], ["albero_motore", -SU * 220, 0.6, 1.0], ["semicuscinetto_banco alto", -SU * 130, 0.8, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Quattro cilindri, 1242 cm³. Il cilindro 1 è dal lato della distribuzione. Col cursore giri l'albero motore a mano."],
	["Falli girare", "giri", 2.0, "Due giri = un ciclo: aspirazione, compressione, scoppio, scarico. Ordine degli scoppi 1-3-4-2. Guarda: 1 e 4 salgono insieme, ma uno comprime e l'altro scarica."],
	["Segui l'olio", "olio", 1.0, "Pescante, pompa, filtro, poi il canale lungo il basamento: da lì ai cinque supporti e, dentro l'albero, alle bielle. Un ramo sale attorno a una vite della testata e riempie l'albero a camme, che è cavo. Percorso ipotizzato."],
	["Spegni il motore", "olio", 0.0, "Fermo il motore, la pressione sparisce. Spia rossa accesa in marcia = niente olio ai perni: spegni SUBITO, bastano pochi secondi per rovinare l'albero. Prima si guarda l'astina, poi il pressostato."],
	["Richiudi", "spaccato", 0.0, "L'albero a camme gira a metà velocità: 24 denti sotto, 48 sopra. Ogni valvola si apre una volta ogni due giri."],
	["Togli il termostato", "termostato_tolto", 1.0, "Sull'auto, a motore FREDDO e acqua scolata: vista 'Raffreddamento'. Sta sul lato del cambio della testata. Provalo in un pentolino col termometro: deve cominciare ad aprire verso 87 gradi."],
	["Estrai il motore", "estratto", 1.0, "Batteria staccata, liquidi scolati, auto sui cavalletti. Il motore pesa circa un quintale col cambio: serve la gru, mai a braccia. Per molti lavori invece resta al suo posto."],
	["Togli l'alternatore", "servizi_tolti", 1.0, "Chiave 13. Allenta l'alternatore, la cinghia dei servizi viene via. Segna il verso di rotazione se la rimonti."],
	["Togli le candele", "accensione_tolta", 1.0, "Tira i cappucci, non i cavi. Soffia via lo sporco prima di svitare, o finisce nei cilindri. Chiave 16, sempre a motore freddo."],
	["Togli l'aspirazione", "aspirazione_tolta", 1.0, "Prima scarica la pressione della benzina e tieni lontane le fiamme. Poi rampa, corpo farfallato e collettore. Tappa i condotti con stracci puliti."],
	["Togli lo scarico", "scarico_tolto", 1.0, "Sbloccante la sera prima. Le due sonde lambda, prima e dopo il catalizzatore, vanno svitate con la chiave a cava, senza torcere il cavo."],
	["Porta al PMS", "giri", 4.0, "Gira con la chiave sulla vite dell'albero motore, mai su quella delle camme. Le tacche bianche in alto: cilindro 1 al punto morto superiore, tutte e due le valvole chiuse."],
	["Togli la puleggia", "puleggia_tolta", 1.0, "Tre viti da 13. Il sensore di giri legge i denti di questa puleggia: mettilo da parte senza batterlo."],
	["Togli il carter", "carter_tolto", 1.0, "Sull'auto il motore va prima sostenuto con un cric e un legno sotto la coppa: qui si toglie anche il supporto destro."],
	["Togli la cinghia", "cinghia_tolta", 1.0, "Metti le dime di fasatura PRIMA di allentare il tenditore. Da qui albero motore e camme non vanno più girati."],
	["Togli la pompa acqua", "pompa_tolta", 1.0, "La muove la stessa cinghia: si cambia insieme. Prima scola il liquido, che è tossico: raccoglilo."],
	["Apri il coperchio", "coperchio_tolto", 1.0, "Sei viti da 10. Ora puoi misurare il gioco: spessimetro tra camma e pastiglia, 0,40 aspirazione e 0,45 scarico, più o meno 0,05: manuale Fiat."],
	["Togli l'albero a camme", "camme_tolte", 1.0, "Allenta i cappelli poco per volta, tutti insieme: le molle spingono e un albero storto si spezza. Segna posto e verso."],
	["Togli le punterie", "punterie_tolte", 1.0, "Con una ventosa. Mettile in una scatola numerata: ognuna torna nella sua sede con la sua pastiglia."],
	["Togli la testata", "testata_tolta", 1.0, "Motore freddo, viti dall'esterno verso il centro. Se non si stacca non infilare cacciaviti: rovini il piano. Posala su due legni."],
	["Smonta le valvole", "valvole_tolte", 1.0, "Al banco, con il compressore per molle: premi, togli i semiconi, rilascia piano. Occhiali. Le otto valvole vanno numerate."],
	["Scola l'olio", "olio_scolato", 1.0, "Tiepido, non bollente. Vaschetta sotto, tappo in alto aperto, poi il tappo della coppa: gli ultimi giri con le dita."],
	["Togli il filtro dell'olio", "filtro_olio_tolto", 1.0, "Con la chiave per filtri, tenendolo dritto: è pieno. Guarda che la guarnizione vecchia venga via con lui."],
	["Togli la coppa", "coppa_tolta", 1.0, "Olio e filtro vanno all'isola ecologica. La coppa è incollata dal sigillante: taglialo con una lama sottile, senza piegare il bordo."],
	["Sfila i pistoni", "pistoni_tolti", 1.0, "Numera i cappelli. Prima togli lo scalino di morchia in cima al cilindro, poi spingi da sotto col manico di legno: escono dall'alto."],
	["Togli il volano", "volano_tolto", 1.0, "Bloccalo per la corona e svita in croce. Pesa quasi 5 kg: non farlo cadere sui piedi."],
	["Togli la valvola dell'olio", "valvola_olio_tolta", 1.0, "Un tappo in basso nel corpo della pompa: sotto, molla e pistoncino. Deve uscire da solo e scorrere liscio: se è incollato hai trovato la pressione che manca. Posizione ipotizzata."],
	["Togli la pompa olio", "pompa_olio_tolta", 1.0, "Vite centrale, ingranaggio, poi la pompa infilata sull'albero. Dietro c'è la flangia con l'altro paraolio."],
	["Togli l'albero motore", "albero_tolto", 1.0, "Cappelli numerati e nel loro verso. Solleva l'albero dritto. Ora resta il basamento nudo: si misurano cilindri e sedi."],
	["Posa l'albero motore", "albero_tolto", 0.0, "Semicuscinetti asciutti dietro, oliati davanti. Viti di banco 20 Nm + 90°, dal centro verso fuori: manuale Fiat. Dopo ogni cappello l'albero deve girare a mano."],
	["Rimonta la pompa olio", "pompa_olio_tolta", 0.0, "Riempila d'olio, paraolio nuovo con il labbro unto. Vite centrale 20 Nm + 90°, dal manuale Fiat."],
	["Rimonta la valvola dell'olio", "valvola_olio_tolta", 0.0, "Pistoncino oliato, col fondo verso l'interno, poi molla e tappo con rondella nuova. Mai allungare la molla per alzare la pressione: rovini filtro e paraoli."],
	["Rimonta il volano", "volano_tolto", 0.0, "Frenafiletti e viti in croce: 44 Nm, dal manuale Fiat."],
	["Infila i pistoni", "pistoni_tolti", 0.0, "Aperture delle fasce a 120°, olio nei cilindri, fascia stringi-segmenti. Freccia verso la distribuzione. Cappelli di biella: 41 Nm, dal manuale Fiat."],
	["Chiudi la coppa", "coppa_tolta", 0.0, "Gommino nuovo sul pescante, cordone di sigillante continuo, viti in croce."],
	["Metti il filtro nuovo", "filtro_olio_tolto", 0.0, "Un velo d'olio sulla guarnizione, poi a mano: finché tocca e ancora tre quarti di giro. Mai con la chiave."],
	["Chiudi e riempi", "olio_scolato", 0.0, "Tappo con rondella nuova. 2,8 litri col filtro, dal manuale Fiat: versa poco per volta e guarda l'astina."],
	["Rimonta le valvole", "valvole_tolte", 0.0, "Sedi smerigliate, gommini nuovi, gambo oliato. Dopo i semiconi dai un colpetto col mazzuolo di gomma: se sono messi male saltano subito, non in moto."],
	["Posa la testata", "testata_tolta", 0.0, "Piani sgrassati, guarnizione nuova e asciutta, fori delle viti senza olio. 30 Nm, poi 90°, poi altri 90°, a chiocciola dal centro: manuale Fiat."],
	["Rimetti le punterie", "punterie_tolte", 0.0, "Un velo d'olio, ognuna al suo posto."],
	["Rimonta le camme", "camme_tolte", 0.0, "Camme del cilindro 1 in alto. Cappelli poco per volta. La puleggia non ha chiavetta: si stringe a 70 Nm, solo con le dime montate."],
	["Chiudi il coperchio", "coperchio_tolto", 0.0, "Prima ricontrolla tutti e otto i giochi. Guarnizione asciutta e ben dentro la gola."],
	["Rimonta la pompa acqua", "pompa_tolta", 0.0, "Pompa nuova, faccia pulita, sigillante sottile. Gira a mano la puleggia: libera e senza gioco."],
	["Metti la cinghia", "cinghia_tolta", 0.0, "Dal lato teso: albero motore, pompa, camme, poi il tenditore. Lancetta sulla tacca e dado stretto. Via le dime."],
	["Rimonta il carter", "carter_tolto", 0.0, "Il carter non deve sfregare. Poi il supporto motore."],
	["Rimonta la puleggia", "puleggia_tolta", 0.0, "Tre viti a 22 Nm, dal manuale Fiat. Il sensore di giri sta a un millimetro dai denti."],
	["Gira due volte a mano", "giri", 6.0, "Con la chiave, piano. Se si blocca FERMATI: qualcosa tocca, non forzare. Dopo due giri le tacche tornano al loro posto, poi ricontrolla il tenditore."],
	["Rimonta lo scarico", "scarico_tolto", 0.0, "Guarnizioni e dadi nuovi, poco per volta dal centro."],
	["Rimonta l'aspirazione", "aspirazione_tolta", 0.0, "O-ring degli iniettori nuovi e unti. Prima di avviare, quadro acceso e controllo che non ci siano perdite di benzina."],
	["Rimetti le candele", "accensione_tolta", 0.0, "Imbocca con le dita per tre giri, poi 23 Nm. Ogni cavo al suo cilindro."],
	["Rimonta l'alternatore", "servizi_tolti", 0.0, "Cinghia 4PK668 ben dentro le gole di tutte e due le pulegge."],
	["Rimonta nell'auto", "estratto", 0.0, "Olio e acqua nuovi, spurgo dell'aria. Primo avvio: la spia dell'olio deve spegnersi in pochi secondi, altrimenti spegni subito. Poi guarda sotto: nessuna goccia."],
	["Rimetti il termostato", "termostato_tolto", 0.0, "Guarnizione nuova, piani puliti, viti strette poco per volta. Poi riempi e spurga: un termostato nuovo con aria dentro scalda come uno rotto."],
]
## Dove guarda la camera: punto nel sistema del motore (mm), distanza, rotazione. Gli altri passi mostrano tutto il motore.
const VICINO := {
	"termostato_tolto": [Vector3(-230, -190, 25), 0.7, Vector2(2.75, 0.8)],
	"spaccato": [Vector3(-170, 0, 0), 0.85, Vector2(0.5, 0.15)], "giri": [Vector3(-170, 0, 0), 0.85, Vector2(0.62, 0.12)],
	"olio": [Vector3(-120, 0, 0), 0.95, Vector2(2.55, 0.12)],
	"accensione_tolta": [Vector3(-270, 0, -60), 0.81, Vector2(2.5, 0.35)], "aspirazione_tolta": [Vector3(-230, 0, 120), 0.98, Vector2(-0.6, 0.35)], "scarico_tolto": [Vector3(-150, 0, -150), 0.94, Vector2(2.6, 0.15)],
	"puleggia_tolta": [Vector3(-60, 230, 0), 0.77, Vector2(0.5, 0.15)], "carter_tolto": [Vector3(-170, 220, 0), 0.89, Vector2(0.45, 0.15)], "cinghia_tolta": [Vector3(-180, 210, 0), 0.81, Vector2(0.4, 0.12)], "pompa_tolta": [Vector3(-130, 200, -40), 0.68, Vector2(0.45, 0.12)],
	"coperchio_tolto": [Vector3(-330, 0, 0), 0.81, Vector2(0.6, 0.75)], "camme_tolte": [Vector3(-330, 20, 0), 0.89, Vector2(0.6, 0.6)], "punterie_tolte": [Vector3(-330, 0, 0), 0.72, Vector2(0.6, 0.8)],
	"testata_tolta": [Vector3(-330, 0, 0), 1.10, Vector2(0.6, 0.3)], "valvole_tolte": [Vector3(-400, 0, 0), 1.06, Vector2(0.6, 0.15)], "olio_scolato": [Vector3(90, -90, 60), 0.75, Vector2(2.4, -0.5)], "filtro_olio_tolto": [Vector3(2, 62, -150), 0.7, Vector2(1.6, -0.05)], "coppa_tolta": [Vector3(20, 0, 0), 1.02, Vector2(0.6, -0.35)],
	"pistoni_tolti": [Vector3(-200, 0, 0), 1.19, Vector2(0.6, 0.35)], "volano_tolto": [Vector3(0, -160, 30), 0.81, Vector2(-2.2, 0.2)], "valvola_olio_tolta": [Vector3(30, 180, -80), 0.6, Vector2(0.9, 0.0)], "pompa_olio_tolta": [Vector3(0, 100, 0), 0.81, Vector2(0.5, 0.1)], "albero_tolto": [Vector3(20, 0, 0), 0.98, Vector2(0.6, -0.45)],
}
const DURATE := {"giri": 5.0, "olio": 3.0, "camme_tolte": 1.4, "testata_tolta": 1.2, "valvole_tolte": 1.6, "pistoni_tolti": 1.4}

var centro := Vector3(-0.27, -0.54, -0.165)
var SGUARDI := {}
var gradi := 0.0           ## Manovella, 0 = PMS di scoppio del cilindro 1.
var moti: Dictionary
var voci: Array[Dictionary] = []
var gruppo := Node3D.new() ## Il motore, nel suo sistema.
var auto: Sterzo           ## L'avantreno attorno al motore, finche' non lo si estrae.
var _stato_passi := {}
var _cinghia: MeshInstance3D
var _linea := []
var _vert := []            ## Per ogni vertice della cinghia: [ascissa, distanza, y, normale (tangente, fuori, y)].
var _arrays := []
var _cinghia_a := INF
var _gocce: MultiMeshInstance3D

## 0 = motore spento, 1 = l'olio in pressione ha raggiunto tutti i perni.
var olio := 0.0:
	set(v):
		olio = v
		if _gocce:
			_gocce.multimesh.visible_instance_count = roundi(v * _gocce.multimesh.instance_count)
var giri := 0.0:
	set(v):
		giri = 0.0 if v >= 6.0 else v
		gradi = fposmod(giri, 2.0) * 360.0
		_posa()
var spaccato := 0.0:
	set(v):
		spaccato = v
		_vela()
		estratto = estratto
var estratto := 0.0:
	set(v):
		estratto = v
		gruppo.position = Punti.punto("motore") / 1000.0
		if auto:
			auto.position = Vector3(1.2, 0, 0) * v
			auto.visible = v < 1.0 and spaccato < 0.3  # in trasparenza ruote e gambe coprirebbero la vista


func _set(nome: StringName, v: Variant) -> bool:
	if not MOSSE.has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if MOSSE.has(String(nome)) else null


func monta(usato: bool, con_auto := true) -> void:
	var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/motore.json"))
	moti = dati.moti
	_linea = dati.cinghia
	gruppo.name = "Motore"
	add_child(gruppo)
	for s in dati.sedi:
		var dove := Transform3D(Basis(), Vector3(s.p[0], s.p[1], s.p[2]))
		if s.has("base"):
			dove.basis = Basis(Vector3(s.base[0][0], s.base[0][1], s.base[0][2]), Vector3(s.base[1][0], s.base[1][1], s.base[1][2]), Vector3(s.base[2][0], s.base[2][1], s.base[2][2]))
		var modello := Parte.carica(s.id).modello(_stato(s.id, usato))
		if not MOBILI.has(s.id):
			_voce(s.nome, s.id, "", modello, dove)
			continue
		var fermo := Node3D.new()
		var parti := Parte.separa(modello)
		_voce(s.nome, s.id, "", fermo, dove)
		for n in parti:
			if n in MOBILI[s.id]:
				# Il cappello di biella resta riconoscibile: "biella cappello 0".
				_voce("%s %s" % [s.nome, n] if s.id != "biella" else "biella %s %s" % [n, s.nome.get_slice(" ", 1)], s.id, n, parti[n], dove)
			else:
				fermo.add_child(parti[n])
	_prepara_cinghia()
	_prepara_olio(dati.olio)
	for k in VICINO:
		SGUARDI[k] = [(VICINO[k][0] + Punti.punto("motore")) / 1000.0, VICINO[k][1], VICINO[k][2]]
	if con_auto:
		auto = Sterzo.new()
		auto.name = "Auto"
		add_child(auto)
		auto.monta(usato)
	estratto = 0.0
	_posa()


func _voce(nome: String, id: String, materiale: String, nodo: Node3D, dove: Transform3D) -> void:
	_metti(nome, nodo, dove, gruppo)
	var mosse := []
	for passo in MOSSE:
		var trovata: Array = []
		for m in MOSSE[passo]:
			if nome.begins_with(m[0]) and (trovata.is_empty() or m[0].length() > trovata[0].length()):
				trovata = m
		if trovata:
			mosse.append([passo] + trovata)
	voci.append({"nome": nome, "id": id, "materiale": materiale, "nodo": nodo, "sede": dove, "mosse": mosse, "indice": int(nome.right(1))})


## Rotazione oraria vista dalla distribuzione, attorno a un asse parallelo all'albero. mm.
static func orario(g: float, su := 0.0, indietro := 0.0) -> Transform3D:
	var b := Basis(Vector3.UP, -deg_to_rad(g))
	var p := Vector3(-su, 0, indietro)
	return Transform3D(b, p - b * p)


func spinotto(g: float) -> float:
	var a := deg_to_rad(g)
	return moti.manovella * cos(a) + sqrt(moti.biella ** 2 - (moti.manovella * sin(a)) ** 2)


## Corsa della valvola ("a0" = aspirazione del cilindro 1): camma meno gioco.
func alzata(g: float, valvola: String) -> float:
	var d: float = (fposmod(g - moti.valvole[valvola] + 360.0, 720.0) - 360.0) / 2.0 / moti.semidurata_camma
	return maxf(0.0, (moti.alzata * (1.0 - d * d) ** 2 if absf(d) < 1.0 else 0.0) - moti.gioco[valvola[0]])


## Fase del cilindro (0-3), indice in FASI.
func fase(cilindro: int) -> int:
	return int(fposmod(gradi - moti.scoppi[cilindro], 720.0) / 180.0) % 4


func _dove(v: Dictionary) -> Transform3D:
	var id: String = v.id
	var m: Transform3D = v.sede
	if id in CON_ALBERO or v.materiale == "rotore_interno":
		return orario(gradi) * m
	if id in CON_CAMME:
		return orario(gradi * moti.rapporti.camme, moti.asse_camme) * m
	match v.materiale:
		"rullo":
			return orario(gradi * moti.rapporti.tenditore, moti.tenditore[0], moti.tenditore[1]) * m
		"rotore_esterno":
			return orario(gradi * 8.0 / 9.0, ECCENTRICITA_POMPA) * m
		"puleggia", "girante", "tacca":
			var asse: Array = moti[id.trim_suffix("_acqua")]
			return orario(gradi * moti.rapporti[id.trim_suffix("_acqua")], asse[0], asse[1]) * m
	if id in ["pistone", "fasce_pistone"]:
		var f: float = moti.fase_cilindri[v.indice]
		return Transform3D(Basis(), Vector3(spinotto(f) - spinotto(gradi + f), 0, 0)) * m
	if id in ["biella", "vite_biella", "semicuscinetto_biella"]:
		var c := int(v.nome.get_slice(" ", 1)) if id == "vite_biella" else int(v.indice)
		var a := deg_to_rad(gradi + moti.fase_cilindri[c])
		var r: float = moti.manovella
		var p0 := Vector3(-r * cos(deg_to_rad(moti.fase_cilindri[c])), 0, 0)
		var piega := -rad_to_deg(asin(r * sin(a) / moti.biella))
		return Transform3D(Basis(), Vector3(-r * cos(a), 0, -r * sin(a))) * orario(piega) * Transform3D(Basis(), -p0) * m
	if id in ["valvola_aspirazione", "valvola_scarico", "punteria", "piattello_valvola", "molla_valvola"]:
		var giu := alzata(gradi, v.nome.get_slice(" ", 1))
		if id == "molla_valvola":
			return m * Transform3D(Basis.from_scale(Vector3((34.5 - giu) / 34.5, 1, 1)), Vector3.ZERO)
		return Transform3D(Basis(), Vector3(giu, 0, 0)) * m
	return m


func _posa() -> void:
	if voci.is_empty():
		return
	for v in voci:
		var t := _dove(v)
		var visibile := true
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			if k == 0.0:
				continue
			if m[2] is Vector3:
				t.origin += m[2] * k
			else:
				var verso := -1.0 if v.id.begins_with("dado") else 1.0
				var esce := (110.0 if v.id == "filtro_olio" else 75.0) * k * verso
				t = t * Transform3D(Basis(Vector3.UP, TAU * minf(60.0 * k, 20.0) / 1.25), Vector3(0, esce, 0))
			visibile = visibile and (k < 1.0 or m.size() > 5)
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile
	_muovi_cinghia()


# --- Olio -------------------------------------------------------------------------------------------------------------
## Una goccia per punto, in ordine di distanza dalla coppa: [distanza, x, y, z]. Si vedono anche dietro i pezzi, che sono pieni.
func _prepara_olio(punti: Array) -> void:
	var sfera := SphereMesh.new()
	sfera.radius = 0.0042
	sfera.height = 0.0084
	sfera.radial_segments = 10
	sfera.rings = 5
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(1.0, 0.66, 0.1)
	m.no_depth_test = true
	m.render_priority = 1
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sfera.material = m
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = sfera
	mm.instance_count = punti.size()
	for i in punti.size():
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(punti[i][1], punti[i][2], punti[i][3]) / 1000.0))
	mm.visible_instance_count = 0
	_gocce = MultiMeshInstance3D.new()
	_gocce.name = "Olio"
	_gocce.multimesh = mm
	gruppo.add_child(_gocce)


# --- Cinghia ----------------------------------------------------------------------------------------------------------
func _prepara_cinghia() -> void:
	var nodo: Node3D = pezzi["cinghia_distribuzione"]
	_cinghia = nodo if nodo is MeshInstance3D else nodo.find_children("*", "MeshInstance3D", true, false)[0]
	_cinghia.mesh = LibreriaMateriali.a_riposo(_cinghia.mesh)  # la grana corre con la gomma
	_arrays = _cinghia.mesh.surface_get_arrays(0)
	var tot: float = _linea.size() * 1.0
	for i in _arrays[Mesh.ARRAY_VERTEX].size():
		var uv: Vector2 = _arrays[Mesh.ARRAY_TEX_UV][i]
		var n: Vector3 = _arrays[Mesh.ARRAY_NORMAL][i]
		var q := _su_linea(uv.x * tot)
		var t := Vector2(-q[1].y, q[1].x)
		_vert.append([uv.x * tot, (0.5 - uv.y) * 20.0, _arrays[Mesh.ARRAY_VERTEX][i].y, Vector3(Vector2(-n.x, n.z).dot(t), Vector2(-n.x, n.z).dot(q[1]), n.y)])


## [punto (su, indietro), normale verso l'esterno] all'ascissa s, in mm.
func _su_linea(s: float) -> Array:
	var n := _linea.size()
	var x := fposmod(s, n)
	var k := int(x)
	var a: Array = _linea[k % n]
	var b: Array = _linea[(k + 1) % n]
	var f := x - k
	return [Vector2(lerpf(a[0], b[0], f), lerpf(a[1], b[1], f)), Vector2(lerpf(a[2], b[2], f), lerpf(a[3], b[3], f)).normalized()]


## La cinghia corre coi suoi denti: ogni vertice avanza lungo il percorso, il resto della forma non cambia.
func _muovi_cinghia() -> void:
	if _cinghia_a == gradi or not pezzi["cinghia_distribuzione"].visible:
		return
	_cinghia_a = gradi
	var via: float = -gradi / 360.0 * moti.giro_cinghia
	var punti := PackedVector3Array()
	var normali := PackedVector3Array()
	for v in _vert:
		var q := _su_linea(v[0] + via)
		var p: Vector2 = q[0] + q[1] * v[1]
		var n: Vector2 = Vector2(-q[1].y, q[1].x) * v[3].x + q[1] * v[3].y
		punti.append(Vector3(-p.x / 1000.0, v[2], p.y / 1000.0))
		normali.append(Vector3(-n.x, v[3].z, n.y))
	_arrays[Mesh.ARRAY_VERTEX] = punti
	_arrays[Mesh.ARRAY_NORMAL] = normali
	var materiale := _cinghia.mesh.surface_get_material(0)
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _arrays, [], {}, LibreriaMateriali.FORMATO_RIPOSO)
	m.surface_set_material(0, materiale)
	m.set_meta("riposo", true)
	_cinghia.mesh = m


# --- Vista in trasparenza ---------------------------------------------------------------------------------------------
func _vela() -> void:
	_vela_mesh(_da_velare(), spaccato)


func _da_velare() -> Array:
	var out := []
	for v in voci:
		if v.id in VELATI and not v.materiale:
			out.append_array(mesh_di(v.nodo))
	return out


func rivestito() -> void:
	_ricorda(_da_velare())
	_vela()
