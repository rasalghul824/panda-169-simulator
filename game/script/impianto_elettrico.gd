class_name ImpiantoElettrico
extends Montaggio
## Impianto elettrico di tutta l'auto: batteria, centraline, fusibili, sensori, utilizzatori e cavi, con il resto dell'auto in trasparenza.
## Posizioni da res://dati/elettrico.json (blender/elettrico.py), percorsi da res://dati/percorsi_elettrici.json (strumenti/percorsi_elettrici.py). Coordinate dell'auto, mm.

const SU := Vector3(-1, 0, 0)
const DIETRO := Vector3(0, 0, 1)
const DX := Vector3(0, 1, 0)
## Colori unificati dei fusibili, per ampere.
const COLORI_FUSIBILI := {5.0: Color("d9b98a"), 7.5: Color("8a4b22"), 10.0: Color("d92b2b"), 15.0: Color("3fa7e0"), 20.0: Color("f2d13a"), 30.0: Color("3bb559"), 40.0: Color("f08a24"), 60.0: Color("2b5fd9"), 70.0: Color("a8794a")}
## Il resto dell'auto, in trasparenza. Pezzi che nascono in sede: nelle coordinate del motore e in quelle dell'auto.
const SFONDO_MOTORE := ["blocco_motore", "testata", "coperchio_punterie", "coppa_olio", "collettore_aspirazione", "corpo_farfallato", "collettore_scarico", "termostato", "scatola_cambio", "campana_cambio"]
const SFONDO_AUTO := ["volante", "servofreno", "pedale_freno", "leva_freno_mano", "radiatore", "manicotto_superiore", "manicotto_inferiore", "vaschetta_acqua", "serbatoio_benzina", "tubo_scarico_centrale", "silenziatore_post"]
## Pezzi elettrici gia' modellati con altri gruppi.
const DEL_MOTORE := ["alternatore", "motorino_avviamento", "bobina_accensione", "rampa_iniettori", "sensore_giri", "sensore_fase", "sonda_lambda", "sonda_valle", "candela"]
const DELL_AUTO := ["centralina_abs", "piantone_sterzo", "elettroventola", "pompa_benzina", "valvola_vapori", "interruttore_inerziale", "ventola_abitacolo", "resistenza_ventola", "comandi_riscaldatore"]
const TINTA_CAVI := {"cablaggio_motore": Color("2f9e6e"), "cablaggio_anteriore": Color("2b6fb5"), "cablaggio_plancia": Color("8a5bc4"), "cablaggio_posteriore": Color("c2507c"), "cablaggio_fendinebbia": Color("d0a02a"), "cablaggio_porte": Color("2fa3a0"), "cablaggio_frecce": Color("e07b39"), "cablaggio_airbag": Color("ffe100"), "cavo_antenna": Color("f5f5f5")}
## Pezzi elettrici di carrozzeria e porte: file -> id.
const DI_ALTRI := {"carrozzeria": ["fendinebbia"], "porte": ["altoparlante", "serratura_porta", "alzacristallo_ant", "cablaggio_porta_ant", "cablaggio_porta_post", "serratura_portellone", "motorino_tergilunotto", "cablaggio_portellone", "maniglia_portellone", "luce_targa", "lampada_c5w", "terzo_stop", "lampada_w5w"], "interni": ["plafoniera_ant", "plafoniera_bagagliaio", "presa_accendisigari", "accendisigari", "lampada_c5w", "lampada_w5w", "cintura_ant"], "plancia": ["airbag_guida", "airbag_passeggero"]}
const USATI := ["fusibile F22", "rele T09"]  ## Nello stato usurato tra tanti fusibili se ne brucia uno.
const PIEGA := 190.0  ## mm di cavo che si piegano alzando un morsetto.
## Pezzi che si muovono, per ogni passo: [inizio del nome del pezzo, spostamento mm, da, a, resta in vista?].
const MOSSE := {
	"negativo_staccato": [["morsetto_negativo", SU * 60, 0.0, 1.0, true]],
	"positivo_staccato": [["morsetto_positivo", SU * 60, 0.0, 1.0, true]],
	"batteria_tolta": [["batteria", SU * 420, 0.0, 1.0], ["vaschetta_batteria", SU * 420, 0.5, 1.0]],
	"centralina_aperta": [["centralina_vano_motore coperchio", SU * 130 + DIETRO * 60, 0.0, 1.0]],
	"fusibili_tolti": [["fusibile F", "estrai", 0.0, 0.7, true], ["rele ", "estrai", 0.3, 1.0, true]],
	"lampade_tolte": [["lampada_h4", DIETRO * 120, 0.0, 1.0, true], ["lampada_py21w davanti", DIETRO * 90, 0.1, 1.0, true], ["lampada_wy5w destra", -DX * 70, 0.1, 1.0, true], ["lampada_wy5w sinistra", DX * 70, 0.1, 1.0, true]],
	"cavi_batteria_tolti": [["cavo_positivo", SU * 230, 0.0, 1.0], ["cavo_massa", SU * 230, 0.2, 1.0], ["cavo_alternatore", SU * 230, 0.4, 1.0]],
	"clacson_tolto": [["clacson", -DIETRO * 160, 0.0, 1.0]],
	"centralina_motore_tolta": [["centralina_motore", DIETRO * 40, 0.0, 0.3], ["centralina_motore", SU * 260, 0.3, 1.0]],
	"interruttori_tolti": [["interruttore_stop", DIETRO * 90, 0.0, 1.0], ["interruttore_freno_mano", SU * 90, 0.0, 1.0], ["interruttore_retromarcia", -DIETRO * 90, 0.2, 1.0], ["interruttore_inerziale", SU * 110, 0.2, 1.0]],
	"fanali_tolti": [["fanale_post", DIETRO * 190, 0.0, 1.0], ["lampada_p21w", DIETRO * 90, 0.0, 1.0], ["lampada_py21w dietro", DIETRO * 90, 0.0, 1.0]],
	"sensori_abs_tolti": [["sensore_abs_post destro", DX * 110, 0.0, 1.0], ["sensore_abs_post sinistro", -DX * 110, 0.0, 1.0]],
	"cablaggi_davanti_tolti": [["cablaggio_anteriore", SU * 260, 0.0, 1.0], ["cablaggio_motore", SU * 260, 0.0, 1.0], ["cablaggio_frecce", SU * 260, 0.0, 1.0], ["cablaggio_fendinebbia", -DIETRO * 260, 0.0, 1.0]],
	"cablaggio_posteriore_tolto": [["cablaggio_posteriore", SU * 260, 0.0, 1.0]],
	"sensori_staccati": [["sensore_temperatura", SU * 90, 0.0, 1.0], ["sensore_pressione", SU * 90, 0.0, 1.0], ["sensore_farfalla", SU * 90, 0.1, 1.0], ["attuatore_minimo", DIETRO * 90, 0.1, 1.0], ["pressostato_olio", DIETRO * 90, 0.2, 1.0], ["sensore_detonazione", DIETRO * 90, 0.2, 1.0],
		["sensore_giri", DIETRO * 90, 0.0, 1.0], ["sensore_fase", SU * 90, 0.0, 1.0], ["sonda_lambda", SU * 90, 0.2, 1.0], ["sonda_valle", -DX * 90, 0.2, 1.0]],
}
const PASSI := [
	["Segui l'avviamento", "circuito", 1.0, "Quattro cablaggi di colori diversi, più i cavi grossi della batteria. Sull'auto sono tutti neri: qui i colori servono a seguirli. Il resto dell'auto è in trasparenza."],
	["Segui l'iniezione", "circuito", 2.0, "Avviamento: dal polo positivo al motorino il cavo non ha fusibile. L'alternatore ricarica passando dallo stesso perno, come scrive il manuale Fiat."],
	["Segui i fari", "circuito", 3.0, "Iniezione: ogni sensore ha il suo ramo fino alla centralina motore. Dietro, l'inerziale e la pompa benzina."],
	["Segui gli stop", "circuito", 4.0, "Fari: un ramo per lato. Quello sinistro attraversa tutto il vano motore."],
	["Segui clacson e tergi", "circuito", 5.0, "Dal pedale al body computer, poi sul pavimento a sinistra fino ai fanali."],
	["Segui ABS e servosterzo", "circuito", 6.0, "Clacson in basso a sinistra: prende acqua e sale, è tra i primi a guastarsi."],
	["Segui la ventola interna", "circuito", 7.0, "Quattro sensori ruota arrivano al gruppo ABS. Il servosterzo ha una linea sua, protetta da F05."],
	["Segui la presa di diagnosi", "circuito", 8.0, "Ventola dell'abitacolo: il positivo arriva da F08 e T08, la manopola comanda la massa. Se va solo alla 4, è la resistenza O30."],
	["Segui i fendinebbia", "circuito", 9.0, "La presa è sul body computer, sotto la plancia a sinistra. Le centraline parlano con lui sulla rete, e lui parla con lo strumento."],
	["Segui gli alzacristalli", "circuito", 10.0, "Fendinebbia: il pulsante H90 parla col body computer, T14 e F30 mandano la corrente. F15 è il faretto sinistro, F16 il destro, massa C11."],
	["Segui le serrature", "circuito", 11.0, "Alzacristalli: interruttori sulla plancia, relè nel body computer, F47 e F48. I fili entrano nella porta accanto alla cerniera: è lì che si spezzano."],
	["Segui le frecce", "circuito", 12.0, "Chiusura centralizzata: comanda la serratura di chi guida, il body computer aziona tutte e quattro. Un fusibile solo, F38."],
	["Segui il portellone", "circuito", 13.0, "Frecce: tre per lato. Faro e fanale hanno i loro fili; le due laterali, F20 e F21, un ramo a parte che passa la paratia a sinistra."],
	["Segui il tergilunotto", "circuito", 14.0, "Portellone: il fascio sale a sinistra fin sotto il tetto ed entra col soffietto. Motorino N57 e contatto di portellone aperto sono nella serratura, il pulsante I33 sotto il maniglione. Massa C30."],
	["Segui il retronebbia", "circuito", 15.0, "Tergilunotto: N16, fusibile F52, comando dalla leva H5. Stesso soffietto della serratura: se muoiono insieme, il filo rotto è lì."],
	["Segui terzo stop e targa", "circuito", 16.0, "Retronebbia: pulsante sulla mostrina, body computer, poi un filo solo fino al fanale sinistro. A destra c'è la retromarcia."],
	["Segui le luci interne", "circuito", 17.0, "Terzo stop e luci targa: tre lampade da 5 watt in cima al fascio del portellone. Stesso soffietto e stessa massa di tergi e serratura."],
	["Segui la presa accendisigari", "circuito", 18.0, "Luci interne: i contatti sono dentro le quattro serrature. Il filo della plafoniera scende dal tetto lungo il montante sinistro, quello del bagagliaio segue il fascio di dietro."],
	["Segui l'airbag", "circuito", 19.0, "Presa accendisigari P50: T08 e F44 davanti, poi il fascio fino al mobiletto. T08 serve anche la ventola: se muoiono insieme si comincia da lui. Massa C20, ai piedi del passeggero."],
	["Segui la radio", "circuito", 20.0, "Airbag: la centralina M60 sul tunnel, i due airbag, i pretensionatori alla base dei montanti, l'interruttore nel cassetto. Spine gialle: non si toccano e non si misurano MAI. Batteria staccata e 10 minuti, prima di tutto."],
	["Rivedi tutto", "circuito", 0.0, "Radio: il fascio della plancia le porta positivi, massa C20 e gli otto fili degli altoparlanti, che entrano nelle porte dai soffietti. A parte c'è il cavo dell'antenna: tetto, montante destro, radio."],
	["Stacca il negativo", "negativo_staccato", 1.0, "Quadro spento, chiave in tasca, aspetta qualche minuto che le centraline si addormentino. SEMPRE prima il meno: se la chiave da 10 tocca la scocca non succede nulla."],
	["Stacca il positivo", "positivo_staccato", 1.0, "Allarga il morsetto e sfilalo dritto, senza fare leva sul polo. Ora il positivo. Per l'airbag aspetta il tempo scritto sul manuale."],
	["Togli la batteria", "batteria_tolta", 1.0, "Prima la fascia che la ferma: una vite da 13, vista 'Scocca'. Pesa una dozzina di chili e contiene acido: dritta, con guanti e occhiali."],
	["Togli i cavi grossi", "cavi_batteria_tolti", 1.0, "Positivo dal motorino, massa da scocca e cambio, cavo dell'alternatore. Guarda gli occhielli: verdi o neri scaldano e fanno cadere la tensione."],
	["Apri la centralina", "centralina_aperta", 1.0, "Sgancia la molletta e le linguette: coperchio via. Sotto c'è la legenda, tienila davanti."],
	["Estrai fusibili e relè", "fusibili_tolti", 1.0, "Con la pinzetta di plastica, uno alla volta. Fotografa prima. Il colore dice gli ampere: 5 beige, 7,5 marrone, 10 rosso, 15 azzurro, 20 giallo, 30 verde."],
	["Togli le lampade", "lampade_tolte", 1.0, "Spina, cappuccio, molletta: la H4 esce all'indietro. La freccia si gira e si sfila col portalampada. Non toccare il vetro con le dita."],
	["Togli i fanali", "fanali_tolti", 1.0, "Portellone aperto, fissaggi nel vano, poi il fanale esce dritto all'indietro. Le lampade restano nel portalampada: un quarto di giro e vengono via. La massa ossidata si vede lì."],
	["Togli il clacson", "clacson_tolto", 1.0, "Si arriva da sotto, dietro il paraurti. Una vite e la spina. Provalo coi due fili diretti alla batteria: se suona, il guasto è prima."],
	["Togli gli interruttori", "interruttori_tolti", 1.0, "Stop sopra il pedale, freno a mano sotto la leva, retro avvitato nel cambio (cola un po' d'olio: straccio), inerziale. Quasi sempre si provano col tester senza smontarli."],
	["Togli i sensori ABS dietro", "sensori_abs_tolti", 1.0, "Una vite e si sfila. Se è bloccato dalla ruggine: sbloccante e pazienza, tirandolo si spezza. Pulisci il foro prima del nuovo."],
	["Togli la centralina motore", "centralina_motore_tolta", 1.0, "Batteria staccata. Prima toccati un pezzo di metallo dell'auto: la scossa delle dita la rovina. Leva la sicura della spina, poi la spina. Quella nuova va abbinata alla chiave."],
	["Smonta i sensori", "sensori_staccati", 1.0, "Si preme la linguetta e si tira la spina, MAI i fili. Quello di temperatura fa uscire acqua: motore freddo."],
	["Sfila i cablaggi davanti", "cablaggi_davanti_tolti", 1.0, "Quasi mai si fa: un filo rotto si ripara sul posto, con giunto e guaina. Se serve davvero, fotografa ogni fascetta e segna ogni spina col nastro."],
	["Sfila il cablaggio di dietro", "cablaggio_posteriore_tolto", 1.0, "Corre sul pavimento sotto la moquette: vanno tolti sedili, soglie e tappeto, vista 'Interni'. Cerca prima il punto bagnato o schiacciato."],
	["Stendi il cablaggio di dietro", "cablaggio_posteriore_tolto", 0.0, "Stessa strada, nelle sue sedi, mai sopra uno spigolo né sotto le guide dei sedili. Prova le luci PRIMA di rimettere la moquette."],
	["Stendi i cablaggi davanti", "cablaggi_davanti_tolti", 0.0, "Lontano da scarico e cinghia, con tutte le fascette. Le spine scattano: tirale piano per prova."],
	["Rimonta i sensori", "sensori_staccati", 0.0, "Sedi pulite. La vite del sensore di detonazione va stretta alla coppia giusta: cercala sul manuale d'officina."],
	["Rimetti la centralina motore", "centralina_motore_tolta", 0.0, "Spina a fondo e sicura chiusa, a batteria ancora staccata."],
	["Rimetti i sensori ABS", "sensori_abs_tolti", 0.0, "Foro pulito, deve entrare a mano. Mai a martellate. Poi un giro di prova: la spia si spegne dopo pochi metri."],
	["Rimetti gli interruttori", "interruttori_tolti", 0.0, "Quello degli stop si regola: le luci si accendono appena sfiori il pedale. La retro con filetto e sede puliti, poi controlla l'olio del cambio. Inerziale premuto."],
	["Rimetti il clacson", "clacson_tolto", 0.0, "Con la bocca in basso, se no si riempie d'acqua. Spina asciutta con un velo di grasso."],
	["Rimetti i fanali", "fanali_tolti", 0.0, "Prova tutte le luci prima di stringere. Guarnizione in sede: da lì entra acqua nel bagagliaio."],
	["Rimetti le lampade", "lampade_tolte", 0.0, "Le tre alette hanno larghezze diverse: entra in un verso solo. Poi controlla l'altezza dei fari."],
	["Infila fusibili e relè", "fusibili_tolti", 0.0, "Stessi ampere di prima, mai di più. Devono entrare duri: se ballano, la sede è allargata e scalda."],
	["Chiudi la centralina", "centralina_aperta", 0.0, "Guarnizione pulita e linguette tutte agganciate: l'acqua qui dentro è la causa dei guasti che vanno e vengono."],
	["Rimetti i cavi grossi", "cavi_batteria_tolti", 0.0, "Occhielli e scocca a metallo vivo, dadi stretti. Il cappuccio di gomma sul motorino va al suo posto: lì passa corrente senza fusibile."],
	["Rimetti la batteria", "batteria_tolta", 0.0, "Vaschetta asciutta, staffa stretta: una batteria che balla si rompe dentro."],
	["Attacca il positivo", "positivo_staccato", 0.0, "Poli e morsetti a metallo vivo. PRIMA il positivo."],
	["Attacca il negativo", "negativo_staccato", 0.0, "Per ultimo il meno: può fare una piccola scintilla, è normale. Un velo di vaselina sui morsetti già stretti."],
	["Controlla tutto", "circuito", 0.0, "Orologio e radio da rimettere, poi avvia: spia della batteria spenta e circa 14 volt ai poli. Per i circuiti apri la vista 'Schema'."],
]
const SGUARDI := {
	"circuito 1": [Vector3(-0.28, -0.45, -0.18), 1.7, Vector2(2.6, 0.55)],
	"circuito 2": [Vector3(-0.33, -0.5, 0.0), 1.75, Vector2(0.55, 0.75)],
	"circuito 3": [Vector3(-0.35, -0.68, -0.3), 2.6, Vector2(2.5, 0.45)],
	"circuito 5": [Vector3(-0.4, -0.75, 0.0), 2.4, Vector2(2.2, 0.5)],
	"circuito 7": [Vector3(-0.5, -0.65, 0.3), 1.6, Vector2(-0.7, 0.35)],
	"circuito 8": [Vector3(-0.42, -1.1, 0.3), 1.5, Vector2(-0.6, 0.35)],
	"circuito 9": [Vector3(-0.35, -0.6, -0.2), 2.4, Vector2(2.4, 0.4)],
	"circuito 10": [Vector3(-0.45, -0.68, 0.7), 2.9, Vector2(-0.6, 0.45)],
	"circuito 11": [Vector3(-0.4, -0.68, 1.1), 3.6, Vector2(-0.6, 0.5)],
	"circuito 12": [Vector3(-0.5, -0.68, 1.0), 4.4, Vector2(2.3, 0.45)],
	"circuito 13": [Vector3(-0.85, -0.8, 2.3), 2.4, Vector2(-0.7, 0.3)],
	"circuito 14": [Vector3(-0.85, -0.8, 2.3), 2.4, Vector2(-0.7, 0.3)],
	"circuito 15": [Vector3(-0.5, -0.68, 1.4), 4.2, Vector2(-0.6, 0.45)],
	"circuito 16": [Vector3(-0.95, -0.7, 2.6), 2.2, Vector2(-0.7, 0.25)],
	"circuito 17": [Vector3(-0.6, -0.75, 1.3), 3.9, Vector2(-0.6, 0.35)],
	"circuito 18": [Vector3(-0.35, -0.75, 0.45), 2.0, Vector2(-0.6, 0.5)],
	"circuito 20": [Vector3(-0.6, -0.68, 1.0), 3.6, Vector2(-0.6, 0.45)],
	"circuito 19": [Vector3(-0.42, -0.68, 0.75), 2.7, Vector2(-0.6, 0.5)],
	"negativo_staccato": [Vector3(-0.44, -0.89, -0.12), 0.75, Vector2(2.55, 0.6)],
	"positivo_staccato": [Vector3(-0.44, -0.89, -0.12), 0.75, Vector2(2.55, 0.6)],
	"batteria_tolta": [Vector3(-0.48, -0.89, -0.1), 1.2, Vector2(2.55, 0.45)],
	"centralina_aperta": [Vector3(-0.44, -0.855, -0.257), 0.5, Vector2(2.3, 0.95)],
	"fusibili_tolti": [Vector3(-0.44, -0.855, -0.257), 0.5, Vector2(2.3, 0.95)],
	"lampade_tolte": [Vector3(-0.42, -0.2, -0.5), 1.1, Vector2(0.9, 0.5)],
	"cavi_batteria_tolti": [Vector3(-0.35, -0.85, -0.12), 1.1, Vector2(2.55, 0.5)],
	"clacson_tolto": [Vector3(-0.23, -1.13, -0.51), 0.8, Vector2(1.5, 0.1)],
	"centralina_motore_tolta": [Vector3(-0.42, -0.45, 0.24), 0.9, Vector2(2.3, 0.4)],
	"interruttori_tolti": [Vector3(-0.3, -0.8, 0.5), 2.0, Vector2(-0.6, 0.45)],
	"fanali_tolti": [Vector3(-0.75, -0.68, 2.75), 2.3, Vector2(-1.2, 0.25)],
	"sensori_abs_tolti": [Vector3(-0.06, -0.3, 2.25), 1.3, Vector2(-0.4, 0.3)],
	"cablaggi_davanti_tolti": [Vector3(-0.4, -0.68, -0.1), 2.3, Vector2(2.4, 0.55)],
	"cablaggio_posteriore_tolto": [Vector3(-0.3, -0.8, 1.5), 3.4, Vector2(-0.6, 0.5)],
	"sensori_staccati": [Vector3(-0.38, -0.56, -0.05), 1.0, Vector2(0.35, 0.7)],
}

