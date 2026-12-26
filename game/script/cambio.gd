class_name Cambio
extends Montaggio
## Frizione e cambio C514: il pedale stacca, le marce entrano, i denti girano coi rapporti veri, il differenziale divide il moto. Poi si smonta tutto.
## Posizioni e moti da res://dati/cambio.json, scritto da blender/cambio.py. Stessi conti di tests/cambio.py: cambiarli insieme.
## Sistema del motore, mm: x = basso, y = distribuzione (lato destro dell'auto), z = indietro. Angoli in gradi, orari visti dalla distribuzione.

const SU := Vector3(-1, 0, 0)
const DX := Vector3(0, 1, 0)
const DIETRO := Vector3(0, 0, 1)
const CUSCINETTI := ["cuscinetto_primario", "cuscinetto_secondario", "cuscinetto_differenziale"]
## Materiali che si muovono rispetto al resto del pezzo.
const MOBILI := {"cursore_sincronizzatore": ["sfera"], "reggispinta": ["anello"], "spingidisco": ["piatto", "diaframma"], "forcella_frizione": ["forcella"], "rinvio_selezione": ["leva"],
	"cuscinetto_primario": ["anello_interno", "rulli"], "cuscinetto_secondario": ["anello_interno", "rulli"], "cuscinetto_differenziale": ["anello_interno", "rulli"]}
const CON_VOLANO := ["spingidisco", "vite_spingidisco"]
const CON_PRIMARIO := ["albero_primario", "conduttore_quinta", "disco_frizione", "dado_quinta primario"]
const CON_SECONDARIO := ["rullo_sincronizzatore", "molla_sincronizzatore", "cursore_sincronizzatore", "albero_secondario", "mozzo_", "manicotto_", "anello_sincronizzatore", "dado_quinta secondario"]
const CON_CORONA := ["corona_differenziale", "scatola_differenziale", "perno_satelliti", "vite_corona"]
const FOLLI := {"ingranaggio_prima": "1", "ingranaggio_seconda": "2", "ingranaggio_terza": "3", "ingranaggio_quarta": "4", "ingranaggio_quinta": "5"}
const VERSO := {"1": 1.0, "3": 1.0, "5": 1.0, "2": -1.0, "4": -1.0, "R": -1.0}  ## +1 = asta verso il motore.
const ASTA := {"1": "12", "2": "12", "3": "34", "4": "34", "5": "5r", "R": "5r"}
const NOMI := {"": "folle", "1": "prima", "2": "seconda", "3": "terza", "4": "quarta", "5": "quinta", "R": "retromarcia"}
const VELATI := ["campana_cambio", "scatola_cambio", "scatola_differenziale", "coperchio_quinta", "supporto_cambio", "vite_cambio", "vite_coperchio_quinta", "vite_supporto_cambio", "vite_campana", "tappo_cambio", "tappo_scatto"]
## Restano sul motore quando il cambio scende.
const SUL_MOTORE := ["spingidisco", "vite_spingidisco", "disco_frizione"]
const PRESA := 0.4  ## Fino a qui l'anello sincronizzatore pareggia i giri, poi il manicotto prende i dentini.

