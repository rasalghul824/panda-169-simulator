class_name Interni
extends GruppoAuto
## Sedili, cinture, mobiletto, cielo e mensola. Tetto e fiancata destra non ci sono: si guarda dentro. Posizioni e moti da res://dati/interni.json (blender/interni.py).

const ATTORNO := {
	"cellula": ["tunnel_pianale", "sottoporta", "fiancata", "passaruota_post", "pannello_coda"],
	"scocca": ["pianale"],
	"plancia": ["rivestimento_plancia", "cornice_quadro", "cassetto_plancia", "vano_plancia", "bocchetta_plancia"],
	"comandi": ["leva_cambio", "pedale_frizione"],
	"elettrico": ["cablaggio_posteriore", "cablaggio_porte", "antenna", "dado_antenna", "cavo_antenna", "autoradio"],
	"alimentazione": ["ghiera_pompa", "pompa_benzina", "interruttore_inerziale"],
}
const SFILA := Vector3(-0.59, 0, 0.807) * 34  ## Lo specchietto sale lungo il vetro.
const MOSSE := {
	"viti_davanti_tolte": [["vite_sedile davanti", "vite", 0.0, 1.0]],
	"viti_dietro_tolte": [["vite_sedile dietro", "vite", 0.0, 1.0]],
	"sedili_tolti": [["sedile_ant destro", SU * 620 - DX * 62, 0.0, 1.0], ["poggiatesta davanti destro", SU * 620 - DX * 62, 0.0, 1.0], ["guida_sedile destro", SU * 620 - DX * 62, 0.0, 1.0],
		["sedile_ant sinistro", SU * 620 + DX * 62, 0.0, 1.0], ["poggiatesta davanti sinistro", SU * 620 + DX * 62, 0.0, 1.0], ["guida_sedile sinistro", SU * 620 + DX * 62, 0.0, 1.0]],
	"poggiatesta_tolti": [["poggiatesta dietro", SU * 320, 0.0, 1.0]],
	"seduta_tolta": [["sedile_post", SU * 420, 0.0, 1.0]],
	"cinture_tolte": [["vite_cintura destro", "vite", 0.0, 0.4], ["vite_cintura sinistro", "vite", 0.0, 0.4], ["vite_sedile cintura destro", "vite", 0.0, 0.4], ["vite_sedile cintura sinistro", "vite", 0.0, 0.4], ["cintura_ant destro", SU * 40 - DX * 320, 0.4, 1.0], ["cintura_ant sinistro", SU * 40 + DX * 320, 0.4, 1.0]],
	"presa_tolta": [["accendisigari", SU * 560, 0.0, 1.0], ["presa_accendisigari", SU * 480, 0.0, 1.0], ["mostrina_tunnel", SU * 480, 0.0, 1.0]],
	"mobiletto_tolto": [["mobiletto", SU * 320, 0.0, 1.0]],
	"plafoniera_tolta": [["plafoniera_ant", -SU * 190, 0.0, 1.0], ["lampada_c5w plafoniera", -SU * 260, 0.0, 1.0]],
	"luce_bagagliaio_tolta": [["plafoniera_bagagliaio", DX * 190, 0.0, 1.0], ["lampada_w5w bagagliaio", DX * 260, 0.0, 1.0]],
	"tappeto_tolto": [["tappeto_pavimento", SU * 460, 0.0, 1.0]],
	"cielo_tolto": [["cielo_tetto", -SU * 90, 0.0, 0.4], ["cielo_tetto", DIETRO * 700, 0.2, 1.0]],
	"antenna_tolta": [["antenna stelo", SU * 420, 0.0, 0.4], ["dado_antenna", "dado", 0.4, 0.6], ["antenna base", SU * 160, 0.6, 1.0], ["antenna codolo", SU * 160, 0.6, 1.0], ["antenna amplificatore", SU * 160, 0.6, 1.0]],
	"mensola_tolta": [["mensola_bagagli", DIETRO * 420, 0.0, 1.0]],
	"tappeto_bagagliaio_tolto": [["tappeto_bagagliaio", SU * 60, 0.0, 0.3], ["tappeto_bagagliaio", SU * 460 + DIETRO * 500, 0.3, 1.0]],
	"attrezzi_tolti": [["fermo_ruota_scorta", SU * 190, 0.0, 0.35], ["cric", SU * 420 + DX * 120, 0.35, 1.0], ["contenitore_attrezzi", SU * 420, 0.35, 1.0]],
	"scorta_tolta": [["ruota_scorta", SU * 260, 0.0, 0.5], ["ruota_scorta", DIETRO * 620, 0.5, 1.0]],
	"specchietto_tolto": [["specchietto_int attacco", SFILA, 0.0, 0.4], ["specchietto_int corpo", SFILA, 0.0, 0.4], ["specchietto_int specchio", SFILA, 0.0, 0.4],
		["specchietto_int attacco", DIETRO * 260, 0.4, 1.0], ["specchietto_int corpo", DIETRO * 260, 0.4, 1.0], ["specchietto_int specchio", DIETRO * 260, 0.4, 1.0]],
	"alette_tolte": [["vite_rivestimento aletta", "vite", 0.0, 0.5], ["aletta_parasole", -SU * 220, 0.5, 1.0]],
	"maniglie_tolte": [["maniglia_tetto ant destra tappo", -DX * 60, 0.0, 0.3], ["maniglia_tetto post destra tappo", -DX * 60, 0.0, 0.3], ["maniglia_tetto post sinistra tappo", DX * 60, 0.0, 0.3], ["vite_rivestimento maniglia", "vite", 0.2, 0.7],
		["maniglia_tetto ant destra", -DX * 220, 0.7, 1.0], ["maniglia_tetto post destra", -DX * 220, 0.7, 1.0], ["maniglia_tetto post sinistra", DX * 220, 0.7, 1.0]],
	"montanti_ant_tolti": [["rivestimento_montante_ant destro", DIETRO * 90 - DX * 240, 0.0, 1.0], ["rivestimento_montante_ant sinistro", DIETRO * 90 + DX * 240, 0.0, 1.0]],
	"fibbie_tolte": [["vite_cintura_post fibbia", "vite", 0.0, 0.4], ["fibbia_post", SU * 360, 0.4, 1.0]],
	"soglie_tolte": [["vite_rivestimento raccordo", "vite", 0.0, 0.25], ["raccordo_soglia", SU * 18, 0.25, 0.32], ["raccordo_soglia destro", -DX * 260, 0.32, 0.5], ["raccordo_soglia sinistro", DX * 260, 0.32, 0.5], ["vite_rivestimento soglia", "vite", 0.4, 0.65], ["soglia", SU * 300, 0.65, 1.0]],
	"montanti_bassi_tolti": [["vite_rivestimento montante", "vite", 0.0, 0.5], ["rivestimento_montante_inf destro", -DX * 280, 0.5, 1.0], ["rivestimento_montante_inf sinistro", DX * 280, 0.5, 1.0]],
	"pannelli_post_tolti": [["vite_sedile cintura_post", "vite", 0.0, 0.3], ["vite_rivestimento pannello", "vite", 0.2, 0.6], ["pannello_laterale_post destro", -DX * 320, 0.6, 1.0], ["pannello_laterale_post sinistro", DX * 320, 0.6, 1.0]],
	"quarti_tolti": [["rivestimento_quarto destro", -DX * 320, 0.0, 1.0], ["rivestimento_quarto sinistro", DX * 320, 0.0, 1.0]],
	"fianchi_bagagliaio_tolti": [["rivestimento_bagagliaio destro", -DX * 320, 0.0, 1.0], ["rivestimento_bagagliaio sinistro", DX * 320, 0.0, 1.0]],
	"cinture_post_tolte": [["vite_cintura_post arrotolatore", "vite", 0.0, 0.4], ["cintura_post destro", -DX * 320, 0.4, 1.0], ["cintura_post sinistro", DX * 320, 0.4, 1.0]],
	"montanti_alti_tolti": [["rivestimento_montante_sup destro", -DX * 280, 0.0, 1.0], ["rivestimento_montante_sup sinistro", DX * 280, 0.0, 1.0]],
}
const PASSI := [
	["Sfila la mensola", "mensola_tolta", 1.0, "Stacca i due cordini e tira indietro. È la via per far uscire i pezzi lunghi."],
	["Togli il coperchio del bagagliaio", "tappeto_bagagliaio_tolto", 1.0, "È rigido e solo appoggiato. Se è bagnato, segnati dove: l'acqua entra lì sopra."],
	["Togli il fermo e gli attrezzi", "attrezzi_tolti", 1.0, "Svita il pomello, poi viene su il contenitore: cric, chiave dei bulloni, cacciavite, gancio di traino. Controlla ADESSO che ci sia tutto."],
	["Togli la ruota di scorta", "scorta_tolta", 1.0, "Non tutte le Panda ce l'hanno: molte hanno il kit di gonfiaggio. Con lei in mano, misura la pressione: 2,8 bar, dal libretto."],
	["Togli la luce del bagagliaio", "luce_bagagliaio_tolta", 1.0, "Cacciavite piatto di lato e viene via. Lampada W5W: si sfila tirando. Non tutti gli allestimenti ce l'hanno; il posto è da confermare."],
	["Togli la plafoniera", "plafoniera_tolta", 1.0, "Si fa leva nel punto segnato sulla lente. Lampada C5W a siluro, poi la spina. Attento: i fili sono corti e tornano dentro il cielo, fermali col nastro."],
	["Sfila lo specchietto", "specchietto_tolto", 1.0, "Tiralo in SU: scorre sulla piastrina. La piastrina è incollata e resta lì: a staccarla si rompe il parabrezza."],
	["Togli le alette parasole", "alette_tolte", 1.0, "Una vite nel perno, una nel gancio, per lato. Tieni su l'aletta con l'altra mano."],
	["Togli le maniglie", "maniglie_tolte", 1.0, "Apri i tappi con un cacciavite piccolo: sotto ci sono due viti per maniglia. Chi guida non ce l'ha: controlla sulla tua."],
	["Togli i montanti davanti", "montanti_ant_tolti", 1.0, "Solo clip, ma BATTERIA STACCATA e attesa: il manuale Fiat qui vuole le precauzioni dell'airbag. A sinistra scende il filo della plafoniera."],
	["Togli il cielo", "cielo_tolto", 1.0, "Plafoniera, alette, maniglie e montanti già via. Restano le guarnizioni delle porte. Esce dal portellone, in due, senza piegarlo."],
	["Togli l'antenna", "antenna_tolta", 1.0, "Lo stelo si svita da fuori, a mano. La base ha un dado da sotto il tetto: ora ci si arriva. Accanto c'è l'amplificatore, col cavo che scende nel montante destro."],
	["Sedili tutti indietro", "sedili", 1.0, "Così il manuale Fiat fa arrivare alle viti davanti. BATTERIA STACCATA da dieci minuti: sotto e nelle cinture ci sono cariche esplosive."],
	["Togli le viti davanti", "viti_davanti_tolte", 1.0, "Due M8 per sedile, chiave 13. Il pianale ha il dado saldato: se gira a vuoto, fermati."],
	["Sedili tutti avanti", "sedili", -1.0, "Ora si vedono le viti dietro."],
	["Togli le viti dietro", "viti_dietro_tolte", 1.0, "Altre due per sedile. Prima di alzare guarda sotto: spine da staccare."],
	["Togli i sedili", "sedili_tolti", 1.0, "Pesano e hanno spigoli: coperta sul sottoporta e passa dalla porta, schienale abbassato."],
	["Sfila i poggiatesta dietro", "poggiatesta_tolti", 1.0, "Premi il fermo alla base. Senza toglierli lo schienale non si ribalta fino in fondo."],
	["Togli la seduta dietro", "seduta_tolta", 1.0, "Sotto, a destra, la ghiera della pompa della benzina: è da qui che ci si arriva. Niente scintille."],
	["Togli le fibbie dietro", "fibbie_tolte", 1.0, "Una M10 per fibbia, chiave 15. Sono qui, tra seduta e schienale: per questo la seduta va tolta prima."],
	["Ribalta lo schienale", "schienale_giu", 1.0, "In avanti, sul pianale. Bagagliaio da 206 a 775 litri."],
	["Togli la presa accendisigari", "presa_tolta", 1.0, "Batteria staccata. Leva di plastica sotto la mostrina davanti al freno a mano: viene su con la presa P50. Sotto c'è la spina a tre vie: linguetta, poi tira la spina, non i fili."],
	["Togli il mobiletto", "mobiletto_tolto", 1.0, "Prima la cuffia della leva. Sotto: leva, cavi e mollette del cambio, vista 'Comandi'."],
	["Togli le soglie", "soglie_tolte", 1.0, "Prima il raccordo ai piedi, poi la soglia: una vite ciascuno, il resto sono agganci. Tira in su, non di lato."],
	["Togli i montanti bassi", "montanti_bassi_tolti", 1.0, "Scosta le guarnizioni delle due porte. Una vite in basso, poi i bottoni in alto con la leva di plastica. Dietro c'è l'arrotolatore: NON è un appiglio."],
	["Togli i pannelli di fianco", "pannelli_post_tolti", 1.0, "Prima l'attacco basso della cintura, una M8 sotto il tappo. Poi due viti e gli agganci. A destra guarda il bocchettone della benzina."],
	["Togli i rivestimenti dei finestrini", "quarti_tolti", 1.0, "Agganci e basta. Il nastro va sfilato dalla fessura: fai scorrere la cintura, non forzare la plastica."],
	["Togli i fianchi del bagagliaio", "fianchi_bagagliaio_tolti", 1.0, "Un bottone a pressione per lato. Dietro, i fili del fanale: è la strada per cambiare la spina."],
	["Togli le cinture dietro", "cinture_post_tolte", 1.0, "Una M10 per arrotolatore. Tienilo dritto: se lo inclini si blocca e il nastro non esce più."],
	["Togli le cinture", "cinture_tolte", 1.0, "PERICOLO: il pretensionatore è una carica. Mai colpirlo, mai il tester sulle sue spine. Due viti 7/16 e una M8 per lato."],
	["Togli i montanti alti", "montanti_alti_tolti", 1.0, "Per ultimi: li ferma la parte bassa, e la cintura ci passa dentro."],
	["Togli il tappeto", "tappeto_tolto", 1.0, "Soglie già via, e la leva del freno a mano tirata su. È un pezzo solo: si piega a metà e si passa dalla porta. Sotto ci sono i fili che vanno dietro: non tirare."],
	["Rimetti il tappeto", "tappeto_tolto", 0.0, "Guarda la lamiera prima di coprirla: ruggine lungo il sottoporta, acqua contro la paratia. Se il feltro è bagnato va asciugato FUORI dall'auto, non sotto. Fili nelle loro pieghe."],
	["Rimetti i montanti alti", "montanti_alti_tolti", 0.0, "Il nastro che sale resta DIETRO, quello che scende davanti."],
	["Rimetti le cinture", "cinture_tolte", 0.0, "7/16 a 40 Nm, M8 in basso a 20 Nm, dal manuale Fiat. Nastro senza torsioni: tiralo tutto e dai uno strappo, deve bloccarsi."],
	["Rimetti le cinture dietro", "cinture_post_tolte", 0.0, "M10 a 40 Nm, dal manuale Fiat. Non sono le viti di quelle davanti: quelle sono in pollici."],
	["Rimetti i fianchi del bagagliaio", "fianchi_bagagliaio_tolti", 0.0, "Fili del fanale liberi. A sinistra la luce entra nella sua apertura."],
	["Rimetti i rivestimenti dei finestrini", "quarti_tolti", 0.0, "PRIMA infila il nastro nella fessura, dritto. Poi prova: deve scorrere e riavvolgersi da solo."],
	["Rimetti i pannelli di fianco", "pannelli_post_tolti", 0.0, "Agganci, due viti, poi l'attacco basso della cintura: M8 a 20 Nm. Rimetti il tappo."],
	["Rimetti i montanti bassi", "montanti_bassi_tolti", 0.0, "Il nastro deve uscire libero. Bordo delle guarnizioni sopra la plastica, tutto intorno."],
	["Rimetti le soglie", "soglie_tolte", 0.0, "Fili sotto, non schiacciati. Prima la soglia, poi il raccordo."],
	["Rimetti il mobiletto", "mobiletto_tolto", 0.0, "Prova tutte le marce prima di chiudere."],
	["Rimetti la presa accendisigari", "presa_tolta", 0.0, "Pesca la spina PRIMA di posare la mostrina, poi premi i quattro angoli. In MAR: 12 volt tra fondo e bordo. A chiave tolta: zero."],
	["Rialza lo schienale", "schienale_giu", 0.0, "Tira forte: deve essere agganciato ai due lati."],
	["Rimetti le fibbie", "fibbie_tolte", 0.0, "M10 a 40 Nm. Tira forte ogni fibbia prima di coprirla."],
	["Rimetti la seduta", "seduta_tolta", 0.0, "Fibbie delle cinture fuori, non sotto."],
	["Rimetti i poggiatesta", "poggiatesta_tolti", 0.0, "Fino allo scatto."],
	["Appoggia i sedili", "sedili_tolti", 0.0, "Guide pulite e spine attaccate PRIMA di avvitare. Controlla che nessun filo resti sotto."],
	["Avvita dietro", "viti_dietro_tolte", 0.0, "Il manuale comincia da queste: M8 a 24 Nm."],
	["Sedili tutti indietro", "sedili", 1.0, "Per arrivare alle viti davanti."],
	["Avvita davanti", "viti_davanti_tolte", 0.0, "24 Nm. Poi lascia la leva e spingi avanti e indietro: bloccato."],
	["Sedili al centro", "sedili", 0.0, "Il sedile si regola solo da fermi."],
	["Rimetti l'antenna", "antenna_tolta", 0.0, "Guarnizione nuova e dado stretto: da qui può entrare acqua. Bagna il tetto e guarda sotto PRIMA di rimettere il cielo."],
	["Rimetti il cielo", "cielo_tolto", 0.0, "Mani pulite: le ditate non vengono più via."],
	["Rimetti i montanti davanti", "montanti_ant_tolti", 0.0, "Conta le clip prima di premere: quelle rimaste nella lamiera vanno spostate sulla plastica."],
	["Rimetti le maniglie", "maniglie_tolte", 0.0, "Due viti ciascuna, poi appenditi: ci si aggrappa davvero."],
	["Rimetti le alette", "alette_tolte", 0.0, "Provale: a metà corsa devono restare ferme."],
	["Rimetti lo specchietto", "specchietto_tolto", 0.0, "Dall'alto in basso sulla piastrina, fino in fondo. Poi regolalo seduto al volante."],
	["Rimetti la plafoniera", "plafoniera_tolta", 0.0, "Pesca i fili, spina, prova una porta alla volta, poi premi fino allo scatto. Lascia la lente AL CENTRO, o domattina la batteria è scarica."],
	["Rimetti la luce del bagagliaio", "luce_bagagliaio_tolta", 0.0, "Provala chiudendo la forchetta della serratura con un cacciavite: deve spegnersi. A portellone chiuso non lo vedresti."],
	["Rimetti la ruota di scorta", "scorta_tolta", 0.0, "Faccia esterna in giù, foro del cerchio sopra il dado del pianale. Prima guarda la lamiera: è il punto più basso, lì resta l'acqua."],
	["Rimetti attrezzi e fermo", "attrezzi_tolti", 0.0, "Cric un po' aperto, così non vibra. Stringi il pomello a mano e scuoti la ruota: non deve muoversi."],
	["Rimetti il coperchio del bagagliaio", "tappeto_bagagliaio_tolto", 0.0, "Solo se è asciutto."],
	["Rimetti la mensola", "mensola_tolta", 0.0, "Ricollega la batteria e guarda la spia dell'airbag: deve spegnersi dopo qualche secondo. Se resta accesa serve la diagnosi."],
]
const DAVANTI := [Vector3(-0.4, -0.68, 1.15), 3.2, Vector2(0.4, 0.3)]
const SOTTO := [Vector3(-0.2, -0.4, 1.1), 2.2, Vector2(0.3, 0.18)]
const PANCA := [Vector3(-0.5, -0.68, 1.85), 2.9, Vector2(0.55, 0.4)]
const LATO := [Vector3(-0.68, -1.2, 2.5), 1.75, Vector2(-0.3, 0.35)]
const SGUARDI := {
	"attrezzi_tolti": [Vector3(-0.3, -0.68, 2.4), 2.0, Vector2(-0.7, 0.6)], "scorta_tolta": [Vector3(-0.3, -0.68, 2.45), 2.6, Vector2(-0.7, 0.5)],
	"tappeto_bagagliaio_tolto": [Vector3(-0.35, -0.68, 2.4), 2.4, Vector2(-0.7, 0.45)], "specchietto_tolto": [Vector3(-1.1, -0.68, 0.8), 1.0, Vector2(-0.4, 0.1)], "alette_tolte": [Vector3(-1.2, -0.68, 1.0), 1.7, Vector2(-0.45, -0.15)],
	"maniglie_tolte": [Vector3(-1.15, -0.68, 1.4), 2.6, Vector2(0.2, 0.1)], "montanti_ant_tolti": [Vector3(-1.0, -0.68, 0.75), 2.3, Vector2(-0.35, 0.15)], "fibbie_tolte": [Vector3(-0.35, -0.68, 1.95), 1.2, Vector2(0.45, 0.6)],
	"soglie_tolte": [Vector3(-0.1, -1.2, 1.1), 1.7, Vector2(0.1, 0.7)], "montanti_bassi_tolti": [Vector3(-0.25, -1.3, 1.35), 1.5, Vector2(0.1, 0.25)], "montanti_alti_tolti": [Vector3(-0.6, -1.3, 1.35), 1.8, Vector2(0.1, 0.2)],
	"pannelli_post_tolti": LATO, "quarti_tolti": LATO, "fianchi_bagagliaio_tolti": LATO, "cinture_post_tolte": LATO,
	"mensola_tolta": [Vector3(-0.7, -0.68, 2.4), 3.4, Vector2(-0.7, 0.3)], "antenna_tolta": [Vector3(-1.3, -0.68, 1.0), 1.6, Vector2(-0.5, 0.2)], "cielo_tolto": [Vector3(-0.8, -0.68, 1.9), 4.4, Vector2(0.2, 0.3)],
	"luce_bagagliaio_tolta": [Vector3(-0.65, -1.2, 2.4), 1.5, Vector2(-0.35, 0.25)], "plafoniera_tolta": [Vector3(-1.2, -0.68, 1.05), 1.1, Vector2(-0.5, -0.45)], "tappeto_tolto": [Vector3(-0.1, -0.68, 0.95), 2.9, Vector2(0.4, 0.6)],
	"sedili": SOTTO, "viti_davanti_tolte": SOTTO, "viti_dietro_tolte": SOTTO, "sedili_tolti": DAVANTI,
	"poggiatesta_tolti": PANCA, "seduta_tolta": PANCA, "schienale_giu": PANCA,
	"presa_tolta": [Vector3(-0.38, -0.68, 0.78), 1.25, Vector2(-0.6, 0.55)],
	"mobiletto_tolto": [Vector3(-0.25, -0.69, 0.75), 1.7, Vector2(-0.6, 0.45)], "cinture_tolte": [Vector3(-0.5, -1.2, 1.35), 2.4, Vector2(0.15, 0.2)],
}

var centro := Vector3(-0.5, -0.68, 1.45)
## -1 tutti avanti, 0 dove si guida, 1 tutti indietro.
var sedili := 0.0:
	set(v):
		sedili = v
		_posa()
var schienale_giu := 0.0:
	set(v):
		schienale_giu = v
		_posa()


func file() -> String:
	return "interni"


func mosse() -> Dictionary:
	return MOSSE


func attorno() -> Dictionary:
	return ATTORNO


func esclusi() -> Array:
	return ["fiancata destro", "pannello_porta"]


func moto(nome: String) -> Transform3D:
	if nome.begins_with("sedile_ant") or nome.begins_with("poggiatesta davanti"):
		return Transform3D(Basis(), DIETRO * sedili * moti.corsa_sedile[1 if sedili > 0.0 else 0])
	if nome.begins_with("schienale_post") or nome.begins_with("poggiatesta dietro"):
		return giro(moti.perno_schienale, DX, -moti.ribalta * schienale_giu)
	return Transform3D()