var centro := Vector3(-0.35, -0.68, 1.05)
var voci: Array[Dictionary] = []
var sfondo: Node3D
var _tavole: Array = Circuito.dati().tavole
var _cavi := {}
var _acceso := StandardMaterial3D.new()
var _alone := StandardMaterial3D.new()
var _stato_passi := {}
var _poli := {}
var _tinte := {}
var _pieghe := {}      ## nodo -> {maglia originale, polo}

## 0 = nessuno, poi le tavole dello schema nell'ordine.
var circuito := 0.0:
	set(v):
		circuito = v
		_evidenzia(roundi(v))


func _set(nome: StringName, v: Variant) -> bool:
	if not MOSSE.has(String(nome)):
		return false
	_stato_passi[String(nome)] = float(v)
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	return _stato_passi.get(String(nome), 0.0) if MOSSE.has(String(nome)) else null


func monta(usato: bool) -> void:
	_acceso.albedo_color = Color(1.5, 0.62, 0.05)  # luce sommata al cavo vero
	_acceso.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_acceso.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_alone.albedo_color = Color(1.0, 0.55, 0.05, 0.45)
	_alone.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_alone.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	LibreriaMateriali.strato(_acceso)
	LibreriaMateriali.strato(_alone)
	_monta_sfondo()
	var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/elettrico.json"))
	_cavi = JSON.parse_string(FileAccess.get_file_as_string("res://dati/percorsi_elettrici.json")).cablaggi
	for k in dati.poli:
		_poli[k] = Vector3(dati.poli[k][0], dati.poli[k][1], dati.poli[k][2])
	for s in dati.sedi:
		_voce(s, Vector3.ZERO, _stato(s.id, usato and (not s.id in ["fusibile", "maxifusibile", "rele"] or s.nome in USATI)))
	var motore := Punti.punto("motore")
	for s in JSON.parse_string(FileAccess.get_file_as_string("res://dati/motore.json")).sedi:
		if s.id in DEL_MOTORE:
			_voce(s, motore, _stato(s.id, usato))
	for file in DI_ALTRI:
		for s in JSON.parse_string(FileAccess.get_file_as_string("res://dati/%s.json" % file)).sedi:
			if s.id in DI_ALTRI[file]:
				_voce(s, Vector3.ZERO, _stato(s.id, usato))
	for id in DELL_AUTO:
		_voce({"nome": id, "id": id, "p": [0.0, 0.0, 0.0]}, Vector3.ZERO, _stato(id, usato))
	_posa()