## Per ogni passo: [inizio del nome, "vite" o spostamento in mm, da, a, resta in vista?]. Le viti escono verso la loro testa, i dadi dalla parte opposta.
const MOSSE := {
	"olio_scolato": [["tappo_cambio scarico", "vite", 0.0, 1.0]],
	"semiassi_tolte": [["semiasse destra", DX * 260, 0.4, 1.0], ["semiasse sinistra", -DX * 260, 0.4, 1.0], ["anello_semiasse 0", DX * 260, 0.4, 1.0], ["anello_semiasse 1", -DX * 260, 0.4, 1.0]],
	"cambio_svitato": [["vite_supporto_cambio", "vite", 0.0, 0.4], ["supporto_cambio", SU * 130, 0.3, 0.7], ["vite_campana", "vite", 0.5, 1.0]],
	"spingidisco_tolto": [["vite_spingidisco", "vite", 0.0, 0.5], ["spingidisco", -DX * 170, 0.4, 1.0], ["disco_frizione", -DX * 120, 0.5, 1.0]],
	"reggispinta_tolto": [["reggispinta", DX * 130, 0.0, 0.5], ["forcella_frizione", SU * 260, 0.4, 0.9], ["forcella_frizione forcella", DX * 140, 0.6, 1.0]],
	"quinta_tolta": [["vite_coperchio_quinta", "vite", 0.0, 0.3], ["coperchio_quinta", -DX * 220, 0.2, 0.5], ["dado_quinta", "vite", 0.4, 0.6], ["forcella_5", -DX * 170, 0.55, 0.9], ["manicotto_sincronizzatore 5", -DX * 170, 0.55, 0.9],
		["mozzo_5", -DX * 170, 0.55, 0.9], ["rullo_sincronizzatore 5", -DX * 170, 0.55, 0.9], ["molla_sincronizzatore 5", -DX * 170, 0.55, 0.9], ["anello_sincronizzatore quinta", -DX * 160, 0.6, 0.95], ["ingranaggio_quinta", -DX * 150, 0.65, 1.0], ["conduttore_quinta", -DX * 150, 0.65, 1.0]],
	"comando_tolto": [["vite_staffa_cavi", "vite", 0.0, 0.3], ["staffa_cavi", SU * 230, 0.25, 0.75], ["rinvio_selezione", SU * 230, 0.25, 0.75], ["albero_comando", SU * 210, 0.5, 1.0]],
	"campana_tolta": [["vite_cambio", "vite", 0.0, 0.4], ["campana_cambio", DX * 260, 0.3, 1.0], ["perno_retro", DX * 260, 0.3, 1.0], ["paraolio_primario", DX * 260, 0.3, 1.0], ["paraolio_semiasse 0", DX * 260, 0.3, 1.0],
		["cuscinetto_primario 0", DX * 260, 0.3, 1.0], ["cuscinetto_secondario 0", DX * 260, 0.3, 1.0], ["cuscinetto_differenziale 0", DX * 260, 0.3, 1.0]],
	"differenziale_tolto": [["corona_differenziale", DX * 200, 0.0, 1.0, true], ["scatola_differenziale", DX * 200, 0.0, 1.0, true], ["vite_corona", DX * 200, 0.0, 1.0, true], ["perno_satelliti", DX * 200, 0.0, 1.0, true],
		["planetario", DX * 200, 0.0, 1.0, true], ["satellite", DX * 200, 0.0, 1.0, true]],
	"differenziale_aperto": [["vite_corona", "vite", 0.0, 0.3], ["corona_differenziale", -DX * 90, 0.2, 0.5], ["perno_satelliti", SU * 130, 0.4, 0.7], ["satellite", DIETRO * 110, 0.6, 0.85], ["planetario", DIETRO * 110, 0.7, 0.95], ["scatola_differenziale", DX * 110, 0.9, 1.0]],
	"scatti_tolti": [["tappo_scatto", "vite", 0.0, 0.4], ["molla_scatto", DIETRO * 130, 0.3, 0.7], ["sfera_scatto", DIETRO * 130, 0.6, 1.0]],
	"scatola_tolta": [["sensore_velocita", -DX * 330, 0.2, 1.0], ["vite_telaio_forcelle", "vite", 0.0, 0.3], ["scatola_cambio", -DX * 330, 0.2, 1.0], ["tappo_cambio carico", -DX * 330, 0.2, 1.0], ["paraolio_semiasse 1", -DX * 330, 0.2, 1.0],
		["cuscinetto_primario 1", -DX * 330, 0.2, 1.0], ["cuscinetto_secondario 1", -DX * 330, 0.2, 1.0], ["cuscinetto_differenziale 1", -DX * 330, 0.2, 1.0]],
	"forcelle_tolte": [["ingranaggio_retro", SU * 130, 0.0, 0.6], ["leva_retro", SU * 160, 0.0, 0.7], ["telaio_forcelle", DIETRO * 170, 0.2, 1.0], ["forcella_12", DIETRO * 170, 0.2, 1.0], ["forcella_34", DIETRO * 170, 0.2, 1.0], ["asta_5r", DIETRO * 170, 0.2, 1.0]],
	"primario_tolto": [["albero_primario", -DIETRO * 200, 0.0, 1.0]],
	"marce_tolte": [["ingranaggio_quarta", -DX * 180, 0.0, 0.3], ["anello_sincronizzatore quarta", -DX * 180, 0.05, 0.35], ["manicotto_sincronizzatore 34", -DX * 190, 0.1, 0.45], ["mozzo_34", -DX * 190, 0.15, 0.5], ["rullo_sincronizzatore 34", -DX * 190, 0.12, 0.47], ["molla_sincronizzatore 34", -DX * 190, 0.14, 0.49], ["anello_sincronizzatore terza", -DX * 200, 0.2, 0.55],
		["ingranaggio_terza", -DX * 210, 0.25, 0.6], ["ingranaggio_seconda", -DX * 230, 0.35, 0.7], ["anello_sincronizzatore seconda", -DX * 240, 0.4, 0.75], ["manicotto_12", -DX * 250, 0.45, 0.8], ["mozzo_12", -DX * 250, 0.5, 0.85], ["cursore_sincronizzatore", -DX * 250, 0.47, 0.82],
		["anello_sincronizzatore prima", -DX * 260, 0.55, 0.9], ["ingranaggio_prima", -DX * 270, 0.65, 1.0]],
}
const PASSI := [
	["Guarda dentro", "spaccato", 1.0, "Da una parte il motore, dall'altra il cambio, in mezzo la frizione. Due alberi: il primario gira col motore, il secondario con le ruote."],
	["Falla girare in folle", "giri", 2.0, "Tutti gli ingranaggi sono già in presa e girano. Ma sul secondario sono folli: girano a vuoto e le ruote stanno ferme."],
	["Premi la frizione", "pedale", 1.0, "Il cavo tira la leva, il reggispinta preme le punte del diaframma, il piatto si allontana di un millimetro e mezzo. Il disco è libero."],
	["Metti la prima", "marcia_1", 1.0, "La forcella spinge il manicotto. Prima l'anello d'ottone pareggia i giri, poi i dentini si agganciano. Se gratta, l'anello è finito o la frizione non stacca."],
	["Lascia la frizione", "pedale", 0.0, "Il diaframma stringe il disco tra piatto e volano. Il mozzo ha le molle: assorbono lo strappo."],
	["Muoviti in prima", "giri", 6.0, "43 denti su 11, poi 55 su 16: servono 13,4 giri di motore per uno di ruota. Tanta forza, poca strada."],
	["Prova una curva", "ruota_ferma", 1.0, "Ora una ruota è bloccata. È il caso limite della curva: guarda i satelliti al centro della corona."],
	["Gira con una ruota ferma", "giri_curva", 14.0, "I satelliti rotolano su quella ferma e l'altra va al doppio. In rettilineo invece stanno fermi. Sul ghiaccio è un guaio: gira solo la ruota che slitta."],
	["Torna dritto", "ruota_ferma", 0.0, "Le due ruote di nuovo insieme."],
	["Frizione giù", "pedale", 1.0, "Per cambiare marcia bisogna togliere la spinta dai dentini."],
	["Metti la quinta", "marcia_5", 1.0, "La quinta sta fuori dalla scatola, sotto il coperchio di lamiera: 35 denti su 39. Il secondario gira più veloce del motore."],
	["Frizione su", "pedale", 0.0, "Ora poca forza e tanta strada."],
	["Muoviti in quinta", "giri", 18.0, "Tre giri di motore per uno di ruota, contro i 13 della prima."],
	["Ferma e frizione giù", "pedale", 1.0, "Per la retro l'auto deve essere ferma: non c'è l'anello che pareggia i giri."],
	["Metti la retro", "marcia_R", 1.0, "Un terzo ingranaggio si infila tra i due alberi, coi denti dritti: per questo la retro fischia. Se gratta, aspetta tre secondi a pedale giù."],
	["Lascia piano", "pedale", 0.0, "Con un ingranaggio in più in mezzo, il secondario gira al contrario."],
	["Muoviti indietro", "giri", 22.0, "Guarda la corona: verso opposto a prima."],
	["Torna in folle", "marcia_R", 0.0, "Lo scatto che senti è una sfera che cade in una gola dell'asta: tre gole, marcia, folle, marcia. Se la molla è stanca, la marcia salta fuori. Fine del giro di prova: adesso si smonta."],
	["Richiudi", "spaccato", 0.0, "Per cambiare la frizione il cambio deve scendere: è tutta manodopera, per questo si cambia il kit intero."],
	["Scola l'olio", "olio_scolato", 1.0, "PRIMA prova che il tappo di carico in alto si sviti: se è bloccato non potresti più riempire. Auto in piano sui cavalletti, batteria staccata. 1,65 litri, dal manuale Fiat."],
	["Sfila le semiassi", "semiassi_tolte", 1.0, "Prima via ruote, montanti e avviamento. Leva corta tra giunto e scatola, un colpo secco: l'anello elastico in punta si stringe e lascia il planetario. Non tirare l'albero: il giunto si apre."],
	["Svita il cambio", "cambio_svitato", 1.0, "PRIMA sostieni il motore da sopra e il cambio con un cric: tolto il supporto non li regge più niente. Poi i tre cavi (vista Comandi) e le viti della campana."],
	["Togli il cambio", "cambio_tolto", 1.0, "Pesa 33 kg: in due o col cric da cambi, mai sulle braccia da sdraiato. Dritto indietro finché il primario esce dal disco, poi giù."],
	["Togli la frizione", "spingidisco_tolto", 1.0, "Sei viti da 10, mezzo giro ciascuna, in croce. Il disco cade: tienilo. Polvere: panno umido, mai aria compressa. Guarda la faccia del volano."],
	["Porta il cambio al banco", "al_banco", 1.0, "Per la frizione basta così. Il resto è il cambio aperto: lavoro lungo, fotografa ogni pezzo e segna i versi."],
	["Togli il reggispinta", "reggispinta_tolto", 1.0, "Scorre sulla guida. Si cambia sempre insieme alla frizione. La leva: tolta la spina, l'albero esce dall'alto. Se è dura, pulisci e ingrassa le boccole."],
	["Togli la quinta", "quinta_tolta", 1.0, "Lamierino, poi i due dadi ribaditi: innesta due marce insieme per bloccare gli alberi. Togli la spina della forcella e sfila tutto, manicotto IN FOLLE e straccio attorno: sotto ci sono tre rulli con tre molle, e saltano."],
	["Togli il comando", "comando_tolto", 1.0, "Tre viti, poi la staffa dei cavi col suo rinvio. L'albero esce dall'alto, ma solo in folle: altrimenti il dito resta agganciato alle aste."],
	["Togli la campana", "campana_tolta", 1.0, "Dieci viti, poi mazzuolo di gomma. Mai cacciaviti tra i piani: lì tiene solo il sigillante."],
	["Togli il differenziale", "differenziale_tolto", 1.0, "Esce girando un poco: i denti della corona sono inclinati, come una vite."],
	["Apri il differenziale", "differenziale_aperto", 1.0, "Corona, perno, due satelliti, due planetari. Se la corona è rovinata si cambia col secondario: sono accoppiati."],
	["Togli gli scatti", "scatti_tolti", 1.0, "Tre grani dietro, esagono da 4: sotto ognuno una molla e una sfera. Tieni il dito, saltano. Sono loro il «clic» della leva. Se resti senza una sfera, è rimasta nel foro: calamita."],
	["Togli la scatola", "scatola_tolta", 1.0, "Prima le due viti del telaio delle forcelle, da davanti. Poi gli alberi escono dalla scatola tutti insieme, con le forcelle."],
	["Togli le forcelle", "forcelle_tolte", 1.0, "Tre aste per cinque marce e la retro. La leva piatta rovescia il movimento: quinta e retro stanno sulla stessa asta."],
	["Togli il primario", "primario_tolto", 1.0, "I pignoni sono ricavati nell'albero: un dente scheggiato vuol dire albero nuovo."],
	["Sfila le marce", "marce_tolte", 1.0, "Quarta, terza, seconda, prima. Per ogni anello d'ottone: premilo sul cono e misura il gioco con lo spessimetro. Rulli e molle della 3-4 e i tre cursori della 1-2 in sacchetti segnati."],
	["Rimetti le marce", "marce_tolte", 0.0, "Piste oliate, anelli bagnati d'olio. Ogni anello torna sul suo cono. Molle, poi manicotto coi segni davanti alle molle, poi rulli: ordine del manuale Fiat."],
	["Rimetti il primario", "primario_tolto", 0.0, "I due alberi vanno accostati insieme, coi denti in presa."],
	["Rimetti le forcelle", "forcelle_tolte", 0.0, "Ogni forcella nella sua gola. Tutto in folle."],
	["Infila nella scatola", "scatola_tolta", 0.0, "Alberi e forcelle in un colpo solo, dritti. Due viti sul telaio, con frenafiletti."],
	["Rimetti gli scatti", "scatti_tolti", 0.0, "Aste in folle, poi sfera, molla, grano a filo con frenafiletti. Le tre molle devono essere lunghe uguali. Muovi ogni asta: deve scattare in tre posizioni."],
	["Chiudi il differenziale", "differenziale_aperto", 0.0, "Planetari e satelliti oliati. Viti della corona nuove, con frenafiletti, in croce: 88 Nm è un valore usuale, da confermare."],
	["Rimetti il differenziale", "differenziale_tolto", 0.0, "Il precarico dei suoi cuscinetti si regola con gli spessori: serve il manuale."],
	["Rimetti la campana", "campana_tolta", 0.0, "Piani puliti e cordone sottile di sigillante. Viti in croce, 20 Nm dal manuale Fiat. Gli alberi devono girare a mano."],
	["Rimetti il comando", "comando_tolto", 0.0, "Il dito entra nelle tre tacche allineate, i pioli del rinvio nel collare. Prova tutte le marce adesso, non sull'auto."],
	["Rimetti la quinta", "quinta_tolta", 0.0, "Dadi nuovi, 118 Nm dal manuale Fiat, poi ribadisci il collare. Spina della forcella nuova."],
	["Rimetti il reggispinta", "reggispinta_tolto", 0.0, "Un velo di grasso su guida e punte. Troppo grasso finisce sul disco."],
	["Torna all'auto", "al_banco", 0.0, "Prima di rimontare guarda il paraolio dell'albero motore: se perde, è ora."],
	["Rimonta la frizione", "spingidisco_tolto", 0.0, "Volano e piatto sgrassati. Mozzo sporgente verso il cambio. Senza cuscinetto pilota il disco si centra con l'attrezzo. Viti in croce: 10 Nm, dal manuale Fiat."],
	["Rimonta il cambio", "cambio_tolto", 0.0, "Ben dritto. Se non accosta a mano, gira un poco l'albero motore da una vite della puleggia. Non tirarlo con le viti e non farlo pendere dal disco."],
	["Avvita il cambio", "cambio_svitato", 0.0, "Tre viti qui, sull'auto controlla quante sono: 80 Nm, dal manuale Fiat. Supporto, cavi e regolazione della frizione."],
	["Rimetti le semiassi", "semiassi_tolte", 0.0, "Paraoli e anelli elastici nuovi. Spingi finché l'anello elastico scatta: tirando il giunto non deve uscire."],
	["Riempi d'olio", "olio_scolato", 0.0, "Tappo in basso con la calamita pulita. Riempi dal tappo di carico finché l'olio arriva al bordo. Poi prova ogni marcia a motore spento."],
]
## Dove guarda la camera: punto nel sistema del motore (mm), distanza, rotazione.
const VICINO := {
	"spaccato": [Vector3(20, -330, 60), 1.0, Vector2(2.65, 0.3)], "giri": [Vector3(20, -340, 70), 0.95, Vector2(2.65, 0.42)], "pedale": [Vector3(0, -225, 0), 0.62, Vector2(2.25, 0.25)],
	"marcia_1": [Vector3(0, -330, 60), 0.62, Vector2(2.6, 0.5)], "marcia_5": [Vector3(0, -470, 60), 0.62, Vector2(2.6, 0.4)], "marcia_R": [Vector3(-20, -330, 50), 0.6, Vector2(2.6, 0.9)], "ruota_ferma": [Vector3(76, -253, 165), 0.5, Vector2(4.0, 0.55)],
	"giri_curva": [Vector3(76, -253, 165), 0.5, Vector2(4.0, 0.55)],
	"olio_scolato": [Vector3(110, -290, 120), 0.95, Vector2(2.7, -0.25)], "semiassi_tolte": [Vector3(60, -260, 140), 1.9, Vector2(2.75, 0.15)], "cambio_svitato": [Vector3(0, -300, 40), 1.2, Vector2(2.6, 0.45)], "cambio_tolto": [Vector3(0, -260, 40), 1.45, Vector2(2.55, 0.25)],
	"spingidisco_tolto": [Vector3(0, -240, 0), 1.0, Vector2(2.5, 0.2)], "al_banco": [Vector3(20, -340, 70), 0.77, Vector2(2.6, 0.3)], "reggispinta_tolto": [Vector3(-40, -200, 20), 0.64, Vector2(0.95, 0.3)], "quinta_tolta": [Vector3(0, -440, 60), 0.72, Vector2(2.5, 0.3)],
	"comando_tolto": [Vector3(-80, -370, 120), 0.61, Vector2(2.6, 0.4)], "campana_tolta": [Vector3(20, -240, 80), 0.90, Vector2(0.8, 0.25)], "differenziale_tolto": [Vector3(30, -230, 100), 0.83, Vector2(0.95, 0.25)], "differenziale_aperto": [Vector3(60, -80, 165), 0.54, Vector2(0.9, 0.25)],
	"scatti_tolti": [Vector3(-22, -450, 175), 0.5, Vector2(-2.6, 0.4)],
	"scatola_tolta": [Vector3(0, -390, 70), 0.77, Vector2(2.6, 0.35)], "forcelle_tolte": [Vector3(0, -370, 90), 0.61, Vector2(2.6, 0.45)], "primario_tolto": [Vector3(0, -370, 20), 0.61, Vector2(2.4, 0.45)], "marce_tolte": [Vector3(0, -420, 70), 0.72, Vector2(2.35, 0.35)],
}
const DURATE := {"semiassi_tolte": 1.6, "giri": 6.0, "giri_curva": 6.0, "marce_tolte": 2.2, "quinta_tolta": 1.8, "differenziale_aperto": 1.8, "marcia_1": 1.6, "marcia_5": 1.6, "marcia_R": 1.6, "pedale": 1.0, "cambio_tolto": 1.4}

