class_name Clima
extends GruppoAuto
## Climatizzatore sull'auto: compressore con la sua frizione, condensatore, valvola, evaporatore, tubi, e la stazione di ricarica attaccata alle prese.
## Il motore e' quello della vista Motore, senza i pezzi che nella versione col clima sono diversi. Posizioni, moti e strada del gas da dati/clima.json (blender/clima.py).
## Pressioni e temperature da ClimaGas.

const AL_POSTO_DI := ["cinghia_servizi", "puleggia_albero_motore", "alternatore", "supporto_motore", "vite_accessori alternatore"]  ## Come in tests/clima.py.
const MOSSE := {
	"cinghia_tolta": [["cinghia_clima", DX * 110, 0.0, 1.0]],
	"tenditore_tolto": [["tenditore_clima", DX * 110, 0.0, 1.0]],
	"frizione_tolta": [["vite_piattello_clima", "vite", 0.0, 0.3], ["piattello_clima", DX * 130, 0.25, 1.0], ["seeger_clima", DX * 120, 0.45, 1.0], ["puleggia_clima", DX * 130, 0.55, 1.0], ["bobina_clima", DX * 130, 0.7, 1.0]],
	"tubi_tolti": [["vite_clima_m6 mandata", "vite", 0.0, 0.35], ["vite_clima_m6 aspirazione", "vite", 0.0, 0.35], ["tappo_alta_clima", SU * 60, 0.0, 1.0], ["tappo_bassa_clima", SU * 60, 0.0, 1.0], ["dado_clima_m6 entrata", "dado", 0.1, 0.45], ["dado_clima_m6 valvola", "dado", 0.1, 0.45],
		["tubo_mandata_clima", SU * 190, 0.4, 1.0], ["tubo_aspirazione_clima", SU * 190 - DIETRO * 40, 0.4, 1.0], ["or_clima_grande", SU * 60, 0.6, 1.0], ["or_clima_medio mandata", SU * 60, 0.6, 1.0], ["or_clima_medio entrata", DX * 60, 0.6, 1.0]],
	"compressore_tolto": [["vite_clima_m10 compressore", "vite", 0.0, 0.4], ["compressore_clima", DIETRO * 60, 0.35, 1.0], ["compressore_clima", -SU * 300, 0.6, 1.0]],
	"alternatore_tolto": [["vite_clima_m10 alternatore", "vite", 0.0, 0.4], ["alternatore_clima", -SU * 280, 0.4, 1.0]],
	"staffa_tolta": [["vite_staffa_clima", "vite", 0.0, 0.4], ["staffa_clima", DIETRO * 60 - SU * 260, 0.4, 1.0]],
	"sensore_tolto": [["sensore_pressione_clima", "vite", 0.0, 1.0]],
	"liquido_tolto": [["dado_clima_m6 uscita", "dado", 0.0, 0.35], ["tubo_liquido_clima", SU * 190, 0.4, 1.0], ["or_clima_piccolo", DX * 60, 0.6, 1.0]],
	"condensatore_tolto": [["vite_clima_m6 filtro", "vite", 0.0, 0.3], ["staffa_filtro_clima", -DIETRO * 120, 0.25, 1.0], ["vite_clima_m6 condensatore", "vite", 0.2, 0.5], ["filtro_disidratatore", -DIETRO * 320, 0.45, 1.0], ["condensatore_clima", -DIETRO * 320, 0.5, 1.0]],
	"valvola_tolta": [["vite_valvola_clima", "vite", 0.0, 0.4], ["valvola_espansione", -DIETRO * 160, 0.4, 1.0]],
	"filtro_tolto": [["filtro_abitacolo", -SU * 240, 0.0, 1.0]],
	"evaporatore_tolto": [["vite_condensa_clima", "vite", 0.0, 0.3], ["vaschetta_condensa", DX * -170, 0.3, 1.0], ["scatola_clima", DIETRO * 260, 0.45, 1.0], ["termostato_clima", -SU * 200, 0.7, 1.0], ["evaporatore_clima", -SU * 260, 0.7, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Il giro: compressore, condensatore davanti al radiatore, filtro, tubo sottile, valvola sulla paratia, evaporatore dentro l'abitacolo, tubo grosso, di nuovo compressore."],
	["Accendi il clima", "acceso", 1.0, "La bobina attira il piattello: clac, l'albero gira con la puleggia. Rosso: gas caldo a circa 12 bar. Arancio: liquido. Azzurro: gas freddo a circa 2 bar. Il freddo nasce DOPO la valvola, dove il liquido può finalmente bollire."],
	["Spegni", "acceso", 0.0, "Il piattello si stacca, la puleggia gira a vuoto. Dopo un po' le due pressioni diventano uguali: 5,6 bar a 25 gradi. Quel numero dice la temperatura, NON quanto gas c'è."],
	["Segui il filo della frizione", "fili", 1.0, "Verde: relè T05, fusibile F19, un filo solo fino alla spina L20, poi la massa C11 davanti a destra. Se la frizione slitta si misura qui, ai due capi del filo, col clima acceso."],
	["Segui il sensore di pressione", "fili", 2.0, "Giallo: tre fili tra la centralina motore e K120, sul tubo del liquido. Massa, 5 volt e segnale. È lui che dà il permesso al compressore."],
	["Segui la richiesta", "fili", 3.0, "Celeste: dal pulsante H80 al termostato N86, sulla scatola dell'aria, poi attraverso la paratia fino alla centralina motore. Le masse vanno a C11 e C16. Se l'evaporatore gela, il termostato interrompe la richiesta."],
	["Rimetti a posto i colori", "fili", 0.0, "Sull'auto questi fili sono nastrati dentro i fasci grandi, tutti neri. Qui li vedi da soli per poterli seguire."],
	["Attacca la stazione", "collegata", 1.0, "Occhiali e guanti: il gas liquido congela la pelle a meno 26 gradi. Rosso sull'alta, blu sulla bassa: le prese sono di misura diversa, non si scambiano. Chi lo fa di mestiere ha l'attestato F-gas."],
	["Recupera il gas", "vuotato", 1.0, "Mai all'aria: è vietato e scalda il pianeta 1400 volte più dell'anidride carbonica. La stazione lo pesa: 500 grammi sono giusti. Segna anche quanto olio è uscito."],
	["Richiudi", "spaccato", 0.0, "Circuito a zero: adesso si può aprire. Stacca la batteria. Da qui in poi, appena apri un tubo lo tappi: l'olio beve l'umidità dell'aria."],
	["Via ruota destra e riparo", "ruota_via", 1.0, "Cavalletti sotto la scocca. Scosta la stazione. Per farti vedere bene tolgo dal disegno anche sospensioni e sterzo: sull'auto restano dove sono."],
	["Togli la cinghia", "cinghia_tolta", 1.0, "Chiave sul tenditore, tira, sfila. Prima fai un disegno del giro. Ora gira a mano la puleggia del compressore: deve essere muta."],
	["Togli il tenditore", "tenditore_tolto", 1.0, "Una vite sola. Gira il rullo con un dito: se gratta o fischia, si cambia tutto il tenditore. La molla dentro non si apre."],
	["Smonta la frizione", "frizione_tolta", 1.0, "Si può fare anche col compressore montato e il gas dentro. Vite centrale, piattello, anello elastico, puleggia, bobina. Conserva gli spessori sotto il piattello: fanno il gioco di mezzo millimetro."],
	["Stacca i tubi", "tubi_tolti", 1.0, "Una vite M6 ciascuno. SOLO a circuito vuoto. Gli anelli verdi si buttano. Tappi subito, su tubi e compressore."],
	["Togli il compressore", "compressore_tolto", 1.0, "Spina L20 staccata, poi tre viti M10 sulla staffa. Esce da sotto e pesa quasi 5 chili. Vuota l'olio in un misurino: quanto ne esce dice quanto metterne nel nuovo."],
	["Togli l'alternatore", "alternatore_tolto", 1.0, "Col clima l'alternatore è diverso e sta dietro, sulla stessa staffa. Batteria staccata: il suo cavo grosso è sempre in tensione."],
	["Togli la staffa", "staffa_tolta", 1.0, "Quattro viti nel basamento, 50 Nm al ritorno. Regge compressore, alternatore e tenditore: se è storta la cinghia scappa."],
	["Svita il sensore di pressione", "sensore_tolto", 1.0, "Chiave da 14 e circuito VUOTO: è avvitato dentro il gas. Tre fili: massa, 5 volt, segnale."],
	["Stacca il tubo del liquido", "liquido_tolto", 1.0, "Il più sottile: porta liquido. Se trovi un punto freddo a metà tubo, lì è schiacciato."],
	["Togli il condensatore", "condensatore_tolto", 1.0, "Paraurti, griglia e ripari già via: vista 'Carrozzeria'. Esce col filtro disidratatore attaccato. Aperto il circuito, il filtro si cambia SEMPRE: beve umidità in poche ore."],
	["Togli la valvola", "valvola_tolta", 1.0, "Sulla paratia, dal vano motore. Due viti lunghe la stringono contro i tubi dell'evaporatore. Brina solo qui, a clima acceso: è bloccata chiusa."],
	["Sfila il filtro abitacolo", "filtro_tolto", 1.0, "Sotto la consolle, si sfila in basso. Ogni 20.000 chilometri; se fai poca strada, una volta l'anno. Guarda la freccia dell'aria. È il primo pezzo da guardare quando esce poca aria."],
	["Apri fino all'evaporatore", "evaporatore_tolto", 1.0, "Il lavoro più lungo: via plancia e scatola dell'aria (vista 'Plancia'). Vaschetta della condensa, gusci, sonda del termostato, evaporatore. La sonda va rimessa nelle STESSE alette."],
	["Rimetti l'evaporatore", "evaporatore_tolto", 0.0, "Nuovo: 40 cm³ d'olio in più nel circuito. Versa un bicchiere d'acqua nella vaschetta: deve uscire sotto l'auto, non sul tappeto."],
	["Filtro abitacolo nuovo", "filtro_tolto", 0.0, "Freccia nel verso dell'aria. Con quello a carboni passano anche meno odori."],
	["Rimetti la valvola", "valvola_tolta", 0.0, "Anelli nuovi, bagnati con olio PAG 46. Mai grasso, mai olio motore. Facce pulite: un graffio qui perde per sempre."],
	["Rimetti il condensatore", "condensatore_tolto", 0.0, "Filtro disidratatore nuovo, tolto dal sacchetto all'ultimo momento. Olio: 40 cm³ per il condensatore, 15 per il filtro."],
	["Collega il liquido", "liquido_tolto", 0.0, "Anelli verdi nuovi e oliati. Raccordi M6: da 7 a 11 Nm, manuale Fiat. Troppo stretto schiaccia l'anello e perde."],
	["Avvita il sensore", "sensore_tolto", 0.0, "Anello nuovo e oliato, 8 Nm. Poi confronta: scanner e manometro devono dire lo stesso numero."],
	["Rimetti la staffa", "staffa_tolta", 0.0, "Facce pulite. Quattro viti a 50 Nm, in croce."],
	["Rimetti l'alternatore", "alternatore_tolto", 0.0, "Viti a mano prima di stringere. Cavo grosso ben fermo, col suo cappuccio."],
	["Rimetti il compressore", "compressore_tolto", 0.0, "Tre viti M10 a 50 Nm, manuale Fiat. Olio: tanto quanto ne è uscito dal vecchio. Poi dieci giri a mano: l'olio non deve restare tutto davanti alle spirali."],
	["Collega i tubi grossi", "tubi_tolti", 0.0, "9 Nm sul compressore. Prima infila il tubo dritto con le dita, poi la vite: tirandolo con la vite pizzichi l'anello."],
	["Rimonta la frizione", "frizione_tolta", 0.0, "Bobina con la spina nella sua tacca, puleggia, anello elastico col lato piatto verso fuori, piattello. Poi lo spessimetro: tra 0,35 e 0,65 millimetri, in tre punti."],
	["Rimetti il tenditore", "tenditore_tolto", 0.0, "Il dentino dietro entra nel suo foro sulla staffa: se non entra, la molla non lavora."],
	["Rimetti la cinghia", "cinghia_tolta", 0.0, "Cinque gole dentro cinque gole. Controlla ogni puleggia col dito: una gola saltata e la cinghia se ne va in dieci minuti, con l'alternatore."],
	["Rimetti riparo e ruota", "ruota_via", 0.0, "Bulloni a mano, poi in croce ad auto a terra. Riavvicina la stazione."],
	["Vuoto, tenuta e carica", "vuotato", 0.0, "Vuoto almeno mezz'ora, dieci minuti di attesa: non deve risalire. Poi olio, tracciante e 500 grammi, a peso. Provaci tu: Diagnosi, scheda 'Gas clima'."],
	["Prova a clima acceso", "acceso", 1.0, "Bassa circa 2, alta circa 12, aria a 6 gradi dopo dieci minuti. Passa il cercafughe sui raccordi che hai aperto."],
	["Spegni tutto", "acceso", 0.0, "Aspetta che le due lancette si avvicinino. Staccando subito, l'alta spruzza."],
	["Stacca la stazione", "collegata", 0.0, "Motore spento. Chiudi i pomelli, stacca, tappi sulle prese: il tappo è la seconda tenuta. Scrivi sull'etichetta quanti grammi e quando."],
]
const SGUARDI := {
	"spaccato": [Vector3(-0.38, -0.5, -0.15), 1.75, Vector2(0.75, 0.42)],
	"acceso": [Vector3(-0.38, -0.5, -0.12), 1.7, Vector2(0.6, 0.4)],
	"collegata": [Vector3(-0.3, -0.05, -0.4), 2.7, Vector2(2.2, 0.35)],
	"fili": [Vector3(-0.34, -0.42, 0.0), 1.95, Vector2(0.95, 0.6)],
	"vuotato": [Vector3(-0.53, 0.09, -0.76), 0.95, Vector2(2.95, 0.3)],
	"ruota_via": [Vector3(-0.3, -0.35, -0.05), 1.5, Vector2(0.6, 0.2)],
	"cinghia_tolta": [Vector3(-0.22, -0.28, -0.03), 0.95, Vector2(0.55, 0.12)],
	"tenditore_tolto": [Vector3(-0.3, -0.28, 0.0), 0.7, Vector2(0.6, 0.15)],
	"alternatore_tolto": [Vector3(-0.2, -0.36, 0.02), 0.95, Vector2(0.6, 0.1)],
	"staffa_tolta": [Vector3(-0.24, -0.36, 0.03), 0.95, Vector2(0.6, 0.1)],
	"sensore_tolto": [Vector3(-0.05, -0.34, -0.54), 0.6, Vector2(1.0, 0.4)],
	"frizione_tolta": [Vector3(-0.34, -0.24, 0.12), 0.62, Vector2(0.75, 0.2)],
	"tubi_tolti": [Vector3(-0.4, -0.42, 0.1), 0.95, Vector2(0.55, 0.6)],
	"compressore_tolto": [Vector3(-0.28, -0.36, 0.13), 0.95, Vector2(0.6, 0.1)],
	"liquido_tolto": [Vector3(-0.3, -0.45, -0.2), 1.5, Vector2(1.0, 0.6)],
	"condensatore_tolto": [Vector3(-0.16, -0.68, -0.6), 1.25, Vector2(2.6, 0.3)],
	"valvola_tolta": [Vector3(-0.66, -0.63, 0.25), 0.7, Vector2(2.3, 0.45)],
	"filtro_tolto": [Vector3(-0.45, -0.6, 0.38), 0.95, Vector2(-0.65, 0.12)],
	"evaporatore_tolto": [Vector3(-0.5, -0.62, 0.42), 1.15, Vector2(-0.65, 0.15)],
}
## Quali strade del cablaggio colora ogni valore di `fili`: [da, a], sui nomi di dati/percorsi_clima.json, e la tinta.
const STRADE_FILI := {
	1: [[["B1 Y", "L20"], ["L20", "massa C11"]], Color(0.25, 0.95, 0.45)],
	2: [[["M10 B", "K120"]], Color(1.0, 0.85, 0.15)],
	3: [[["H80 B", "N86"], ["N86", "M10 B"], ["N86", "massa C11"], ["H80 B", "massa C16"]], Color(0.25, 0.8, 1.0)],
}
const ATTORNO := {"elettrico": ["centralina_motore", "centralina_vano_motore", "fusibile", "rele"]}
const SCOPERTI := ["fusibile F19", "rele T05"]    ## Della scatola dei fusibili si montano solo quelli del clima.
const VELATI := ["alternatore_clima", "staffa_clima", "tenditore_clima", "compressore_clima cassa", "condensatore_clima", "filtro_disidratatore alluminio", "tubo_mandata_clima", "tubo_aspirazione_clima", "tubo_liquido_clima", "valvola_espansione alluminio", "evaporatore_clima", "scatola_clima", "vaschetta_condensa", "radiatore_clima", "elettroventola_clima telaio", "filtro_abitacolo", "vaschetta_clima"]
## Lo stato del gas in ogni tratto: colore e grandezza della pallina (mm). Il liquido e' piccolo e fitto, il gas largo.
const GAS := {
	"compressore": [Color(0.95, 0.25, 0.12), 8.0], "mandata": [Color(0.98, 0.16, 0.06), 8.0], "condensatore": [Color(1.0, 0.45, 0.1), 7.0], "liquido": [Color(1.0, 0.68, 0.18), 4.5],
	"valvola": [Color(0.35, 0.85, 1.0), 5.0], "evaporatore": [Color(0.3, 0.7, 1.0), 7.0], "aspirazione": [Color(0.2, 0.45, 1.0), 9.0],
}
const PALLINE := 78
const VELOCE := 420.0     ## mm al secondo, solo per farlo vedere.
const GIRI := 200.0       ## Gradi al secondo dell'albero motore: rallentato, per vederlo.

var centro := Vector3(-0.38, -0.55, -0.1)
var motore: Motore
var quadro := QuadroStazione.new()
var linee := {}
var palline: Array[MeshInstance3D] = []
var angolo := 0.0         ## Albero motore, gradi.
var angolo_compressore := 0.0
var corsa := 0.0
var _strada := PackedVector3Array()
var _ascissa := PackedFloat32Array()
var _tratto := []
var _tinte := {}
var _fuori := []
var _cavi := {}            ## dati/percorsi_clima.json: tratti e strade del cablaggio.

var spaccato := 0.0:
	set(v):
		spaccato = v
		motore.spaccato = v
		_velature()
var acceso := 0.0:
	set(v):
		acceso = v
		_posa()
		_lancette()
var collegata := 0.0:
	set(v):
		collegata = v
		_posa()
		_lancette()
## 0 = fili come sull'auto; 1 frizione, 2 sensore, 3 richiesta: quel ramo si accende e il resto si guarda attraverso.
var fili := 0.0:
	set(v):
		fili = v
		_velature()
## 1 = ruota destra tolta, avantreno fuori dal disegno, stazione scostata.
var ruota_via := 0.0:
	set(v):
		ruota_via = v
		_posa()
## 0 = carico, 1 = gas tirato fuori.
var vuotato := 0.0:
	set(v):
		vuotato = v
		_lancette()


func file() -> String:
	return "clima"


func attorno() -> Dictionary:
	return ATTORNO


func esclusi() -> Array:
	if _fuori.is_empty():
		for v: Dictionary in _dati("elettrico").sedi:
			if (v.id == "fusibile" or v.id == "rele") and not v.nome in SCOPERTI:
				_fuori.append(v.nome)
	return _fuori


func mosse() -> Dictionary:
	return MOSSE


func monta(usato: bool) -> void:
	motore = Motore.new()
	motore.name = "Motore"
	add_child(motore)
	motore.monta(usato)
	for v in motore.voci.duplicate():
		if AL_POSTO_DI.any(func(n: String) -> bool: return v.nome.begins_with(n)):
			motore.voci.erase(v)
			motore.pezzi.erase(v.nome)
			v.nodo.free()
	super.monta(usato)
	for k: String in _dati("clima").linee:
		linee[k] = PackedVector3Array(_dati("clima").linee[k].map(_v))
		for p: Vector3 in linee[k]:
			_ascissa.append(0.0 if _strada.is_empty() else _ascissa[-1] + _strada[-1].distance_to(p))
			_strada.append(p)
			_tratto.append(k)
	for k: String in GAS:
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = GAS[k][0]
		_tinte[k] = m
	var sfera := SphereMesh.new()
	sfera.radius = 0.001
	sfera.height = 0.002
	sfera.radial_segments = 16
	sfera.rings = 8
	for i in PALLINE:
		var n := MeshInstance3D.new()
		n.mesh = sfera
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visible = false
		n.material_override = _tinte.compressore
		add_child(n)
		palline.append(n)
	var nodi := {}
	for n: String in QuadroStazione.SCALE:
		nodi[n] = pezzi["stazione_clima lancetta_" + n]
	quadro.prepara(moti.quadranti, nodi)
	add_child(quadro)
	_posa()
	_lancette()


## Quello che segnano i manometri: sempre dai conti di ClimaGas.
func letture() -> Dictionary:
	var x := ClimaGas.SANO.duplicate()
	x.gas = 500.0 * (1.0 - vuotato)
	if acceso > 0.5 and vuotato < 0.5:
		var r := ClimaGas.regime(x)
		return {"alta": r.alta, "bassa": r.bassa, "gas": x.gas}
	var p := maxf(ClimaGas.fermo(x), 0.0)
	return {"alta": p, "bassa": p, "gas": x.gas}


func _lancette() -> void:
	if quadro.get_parent() == null:
		return
	var l := letture() if collegata > 0.5 else {"alta": 0.0, "bassa": 0.0, "gas": 500.0}
	quadro.mostra({"alta": l.alta, "bassa": l.bassa})
	quadro.scrivi("R134a\nRecuperato\n%d g" % roundi(500.0 - l.gas) if vuotato > 0.0 else "R134a  500 g\nAlta %s bar\nBassa %s bar" % [Paziente.virgola(l.alta), Paziente.virgola(l.bassa)] if collegata > 0.5 else "R134a\nPronta")


func _process(delta: float) -> void:
	if acceso < 0.5 or smontato():
		return
	avanza(delta)


func smontato() -> bool:
	return _stato_passi.values().any(func(v: float) -> bool: return v > 0.0)


## Fa girare pulegge, spirali e gas.
func avanza(secondi: float) -> void:
	angolo = fposmod(angolo + GIRI * secondi, 36000.0)
	if acceso > 0.5:
		angolo_compressore = fposmod(angolo_compressore + GIRI * secondi * rapporto("compressore"), 36000.0)
	corsa = fposmod(corsa + VELOCE * secondi, _ascissa[-1])
	_posa()
	_bolle()


func rapporto(chi: String) -> float:
	return moti.raggi.albero / moti.raggi[chi]


func moto(nome: String) -> Transform3D:
	var gira := func(asse: Array, g: float) -> Transform3D: return Motore.orario(g, asse[0], asse[1])
	if nome.begins_with("puleggia_clima"):
		return gira.call(moti.asse_compressore, angolo * rapporto("compressore"))
	if nome.begins_with("piattello_clima") or nome.begins_with("vite_piattello_clima") or nome == "compressore_clima albero":
		var t: Transform3D = gira.call(moti.asse_compressore, angolo_compressore)
		if nome.begins_with("piattello_clima disco"):
			t.origin -= DX * moti.traferro * clampf(acceso, 0.0, 1.0)
		return t
	if nome == "compressore_clima spirale_mobile":  # non gira su se stessa: descrive un cerchietto
		var a := deg_to_rad(angolo_compressore)
		return Transform3D(Basis(), (Vector3(cos(a), 0, -sin(a)) - Vector3(1, 0, 0)) * moti.orbita)
	if nome.begins_with("puleggia_motore_clima"):
		return gira.call(moti.asse_albero, angolo)
	if nome == "alternatore_clima puleggia":
		return gira.call(moti.asse_alternatore, angolo * rapporto("alternatore"))
	if nome == "tenditore_clima rullo":
		return gira.call(moti.asse_tenditore, -angolo * rapporto("tenditore"))
	if nome == "elettroventola_clima girante":
		var c := _v(moti.asse_ventola)
		var b := Basis(DIETRO, deg_to_rad(angolo * 1.7))
		return Transform3D(b, c - b * c)
	return Transform3D()


func _posa() -> void:
	super._posa()
	if voci.is_empty():
		return
	for v in voci:
		if v.id == "stazione_clima":
			v.nodo.visible = collegata > 0.5 and ruota_via < 0.5
		elif v.id in ["tappo_alta_clima", "tappo_bassa_clima"]:
			v.nodo.visible = v.nodo.visible and collegata < 0.5
	quadro.visible = collegata > 0.5 and ruota_via < 0.5
	if quadro.get_parent():
		quadro.mostra({})  # le lancette restano dove devono
	if motore.auto:
		motore.auto.visible = spaccato < 0.3 and ruota_via < 0.5
	if palline and (acceso < 0.5 or smontato()):
		for p in palline:
			p.visible = false


func _bolle() -> void:
	for i in PALLINE:
		var s := fposmod(corsa + _ascissa[-1] * i / PALLINE, _ascissa[-1])
		var k := clampi(_ascissa.bsearch(s), 1, _strada.size() - 1)
		var d := _ascissa[k] - _ascissa[k - 1]
		var tratto: String = _tratto[k]
		palline[i].visible = spaccato > 0.5
		palline[i].position = _strada[k - 1].lerp(_strada[k], 0.0 if d < 0.001 else (s - _ascissa[k - 1]) / d) / 1000.0
		palline[i].scale = Vector3.ONE * GAS[tratto][1]
		palline[i].material_override = _tinte[tratto]


func _velature() -> void:
	vela(VELATI, spaccato)
	vela(["centralina_vano_motore", "centralina_motore cassa", "comandi_clima pannello", "scatola_clima"], maxf(spaccato, 1.0 if fili > 0.0 else 0.0))
	var quale := int(roundf(fili))
	var accesi := tratti_di(quale)
	for v in voci:
		if v.id == "cablaggio_clima":
			v.nodo.material_override = _tinta_filo(quale) if v.materiale in accesi else null


## Tratti del cablaggio che fanno la strada `quale`: tra due spine, quelli che non hanno in comune andando alla sorgente.
func tratti_di(quale: int) -> Array:
	if not STRADE_FILI.has(quale):
		return []
	if _cavi.is_empty():
		_cavi = _dati("percorsi_clima").cablaggi.cablaggio_clima
	var out := []
	for coppia: Array in STRADE_FILI[quale][0]:
		var a: Array = _cavi.strade.get(coppia[0], [])
		var b: Array = _cavi.strade.get(coppia[1], [])
		for k in a + b:
			var nome := "tratto_%d" % int(k)
			if (k in a) != (k in b) and not nome in out:
				out.append(nome)
	return out


func _tinta_filo(quale: int) -> StandardMaterial3D:
	var nome := "filo %d" % quale
	if not _tinte.has(nome):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = STRADE_FILI[quale][1]
		m.no_depth_test = true            # si segue anche dietro i pezzi
		_tinte[nome] = m
	return _tinte[nome]


## Dopo LibreriaMateriali.vesti: il motore ha la sua trasparenza da rimettere.
func rivestito() -> void:
	motore.rivestito()
	_velature()