func _voce(s: Dictionary, origine: Vector3, stato: String) -> void:
	var dove := Transform3D(Basis(), Vector3(s.p[0], s.p[1], s.p[2]) + origine)
	if s.has("base"):
		dove.basis = Basis(Vector3(s.base[0][0], s.base[0][1], s.base[0][2]), Vector3(s.base[1][0], s.base[1][1], s.base[1][2]), Vector3(s.base[2][0], s.base[2][1], s.base[2][2]))
	if s.get("specchio", false):
		dove = Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * Punti.numero("mezzeria"), 0)) * dove
	var parti := Parte.separa(Parte.carica(s.id).modello(stato))
	for m in parti:
		var nome := "%s %s" % [s.nome, m]
		_metti(nome, parti[m], dove)
		var colore: Material = null
		if TINTA_CAVI.has(s.id) and String(m).begins_with("tratto"):
			colore = _tinta_cavo(s.id)
			parti[m].material_overlay = colore
		var mosse := []
		for passo in MOSSE:
			for x in MOSSE[passo]:
				if nome.begins_with(x[0]):
					mosse.append([passo] + x)
		if s.id in ["cavo_positivo", "cavo_massa"]:
			_pieghe[parti[m]] = {"maglia": LibreriaMateriali.a_riposo(parti[m].mesh), "polo": "+" if s.id == "cavo_positivo" else "-"}
		voci.append({"nome": nome, "gruppo": s.nome, "id": s.id, "materiale": m, "nodo": parti[m], "sede": dove, "mosse": mosse, "colore": colore, "ampere": s.get("ampere", 0.0) if m == "corpo" else 0.0})