var centro := Vector3(-0.09, -0.84, -0.09)
var SGUARDI := {}
var moti: Dictionary
var voci: Array[Dictionary] = []
var gruppo := Node3D.new()  ## Cambio e frizione, nel sistema del motore.
var motore: Motore          ## Il motore con l'avantreno: quelli della vista Motore.
var volano := 0.0           ## Gradi di volano, primario, secondario, corona e delle due ruote (destra, sinistra).
var primario := 0.0
var secondario := 0.0
var corona := 0.0
var ruote := [0.0, 0.0]
var rinvio := 0.0
var marcia := ""
var innesto := 0.0
var _agganciato := false
var _sec_da := 0.0
var _sec_a := 0.0
var _stato_passi := {}
var _diaframma: MeshInstance3D
var _arrays := []
var _a_riposo: PackedVector3Array

## Giri dell'albero motore. A frizione premuta il primario resta fermo.
var giri := 0.0:
	set(v):
		var d := (v - giri) * 360.0
		giri = v
		volano += d
		if pedale < 0.5:
			primario += d
			if marcia and _agganciato:
				var prima := corona
				_porta_secondario(secondario + d * _rapporto(marcia))
				ruote[0] += (corona - prima) * (1.0 + ruota_ferma)
				ruote[1] += (corona - prima) * (1.0 - ruota_ferma)
				if marcia == "R":
					rinvio -= d * moti.retro[0] / moti.retro[1]
		if motore and motore.visible:
			motore.giri = fposmod(giri, 2.0)
		_posa()