## I fasci veri sono tutti neri: il colore che dice quale cablaggio e' si somma al nastro.
func _tinta_cavo(id: String) -> Material:
	if not _tinte.has(id):
		var m := StandardMaterial3D.new()
		var c: Color = TINTA_CAVI[id]
		m.albedo_color = Color(pow(c.r, 1.9), pow(c.g, 1.9), pow(c.b, 1.9))  # piu' pieno: sommato al nastro sbiadisce
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.metallic_specular = 0.0
		m.roughness = 1.0
		_tinte[id] = LibreriaMateriali.strato(m)
	return _tinte[id]


## Dopo LibreriaMateriali.vesti: ogni fusibile prende il colore dei suoi ampere.
func rivestito() -> void:
	for v in voci:
		if v.ampere:
			var m: ShaderMaterial = v.nodo.get_surface_override_material(0).duplicate()
			m.set_shader_parameter("tinta", COLORI_FUSIBILI[float(v.ampere)])
			v.nodo.set_surface_override_material(0, m)


func _monta_sfondo() -> void:
	sfondo = Node3D.new()
	sfondo.name = "Sfondo"
	add_child(sfondo)
	var vetro := ShaderMaterial.new()
	vetro.shader = load("res://materiali/shader/velo.gdshader")
	vetro.set_shader_parameter("fondo", 0.04)
	vetro.set_shader_parameter("lucido", 0.0)
	var motore := Punti.punto("motore")
	var dietro := Punti.punto("posteriore")
	var posti := []
	for id in SFONDO_MOTORE:
		posti.append([id, Transform3D(Basis(), motore)])
	for id in SFONDO_AUTO:
		posti.append([id, Transform3D()])
	var specchia := Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * Punti.numero("mezzeria"), 0))
	for t in [Transform3D(Basis(), Vector3(0, 40, 0)), Transform3D(Basis(), dietro + Vector3(0, Parte.carica("tamburo_post").quota("spessore_flangia"), 0))]:
		for id in ["cerchio_ant", "pneumatico_ant"]:
			posti.append([id, t])
			posti.append([id, specchia * t])
	for p in posti:
		var n: Node3D = Parte.carica(p[0]).modello(_stato(p[0], false))
		n.transform = Transform3D(p[1].basis, p[1].origin / 1000.0) * n.transform
		sfondo.add_child(n)
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else []):
			m.material_override = vetro
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