## Gli stessi giri, ma con lo sguardo sui satelliti.
var giri_curva: float:
	set(v):
		giri = v
	get:
		return giri
var pedale := 0.0:
	set(v):
		pedale = v
		_fletti()
		_posa()
## 1 = la ruota sinistra e' bloccata.
var ruota_ferma := 0.0
var spaccato := 0.0:
	set(v):
		spaccato = v
		_vela()
		if motore and motore.auto:
			motore.auto.visible = v < 0.3
		_posa()
var cambio_tolto := 0.0:
	set(v):
		cambio_tolto = v
		_posa()
var al_banco := 0.0:
	set(v):
		al_banco = v
		if motore:
			motore.visible = v < 0.5
		_posa()


func _set(nome: StringName, v: Variant) -> bool:
	var n := String(nome)
	if n.begins_with("marcia_") and VERSO.has(n.trim_prefix("marcia_")):
		_innesta(n.trim_prefix("marcia_"), float(v))
		return true
	if not MOSSE.has(n):
		return false
	_stato_passi[n] = float(v)
	if n == "semiassi_tolte" and motore and motore.auto:  # prima escono ruota, montante e gamba
		var k := clampf(float(v) / 0.4, 0.0, 1.0)
		for lato in motore.auto._ruotano:
			lato.position.y = 0.4 * k
			lato.visible = k < 1.0
	_posa()
	return true