# --- Circuiti ---------------------------------------------------------------------------------------------------------
## Tratti di un cablaggio percorsi da una tavola dello schema.
func tratti_di(tavola: int, cavo: String) -> Array:
	var rami: Variant = _tavole[tavola].cablaggi.get(cavo, [])
	var strade: Dictionary = _cavi[cavo].strade
	var out := {}
	for capo in (strade.keys() if rami is String else rami):
		if strade.has(capo):
			for t in strade[capo]:
				out[int(t)] = true
	return out.keys()


## Pezzi nominati in una tavola dello schema.
func pezzi_di(tavola: int) -> Dictionary:
	var out := {}
	for r: String in _tavole[tavola].rami:
		for x in r.split(" "):
			var p: String = Circuito.dati().elementi.get(x, {}).get("pezzo", "")
			if p != "":
				out[p] = true
	return out


func _evidenzia(k: int) -> void:
	var pezzi_accesi := pezzi_di(k - 1) if k > 0 else {}
	for v in voci:
		var n: MeshInstance3D = v.nodo
		if _cavi.has(v.id):
			var m := String(v.materiale)
			if k == 0:
				n.material_overlay = v.colore
			else:  # gli altri fasci tornano neri
				n.material_overlay = _acceso if m.begins_with("tratto") and int(m.trim_prefix("tratto_")) in tratti_di(k - 1, v.id) else null
		else:
			n.material_overlay = _alone if pezzi_accesi.has(v.gruppo) else null