func _get(nome: StringName) -> Variant:
	var n := String(nome)
	if n.begins_with("marcia_") and VERSO.has(n.trim_prefix("marcia_")):
		return innesto if marcia == n.trim_prefix("marcia_") else 0.0
	return _stato_passi.get(n, 0.0) if MOSSE.has(n) else null


func monta(usato: bool, con_motore := true) -> void:
	var dati: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://dati/cambio.json"))
	moti = dati.moti
	gruppo.name = "Cambio"
	gruppo.position = Punti.punto("motore") / 1000.0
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
				_voce("%s %s" % [s.nome, n], s.id, n, parti[n], dove)
			else:
				fermo.add_child(parti[n])
	_monta_semiassi(usato)
	_diaframma = pezzi["spingidisco diaframma"]
	_diaframma.mesh = LibreriaMateriali.a_riposo(_diaframma.mesh)
	_arrays = _diaframma.mesh.surface_get_arrays(0)
	_a_riposo = _arrays[Mesh.ARRAY_VERTEX]
	for k in VICINO:
		SGUARDI[k] = [(VICINO[k][0] + Punti.punto("motore")) / 1000.0, VICINO[k][1], VICINO[k][2]]
	if con_motore:
		motore = Motore.new()
		motore.name = "Motore"
		add_child(motore)
		motore.monta(usato)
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
	voci.append({"nome": nome, "id": id, "materiale": materiale, "nodo": nodo, "sede": dove, "mosse": mosse, "sul_motore": id in SUL_MOTORE})


## Le due semiassi, distese dal differenziale alla ruota sollevata: punti come in Avantreno. Il giunto interno sta dritto, il resto pende un poco.
func _monta_semiassi(usato: bool) -> void:
	var p := Parte.carica("semiasse_ant")
	var centro_ruota: float = p.quota("centro_giunto_ruota")
	var mezzeria := Punti.numero("mezzeria")
	for sinistra in [false, true]:
		var lunga: float = p.quota("lunghezza_sinistra" if sinistra else "lunghezza")
		var tratto := lunga - Avantreno.PUNTA_CODOLO - centro_ruota - Avantreno.CENTRO_CAMBIO
		var giunto := Vector3(0, -Avantreno.SPALLAMENTO - centro_ruota, 0)
		var interno := giunto + Vector3(-Avantreno.SALITA_CAMBIO, -tratto, 0)
		var piega := Basis(Vector3.BACK, atan2(-Avantreno.SALITA_CAMBIO, tratto))
		var nodo := Node3D.new()
		var parti := Parte.separa(p.modello(_stato("semiasse_ant", usato), sinistra))
		for n in parti:
			var t := Transform3D(Basis(), Vector3(0, -Avantreno.SPALLAMENTO, 0))
			if n in ["albero", "gomma", "gomma_cambio"]:
				t = Transform3D(piega, giunto - piega * Vector3(0, -centro_ruota, 0))
			elif n == "interno":
				t.origin = interno - Vector3(0, Avantreno.PUNTA_CODOLO - lunga + Avantreno.CENTRO_CAMBIO, 0)
			parti[n].transform = Transform3D(t.basis, t.origin / 1000.0)
			nodo.add_child(parti[n])
		var dove := Transform3D()
		if sinistra:
			nodo.scale.y = -1.0
			dove = Transform3D(Basis.from_scale(Vector3(1, -1, 1)), Vector3(0, 2.0 * mezzeria, 0))
		dove.origin -= Punti.punto("motore")
		_voce("semiasse sinistra" if sinistra else "semiasse destra", "semiasse_ant", "", nodo, dove)


# --- Moto -------------------------------------------------------------------------------------------------------------
## Giri del secondario per ogni giro del primario, col segno: in presa diretta tra due ruote il verso si inverte.
func _rapporto(m: String) -> float:
	return float(moti.retro[0]) / moti.retro[2] if m == "R" else -float(moti.marce[m][0]) / moti.marce[m][1]


## Dove deve stare il secondario perche' i dentini (o i denti della retro) entrino: la posizione buona piu' vicina.
func aggancio(m: String) -> float:
	var giusto := primario * _rapporto(m)
	var passo: float = 360.0 / (moti.retro[2] if m == "R" else moti.denti_innesto)
	return giusto + passo * roundf((secondario - giusto) / passo)


func _porta_secondario(g: float) -> void:
	secondario = g
	corona = -g * moti.finale[0] / moti.finale[1]


func _innesta(m: String, v: float) -> void:
	if marcia != m:
		if v <= 0.0:
			return
		marcia = m
		innesto = 0.0
		_agganciato = false
		_sec_da = secondario
		_sec_a = aggancio(m)
		if m == "R":
			rinvio = -primario * moti.retro[0] / moti.retro[1]
	if v > innesto and not _agganciato:  # l'anello sincronizzatore trascina il secondario, e con lui le ruote
		var prima := corona
		_porta_secondario(lerpf(_sec_da, _sec_a, minf(v / PRESA, 1.0)))
		for i in 2:
			ruote[i] += corona - prima
		_agganciato = v >= PRESA
	innesto = v
	if v <= 0.0:
		marcia = ""
		_agganciato = false
	_posa()


## Corsa di un'asta, mm verso il motore.
func corsa_asta(a: String) -> float:
	return VERSO[marcia] * moti.corsa * innesto if marcia and ASTA[marcia] == a else 0.0