# --- Smontaggio -------------------------------------------------------------------------------------------------------
func _posa() -> void:
	for v in voci:
		var t: Transform3D = v.sede
		var visibile := true
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			t.origin += (v.sede.basis.y * 32.0 if m[2] is String else m[2]) * k
			visibile = visibile and (k < 1.0 or m.size() > 5)
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile
	for n in _pieghe:
		_piega(n, _pieghe[n], _stato_passi.get("positivo_staccato" if _pieghe[n].polo == "+" else "negativo_staccato", 0.0))


## Il cavo segue il suo morsetto: si alza tutto vicino al polo e sempre meno allontanandosi.
func _piega(n: MeshInstance3D, d: Dictionary, k: float) -> void:
	if k == 0.0:
		n.mesh = d.maglia
		return
	var via := SU * 0.06 * k
	var polo: Vector3 = _poli[d.polo] / 1000.0
	var a: Array = d.maglia.surface_get_arrays(0)  # CUSTOM0 e CUSTOM1 restano quelli di partenza
	var punti: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	for i in punti.size():
		var s := 1.0 - smoothstep(0.03, PIEGA / 1000.0, punti[i].distance_to(polo))
		punti[i] += via * s
	a[Mesh.ARRAY_VERTEX] = punti
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, LibreriaMateriali.FORMATO_RIPOSO)
	m.set_meta("riposo", true)
	m.surface_set_material(0, d.maglia.surface_get_material(0))
	n.mesh = m