## Quanto sale la sfera di scatto: rotola sul bordo della gola, poi sul tondo, poi ricade nella gola accanto.
func alzata_sfera(corsa: float) -> float:
	var r: float = moti.scatto.sfera
	var h: float = moti.scatto.gola
	var x := absf(corsa - moti.corsa * roundf(corsa / moti.corsa))
	var bordo := sqrt(r * r - (r - h) ** 2)
	return h - r + sqrt(r * r - (bordo - x) ** 2) if x < bordo else h


## Quanto rientra il rullo (o la pallina del cursore) col manicotto spostato: esce dalla tacca, scorre sotto i denti, in fondo si affaccia dal bordo.
func rientro(corsa: float, k: String) -> float:
	var r: float = moti.sincro.raggio
	var h: float = moti.sincro.scende
	var x := absf(corsa)
	var meta: float = moti.sincro.meta[k]
	var bordo := sqrt(r * r - (r - h) ** 2)
	if x < bordo:
		return h - r + sqrt(r * r - (bordo - x) ** 2)
	return h if x <= meta else h - r + sqrt(r * r - minf(x - meta, r) ** 2)


## Altezza del dito del comando: prima si sceglie il piano, poi si innesta.
func piano() -> float:
	return lerpf(moti.piano_folle, moti.piani[marcia] if marcia else moti.piano_folle, minf(innesto * 5.0, 1.0))


func corsa_frizione() -> float:
	var f: Dictionary = moti.frizione
	var a: float = deg_to_rad(f.angolo) * pedale
	return f.braccio * sin(a) + f.pattino * (1.0 - cos(a))


## Il diaframma fa da bilancia sul fulcro: le punte vanno verso il motore, il bordo si allontana.
func flessione(r: float) -> float:
	var f: Dictionary = moti.frizione
	return corsa_frizione() * (f.fulcro - r) / (f.fulcro - f.punte)


func _fletti() -> void:
	if _arrays.is_empty():
		return
	var punti := PackedVector3Array()
	for p in _a_riposo:
		punti.append(p + Vector3(0, flessione(Vector2(p.x, p.z).length() * 1000.0) / 1000.0, 0))
	_arrays[Mesh.ARRAY_VERTEX] = punti
	var mat := _diaframma.mesh.surface_get_material(0)
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _arrays, [], {}, LibreriaMateriali.FORMATO_RIPOSO)
	m.surface_set_material(0, mat)
	m.set_meta("riposo", true)
	_diaframma.mesh = m


static func _attorno(asse: Vector3, g: float, p: Vector3) -> Transform3D:
	var b := Basis(asse, g)
	return Transform3D(b, p - b * p)


func _comincia(nome: String, voci_: Array) -> bool:
	return voci_.any(func(x: String) -> bool: return nome.begins_with(x))


func _dove(v: Dictionary) -> Transform3D:
	var id: String = v.id
	var m: Transform3D = v.sede
	var sec: Array = moti.secondario
	var dif: Array = moti.differenziale
	if id in CUSCINETTI:
		var quanto := 1.0 if v.materiale == "anello_interno" else 0.5 if v.materiale == "rulli" else 0.0
		match id:
			"cuscinetto_primario":
				return Motore.orario(primario * quanto) * m
			"cuscinetto_secondario":
				return Motore.orario(secondario * quanto, sec[0], sec[1]) * m
		return Motore.orario(corona * quanto, dif[0], dif[1]) * m
	match id:
		"reggispinta":
			return Transform3D(Basis(), Vector3(0, corsa_frizione(), 0)) * Motore.orario(volano if v.materiale else 0.0) * m
		"forcella_frizione":
			var a: Array = moti.frizione.albero
			return _attorno(Vector3.LEFT, deg_to_rad(moti.frizione.angolo) * pedale, Vector3(0, -a[1], a[0])) * m
		"ingranaggio_retro":
			var via: float = maxf(0.0, -corsa_asta("5r")) * moti.corsa_rinvio / moti.corsa
			return Transform3D(Basis(), Vector3(0, via, 0)) * Motore.orario(rinvio, moti.rinvio[0], moti.rinvio[1]) * m
		"leva_retro":
			var d := maxf(0.0, -corsa_asta("5r"))
			var g := asin((d - 4.0) / moti.braccio_asta) - asin(-4.0 / moti.braccio_asta)
			return _attorno(Vector3.RIGHT, g, Vector3(0, -moti.fulcro[1], moti.fulcro[0])) * m
		"rinvio_selezione":
			if not v.materiale:
				return m
			var r: Dictionary = moti.rinvio_selezione
			return _attorno(Vector3.UP, asin((piano() - moti.piano_folle) / r.braccio), Vector3(-r.perno[0], -moti.comando[1], r.perno[1])) * m
		"albero_comando":
			var y := corsa_asta(ASTA[marcia]) if marcia else 0.0
			return Transform3D(Basis(), Vector3(moti.piano_folle - piano(), 0, 0)) * _attorno(Vector3.RIGHT, asin(y / moti.raggio_dito), Vector3(0, -moti.comando[1], moti.comando[0])) * m
		"sfera_scatto":
			return Transform3D(Basis(), Vector3(0, 0, alzata_sfera(corsa_asta(v.nome.get_slice(" ", 1))))) * m
		"molla_scatto":  # si accorcia tra sfera e grano
			return m * Transform3D(Basis.from_scale(Vector3(1, 1.0 - alzata_sfera(corsa_asta(v.nome.get_slice(" ", 1))) / moti.scatto.molla, 1)), Vector3.ZERO)
		"planetario", "anello_semiasse":
			return Motore.orario(ruote[int(v.nome.right(1))], dif[0], dif[1]) * m
		"satellite":
			var g := deg_to_rad((ruote[0] - corona) * moti.bevel[0] / moti.bevel[1])
			var c := Vector3(-dif[0], -moti.centro_differenziale, dif[1])
			return Motore.orario(corona, dif[0], dif[1]) * _attorno(Vector3.LEFT, g if v.nome.ends_with("0") else -g, c) * m
		"semiasse_ant":
			return Motore.orario(ruote[0 if v.nome == "semiasse destra" else 1], dif[0], dif[1]) * m if _stato_passi.get("semiassi_tolte", 0.0) == 0.0 and spaccato > 0.0 else m
	if id in CON_VOLANO:
		var su := flessione(moti.frizione.piatto) if v.materiale == "piatto" else 0.0
		return Transform3D(Basis(), Vector3(0, su, 0)) * Motore.orario(volano) * m
	if _comincia(v.nome, CON_PRIMARIO):
		return Motore.orario(primario) * m
	if FOLLI.has(id):
		return Motore.orario(primario * _rapporto(FOLLI[id]), sec[0], sec[1]) * m
	if id in ["rullo_sincronizzatore", "molla_sincronizzatore", "cursore_sincronizzatore"]:
		var k: String = v.nome.get_slice(" ", 1)
		var giu := rientro(corsa_asta("5r" if k == "5" else k), k)
		var dentro := Transform3D()
		if id == "molla_sincronizzatore":
			dentro.basis = Basis.from_scale(Vector3(1, 1.0 - giu / moti.sincro.molla, 1))
		elif id == "rullo_sincronizzatore" or v.materiale == "sfera":
			dentro.origin.y = -giu
		return Motore.orario(secondario, sec[0], sec[1]) * m * dentro
	if _comincia(v.nome, CON_SECONDARIO):
		var via := 0.0
		if id.begins_with("manicotto"):
			via = corsa_asta("12" if id == "manicotto_12" else "34" if v.nome.ends_with("34") else "5r")
		return Transform3D(Basis(), Vector3(0, via, 0)) * Motore.orario(secondario, sec[0], sec[1]) * m
	if id.begins_with("forcella_") or id == "asta_5r":
		return Transform3D(Basis(), Vector3(0, corsa_asta({"forcella_12": "12", "forcella_34": "34"}.get(id, "5r")), 0)) * m
	if id in CON_CORONA:
		return Motore.orario(corona, dif[0], dif[1]) * m
	return m


func _posa() -> void:
	if voci.is_empty() or moti.is_empty():
		return
	for v in voci:
		var t := _dove(v)
		var visibile := true
		for m in v.mosse:
			var k: float = clampf((_stato_passi.get(m[0], 0.0) - m[3]) / (m[4] - m[3]), 0.0, 1.0)
			if k == 0.0:
				continue
			if m[2] is Vector3:
				if m[0] == "differenziale_tolto":  # i denti elicoidali lo fanno girare mentre esce
					t = Motore.orario(moti.avvitamento_corona * m[2].y * k, moti.differenziale[0], moti.differenziale[1]) * t
				t.origin += m[2] * k
			else:
				var verso := -1.0 if v.id.begins_with("dado") else 1.0
				t = t * Transform3D(Basis(Vector3.UP, TAU * minf(60.0 * k, 20.0) / 1.25), Vector3(0, 75.0 * k * verso, 0))
			visibile = visibile and (k < 1.0 or m.size() > 5)
		if v.id == "semiasse_ant":
			visibile = visibile and al_banco < 0.5 and motore != null
		elif v.sul_motore:
			visibile = visibile and al_banco < 0.5
		else:
			t.origin += (-DX * 420.0 * minf(cambio_tolto * 1.5, 1.0) + -SU * 260.0 * maxf(cambio_tolto * 3.0 - 2.0, 0.0)) * (1.0 - al_banco)
			visibile = visibile and (cambio_tolto < 1.0 or al_banco > 0.0)
		t.origin /= 1000.0
		v.nodo.transform = t
		v.nodo.visible = visibile


# --- Vista in trasparenza ---------------------------------------------------------------------------------------------
func _vela() -> void:
	_vela_mesh(_da_velare(), spaccato)


func _da_velare() -> Array:
	var out := []
	for v in voci:
		if v.id in VELATI:
			out.append_array(mesh_di(v.nodo))
	return out


func rivestito() -> void:
	_ricorda(_da_velare())
	_vela()
	if motore:
		motore.rivestito()


## Altezza del pavimento, m verso il basso dal centro ruota: auto sul ponte, che si alza quando il cambio deve scendere.
func suolo() -> float:
	return 0.385 + 0.55 * maxf(al_banco, float(_stato_passi.get("semiassi_tolte", 0.0)))
