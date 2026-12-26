class_name Porte
extends GruppoAuto
## Porte con serrature e alzacristalli, vetri, portellone e paraurti posteriore, sull'auto intera. Posizioni e moti da res://dati/porte.json (blender/porte.py).

const ATTORNO := {
	"cellula": ["paratia", "tunnel_pianale", "sottoporta", "fiancata", "tetto", "passaruota_post", "pannello_coda"],
	"scocca": ["longherone_ant", "pianale", "traversa_superiore_ant", "traversa_rinforzo_ant"],
	"carrozzeria": ["ossatura_parafango", "parafango_ant", "passaruota_ant", "cofano_ant", "griglia_ant", "paraurti_ant", "fendinebbia", "cornice_fendinebbia", "portatarga_ant", "targa_ant"],
	"elettrico": ["faro_ant", "fanale_post", "freccia_laterale", "interruttore_alzacristallo", "pulsantiera_plancia", "cablaggio_porte"],
	"interni": ["pannello_porta_ant", "pannello_porta_post", "sedile_ant", "sedile_post", "schienale_post", "poggiatesta", "guida_sedile"],
	"plancia": ["rivestimento_plancia", "cornice_quadro", "cassetto_plancia", "vano_plancia", "bocchetta_plancia"],
	"alimentazione": ["bocchettone_benzina", "tappo_benzina"],
}
const MOSSE := {
	"sportello_aperto": [["sportello_benzina", DX * 160, 0.0, 1.0]],
	"pannelli_tolti": [["maniglia_interna ant destra", -DX * 260, 0.0, 1.0], ["maniglia_interna ant sinistra", DX * 260, 0.0, 1.0], ["maniglia_interna post destra", -DX * 260, 0.0, 1.0], ["maniglia_interna post sinistra", DX * 260, 0.0, 1.0], ["manovella_vetro destra", -DX * 260, 0.0, 1.0], ["manovella_vetro sinistra", DX * 260, 0.0, 1.0],
		["pannello_porta_ant destro", -DX * 90, 0.0, 0.5], ["pannello_porta_ant destro", SU * 420, 0.5, 1.0], ["pannello_porta_ant sinistro", DX * 90, 0.0, 0.5], ["pannello_porta_ant sinistro", SU * 420, 0.5, 1.0],
		["pannello_porta_post destro", -DX * 90, 0.0, 0.5], ["pannello_porta_post destro", SU * 420, 0.5, 1.0], ["pannello_porta_post sinistro", DX * 90, 0.0, 0.5], ["pannello_porta_post sinistro", SU * 420, 0.5, 1.0]],
	"vetri_tolti": [["vetro_porta", SU * 420, 0.0, 1.0]],
	"altoparlanti_tolti": [["vite_altoparlante", "vite", 0.0, 0.4], ["altoparlante ant destra", -DX * 260, 0.4, 1.0], ["altoparlante ant sinistra", DX * 260, 0.4, 1.0], ["altoparlante post destra", -DX * 260, 0.4, 1.0], ["altoparlante post sinistra", DX * 260, 0.4, 1.0]],
	"alzacristalli_tolti": [["dado_alzacristallo", "dado", 0.0, 0.35], ["alzacristallo_ant destra", -DX * 8, 0.35, 0.45], ["alzacristallo_ant sinistra", DX * 8, 0.35, 0.45], ["alzacristallo_ant destra", -DX * 300, 0.45, 1.0], ["alzacristallo_ant sinistra", DX * 300, 0.45, 1.0], ["alzacristallo_post destra", -DX * 8, 0.35, 0.45], ["alzacristallo_post sinistra", DX * 8, 0.35, 0.45], ["alzacristallo_post destra", -DX * 300, 0.45, 1.0], ["alzacristallo_post sinistra", DX * 300, 0.45, 1.0]],
	"serrature_tolte": [["vite_serratura_porta ", "vite", 0.0, 0.35], ["serratura_porta ant", -SU * 90, 0.35, 0.55], ["serratura_porta ant destra", -DX * 260, 0.55, 1.0], ["serratura_porta ant sinistra", DX * 260, 0.55, 1.0], ["serratura_porta post", -SU * 90, 0.35, 0.55], ["serratura_porta post destra", -DX * 260, 0.55, 1.0], ["serratura_porta post sinistra", DX * 260, 0.55, 1.0]],
	"cilindretti_tolti": [["cilindretto_porta destra asta", -DX * 200, 0.0, 0.4], ["cilindretto_porta destra molletta", -DX * 160, 0.1, 0.5], ["cilindretto_porta destra corpo", DX * 200, 0.5, 1.0], ["cilindretto_porta destra testa", DX * 120, 0.5, 1.0], ["cilindretto_porta sinistra asta", DX * 200, 0.0, 0.4], ["cilindretto_porta sinistra molletta", DX * 160, 0.1, 0.5], ["cilindretto_porta sinistra corpo", -DX * 200, 0.5, 1.0], ["cilindretto_porta sinistra testa", -DX * 120, 0.5, 1.0]],
	"tiranti_tolti": [["vite_portellone tirante", "vite", 0.0, 0.3], ["vite_scontrino tirante", "vite", 0.0, 0.3], ["tirante_porta ant destra attacco", Vector3(0, 75, 208), 0.35, 1.0], ["tirante_porta ant destra braccio", Vector3(0, 75, 208), 0.35, 1.0], ["tirante_porta ant destra guida", -DX * 240, 0.45, 1.0], ["tirante_porta ant sinistra attacco", Vector3(0, -75, 208), 0.35, 1.0], ["tirante_porta ant sinistra braccio", Vector3(0, -75, 208), 0.35, 1.0], ["tirante_porta ant sinistra guida", DX * 240, 0.45, 1.0], ["tirante_porta post destra attacco", Vector3(0, 75, 208), 0.35, 1.0], ["tirante_porta post destra braccio", Vector3(0, 75, 208), 0.35, 1.0], ["tirante_porta post destra guida", -DX * 240, 0.45, 1.0], ["tirante_porta post sinistra attacco", Vector3(0, -75, 208), 0.35, 1.0], ["tirante_porta post sinistra braccio", Vector3(0, -75, 208), 0.35, 1.0], ["tirante_porta post sinistra guida", DX * 240, 0.45, 1.0]],
	"guarnizioni_porta_tolte": [["guarnizione_porta_ant destra", DX * 320, 0.0, 1.0], ["guarnizione_porta_ant sinistra", -DX * 320, 0.0, 1.0], ["guarnizione_porta_post destra", DX * 320, 0.0, 1.0], ["guarnizione_porta_post sinistra", -DX * 320, 0.0, 1.0]],
	"scontrini_tolti": [["vite_scontrino ant", "vite", 0.0, 0.4], ["vite_scontrino post", "vite", 0.0, 0.4], ["scontrino_porta ", -DIETRO * 140, 0.4, 1.0]],
	"specchi_tolti": [["specchio_est destra", DX * 260, 0.0, 1.0], ["specchio_est sinistra", -DX * 260, 0.0, 1.0]],
	"porte_tolte": [["vite_cerniera_porta porta", "vite", 0.0, 0.35], ["porta_ant destra", DX * 520, 0.35, 1.0], ["porta_ant sinistra", -DX * 520, 0.35, 1.0], ["porta_post destra", DX * 520, 0.35, 1.0], ["porta_post sinistra", -DX * 520, 0.35, 1.0],
		["vetro_porta_ant destra", DX * 520, 0.35, 1.0], ["vetro_porta_ant sinistra", -DX * 520, 0.35, 1.0], ["vetro_porta_post destra", DX * 520, 0.35, 1.0], ["vetro_porta_post sinistra", -DX * 520, 0.35, 1.0],
		["maniglia_porta ant destra", DX * 520, 0.35, 1.0], ["maniglia_porta ant sinistra", -DX * 520, 0.35, 1.0], ["maniglia_porta post destra", DX * 520, 0.35, 1.0], ["maniglia_porta post sinistra", -DX * 520, 0.35, 1.0],
		["cablaggio_porta_ant destra fili", DX * 520, 0.35, 1.0], ["cablaggio_porta_ant destra spina", DX * 520, 0.35, 1.0], ["cablaggio_porta_ant sinistra fili", -DX * 520, 0.35, 1.0], ["cablaggio_porta_ant sinistra spina", -DX * 520, 0.35, 1.0], ["cablaggio_porta_post destra fili", DX * 520, 0.35, 1.0], ["cablaggio_porta_post destra spina", DX * 520, 0.35, 1.0], ["cablaggio_porta_post sinistra fili", -DX * 520, 0.35, 1.0], ["cablaggio_porta_post sinistra spina", -DX * 520, 0.35, 1.0]],
	"cerniere_tolte": [["vite_cerniera_porta scocca", "vite", 0.0, 0.4], ["cerniera_porta ant destra", DX * 200, 0.4, 1.0], ["cerniera_porta ant sinistra", -DX * 200, 0.4, 1.0], ["cerniera_porta post destra", DX * 200, 0.4, 1.0], ["cerniera_porta post sinistra", -DX * 200, 0.4, 1.0]],
	"paraurti_tolto": [["vite_paraurti_post", "vite", 0.0, 0.4], ["paraurti_post", DIETRO * 420, 0.4, 1.0]],
	"griglia_tolta": [["griglia_parabrezza", SU * 220, 0.0, 1.0]],
	# Portellone aperto: fuori e' diventato in alto, dentro in basso.
	"molle_tolte": [["molla_gas_portellone destra", Vector3(60, -160, -60), 0.0, 1.0], ["molla_gas_portellone sinistra", Vector3(60, 160, -60), 0.0, 1.0]],
	"braccio_tolto": [["dado_tergilunotto", "dado", 0.0, 0.4], ["braccio_tergilunotto", SU * 200, 0.4, 1.0]],
	"motorino_tolto": [["vite_tergilunotto", "vite", 0.0, 0.4], ["motorino_tergilunotto", -SU * 220, 0.4, 1.0]],
	"pannello_tolto": [["vite_pannello_portellone", "vite", 0.0, 0.3], ["bottone_portellone", -SU * 200, 0.2, 1.0], ["pannello_portellone", -SU * 330, 0.5, 1.0]],
	"terzo_stop_tolto": [["vite_terzo_stop", "vite", 0.0, 0.35], ["lampada_w5w", -SU * 260 + DIETRO * 60, 0.35, 1.0], ["terzo_stop", -SU * 200, 0.35, 1.0]],
	"ugello_tolto": [["ugello_lavalunotto", DIETRO * 130, 0.0, 1.0]],
	"scontrino_portellone_tolto": [["vite_scontrino_portellone", "vite", 0.0, 0.4], ["scontrino_portellone", SU * 130, 0.4, 1.0]],
	"tamponi_tolti": [["tampone_portellone", DIETRO * 110, 0.0, 1.0]],
	"luci_targa_tolte": [["luce_targa", DIETRO * 150, 0.0, 1.0], ["lampada_c5w", DIETRO * 200, 0.0, 1.0]],
	"maniglia_tolta": [["targa_post", SU * 260, 0.0, 1.0], ["vite_maniglia_portellone", "vite", 0.0, 0.5], ["maniglia_portellone", SU * 200, 0.5, 1.0]],
	"portellone_tolto": [["dado_portellone", "dado", 0.0, 0.3], ["portellone", DIETRO * 650, 0.3, 1.0], ["lunotto", DIETRO * 650, 0.3, 1.0], ["tubo_lavalunotto portellone", DIETRO * 650, 0.3, 1.0], ["cablaggio_portellone fili", DIETRO * 650, 0.3, 1.0], ["cablaggio_portellone spina", DIETRO * 650, 0.3, 1.0], ["perno_molla_gas portellone", DIETRO * 650, 0.3, 1.0]],
	"cerniere_portellone_tolte": [["vite_cerniera_portellone", "vite", 0.0, 0.4], ["cerniera_portellone", DIETRO * 170, 0.4, 1.0]],
	"guarnizione_tolta": [["guarnizione_portellone", DIETRO * 380, 0.0, 1.0]],
	"serratura_tolta": [["vite_serratura_portellone", "vite", 0.0, 0.4], ["serratura_portellone", -SU * 200, 0.4, 1.0]],
}
const PASSI := [
	["Apri le porte", "porte_aperte", 1.0, "Sessanta gradi. Alza ogni porta con la mano: se scende e poi sale, il perno della cerniera è consumato. Guarda la forchetta nella serratura: si è girata da sola, lasciando la barra dello scontrino."],
	["Guarda dentro le porte", "dentro", 1.0, "La lamiera diventa trasparente. Davanti il motorino, dietro la manovella; in fondo a ogni porta la serratura, con l'asta che sale alla maniglia di fuori e il cavo che va a quella di dentro."],
	["Abbassa i vetri", "vetri_giu", 1.0, "Il motorino avvolge il cavetto da una parte e lo svolge dall'altra: il corsoio scende e porta giù il vetro. Il vetro è un arco e gira su se stesso: per questo entra in una porta spessa 5 centimetri."],
	["Alza i vetri", "vetri_giu", 0.0, "Se si inclina o rallenta, prima pulisci le guide di gomma: di solito non è il motorino. Se il motorino gira e il vetro no, è il corsoio."],
	["Richiudi la lamiera", "dentro", 0.0, "Tutto muto? Allora è elettrico: vista 'Schema', tavola 'Alzacristalli'. Il punto debole sono i fili nel soffietto, accanto alla cerniera."],
	["Apri il portellone", "portellone_aperto", 1.0, "La maniglia dà solo un segnale: apre il motorino N57. Poi spingono le due molle a gas, 280 N l'una. Guarda gli steli: devono essere asciutti."],
	["Aziona il tergilunotto", "tergilunotto", 1.0, "Il portellone resta su da solo? Allora le molle sono buone. Il motorino gira sempre nello stesso verso, è il riduttore che fa andare e tornare il braccio."],
	["Fermalo", "tergilunotto", 0.0, "Un contatto dentro il motorino dice quando la spazzola è in basso: solo lì si ferma. Se si ferma a caso, è quel contatto."],
	["Togli il pannello del portellone", "pannello_tolto", 1.0, "Prima le due viti, POI i bottoni a pressione: leva di plastica vicino al bottone, mai in mezzo. D'inverno la plastica si spacca. Qualche bottone si rompe: tienine di scorta."],
	["Togli il terzo stop", "terzo_stop_tolto", 1.0, "Sta dietro il vetro, in alto. Dal libretto: due viti, il connettore, una molletta, e la lampada W5W si sfila tirando. Ha un'uscita sua nel body computer: per questo può spegnersi da solo."],
	["Togli l'ugello del lavalunotto", "ugello_tolto", 1.0, "Si arriva da dentro, dal posto del terzo stop: stringi le due alette, viene fuori, poi sfila il tubo. Se è otturato, spillo sottile dal foro verso dentro."],
	["Togli le luci targa", "luci_targa_tolte", 1.0, "Un cacciavite piatto di lato, viene fuori verso di te. Lampada a siluro C5W tra due contattini: se sono verdi si puliscono, la lampada nuova da sola non basta."],
	["Togli il maniglione", "maniglia_tolta", 1.0, "Via la targa, poi due viti M6 da dentro e la spina del pulsante. Il pulsante di apertura è lì sotto: si apre solo a portellone sbloccato."],
	["Sgancia le molle a gas", "molle_tolte", 1.0, "Il portellone lo regge un ALTRO, non un bastone. Col cacciavite allarga i fermagli senza toglierli, poi tira le testine dalle sfere. PERICOLO: sono in pressione, mai aprirle."],
	["Togli il braccio", "braccio_tolto", 1.0, "Prima un pezzo di nastro sul vetro dove riposa la spazzola. Alza il cappuccio, dado M8, poi muovilo di lato finché esce dal millerighe."],
	["Togli il motorino", "motorino_tolto", 1.0, "Pannello già via. Spina N16, tre viti M6. L'albero esce dal suo gommino: guardalo, è da lì che entra l'acqua."],
	["Togli la serratura", "serratura_tolta", 1.0, "Due spine: due fili al motorino, tre ai contatti. Tre viti M6 e viene in avanti."],
	["Togli il portellone", "portellone_tolto", 1.0, "Batteria staccata, fili sfilati dal soffietto. In DUE. Segna il contorno delle cerniere sulla lamiera, poi due dadi M6 per lato: le asole servono a registrarlo, senza segni ricominci da zero."],
	["Togli le cerniere del portellone", "cerniere_portellone_tolte", 1.0, "Due M8 per lato, da sotto il tetto: prima va abbassato il cielo in fondo. Muovile con le dita: se il perno balla, il portellone pende."],
	["Svita i tamponi", "tamponi_tolti", 1.0, "Due gommini negli angoli in basso, si svitano a mano. Conta i giri: sono la registrazione del portellone chiuso."],
	["Togli lo scontrino del portellone", "scontrino_portellone_tolto", 1.0, "Prima un segno di pennarello attorno: le asole servono a registrarlo. Due viti M6. Se la barra ha un gradino consumato, il portellone sbatte e si cambia."],
	["Sfila la guarnizione", "guarnizione_tolta", 1.0, "Un anello solo, a incastro. Guarda la lamiera sotto: è qui che la ruggine comincia senza farsi vedere."],
	["Apri lo sportello", "sportello_aperto", 1.0, "Solo a destra. Dietro: tappo, bocca e uno scolo che deve restare libero."],
	["Togli il coperchio del parabrezza", "griglia_tolta", 1.0, "Prima i bracci dei tergicristalli. Sotto: foglie, scarichi dell'acqua e il motorino del tergi."],
	["Togli i pannelli", "pannelli_tolti", 1.0, "BATTERIA STACCATA. Prima maniglia interna e, dietro, la manovella: sotto ci sono le viti. Poi le clip con una leva di plastica. Dietro c'è un telo incollato: taglialo piano, il manuale lo vuole nuovo."],
	["Togli gli altoparlanti", "altoparlanti_tolti", 1.0, "Uno per porta: tre viti, la spina, il fermaglio del filo. Poi guarda il cono: bagnato vuol dire telo rotto. Dal foro ora si arriva al tirante della porta."],
	["Sfila i vetri", "vetri_tolti", 1.0, "Il raschiavetro di fuori, poi si libera il vetro dal corsoio e si sfila in alto, inclinandolo. Il manuale lo fa PRIMA di togliere l'alzacristallo. Guanti: i bordi tagliano."],
	["Togli gli alzacristalli", "alzacristalli_tolti", 1.0, "Spina N60 a sinistra, N61 a destra. Due dadi alla guida e due al motorino, poi tutto il meccanismo esce dal foro della porta. Non azionarlo fuori dall'auto: il cavetto si accavalla."],
	["Togli le serrature", "serrature_tolte", 1.0, "Sgancia l'asta della maniglia e quella del cilindretto, stacca la spina: N50 e N51 davanti, N55 e N56 dietro. Tre viti sul bordo della porta. Esce dal foro grande col suo cavo."],
	["Togli i cilindretti", "cilindretti_tolti", 1.0, "Solo davanti. Chiave INFILATA, altrimenti cadono le lamelle. Da dentro la porta togli la molletta, poi gira la chiave e il cilindretto viene fuori."],
	["Togli i tiranti", "tiranti_tolti", 1.0, "Reggi la porta: adesso niente la ferma e il parafango è vicino. Due M6 sul bordo della porta, una M8 sul montante. Il tirante rientra nella porta ed esce dal foro dell'altoparlante."],
	["Togli gli specchi", "specchi_tolti", 1.0, "Da dentro, sotto il triangolino di plastica. Reggili da fuori mentre sviti."],
	["Togli le porte", "porte_tolte", 1.0, "Batteria staccata e dieci minuti di attesa. In DUE: una vite per cerniera, poi si solleva. Attento ai fili."],
	["Sfila le guarnizioni", "guarnizioni_porta_tolte", 1.0, "Prima la soglia di plastica, nella vista 'Interni'. Poi si tira via a mano, dal basso. Guarda il bordo di lamiera sotto: se è storto la gomma nuova non tiene."],
	["Togli gli scontrini", "scontrini_tolti", 1.0, "Prima segna il contorno. Due M8. Sotto possono esserci spessori: contali, vanno rimessi."],
	["Togli le cerniere", "cerniere_tolte", 1.0, "Due M8 per cerniera. Prima segna il contorno col pennarello: è la registrazione della porta."],
	["Togli il paraurti dietro", "paraurti_tolto", 1.0, "Tre viti per lato: sotto, di lato, sopra. Quella di lato si prende dal vano ruota."],
	["Rimetti il paraurti dietro", "paraurti_tolto", 0.0, "Tutte a mano, controlla la luce coi fanali, poi stringi. Il manuale non dà la coppia: poca."],
	["Rimetti le cerniere", "cerniere_tolte", 0.0, "Sui segni. M8 a 32 Nm sulla scocca, dal manuale Fiat."],
	["Rimetti gli scontrini", "scontrini_tolti", 0.0, "Viti accostate, sui segni. Si registra a porta montata: chiudi piano, guarda se entra dritto, poi 24 Nm, dal manuale Fiat."],
	["Infila le guarnizioni", "guarnizioni_porta_tolte", 0.0, "Dall'angolo in ALTO: il segno sulla gomma va al centro dell'angolo. Poi a colpi di mano tutto intorno, senza tirarla. Per ultima la soglia."],
	["Rimetti le porte", "porte_tolte", 0.0, "In due. Chiudi piano e guarda la luce tutto intorno prima di stringere. Si regola qui, mai piegando la porta."],
	["Rimetti gli specchi", "specchi_tolti", 0.0, "Guarnizione al suo posto, altrimenti fischia."],
	["Rimetti i tiranti", "tiranti_tolti", 0.0, "Un velo di grasso sul braccio. M8 al montante 25 Nm, M6 alla porta 12 Nm, dal manuale Fiat. Prova: a metà la porta deve restare ferma."],
	["Rimetti i cilindretti", "cilindretti_tolti", 0.0, "Chiave dentro, in sede, molletta. Aggancia l'asta alla serratura e prova la chiave a porta APERTA, nei due versi."],
	["Rimetti le serrature", "serrature_tolte", 0.0, "Asta e cavo agganciati, spina a fondo. Prova a porta APERTA: chiudi la forchetta con un cacciavite, tira le due maniglie. Se chiudi la porta con la forchetta girata resti fuori."],
	["Rimetti gli alzacristalli", "alzacristalli_tolti", 0.0, "I quattro dadi solo accostati: si stringono dopo aver fatto salire e scendere il vetro, così la guida si allinea."],
	["Infila i vetri", "vetri_tolti", 0.0, "Dall'alto, nelle guide di gomma, fino al corsoio. Prova la corsa intera prima di chiudere."],
	["Rimetti gli altoparlanti", "altoparlanti_tolti", 0.0, "Orecchio con una vite sola in alto. Filo nel suo fermaglio, lontano dal vetro. Prova la radio PRIMA di chiudere: uno alla volta."],
	["Rimetti i pannelli", "pannelli_tolti", 0.0, "Telo nuovo e ben incollato, prova vetro e serratura, poi clip e per ultime le viti."],
	["Rimetti il coperchio", "griglia_tolta", 0.0, "Pulisci gli scarichi e versa un bicchiere d'acqua: deve uscire sotto l'auto, non sui tappeti."],
	["Chiudi lo sportello", "sportello_aperto", 0.0, "Il tappo prima, fino allo scatto."],
	["Infila la guarnizione", "guarnizione_tolta", 0.0, "Il riferimento va davanti allo scontrino: si comincia da lì, a colpi di mano, SENZA tirarla. Tirata, si ritira e lascia un buco."],
	["Rimetti le cerniere del portellone", "cerniere_portellone_tolte", 0.0, "Due M8 per lato a 30 Nm, dal manuale Fiat. Un velo di grasso sul perno, poi su il cielo."],
	["Rimetti il portellone", "portellone_tolto", 0.0, "In due, sui segni. Dadi M6 accostati, poi 8 Nm. Per registrarlo: smonta prima tamponi e scontrino, chiudi piano, pareggia la luce, stringi, e lo scontrino per ultimo."],
	["Riavvita i tamponi", "tamponi_tolti", 0.0, "Gli stessi giri contati prima. Il portellone chiuso deve appena schiacciarli: se balla svitali, se fatica a chiudere avvitali."],
	["Rimetti lo scontrino del portellone", "scontrino_portellone_tolto", 0.0, "Sul segno, viti a 8 Nm. Chiudi piano e guarda la luce ai due lati: se non è uguale allenta, sposta di un millimetro, riprova."],
	["Rimetti la serratura", "serratura_tolta", 0.0, "Prova a portellone APERTO: chiudi la forchetta con un cacciavite e chiudi il contatto del pulsante. Se non scatta e chiudi lo stesso, poi si apre solo da dentro."],
	["Rimetti il motorino", "motorino_tolto", 0.0, "Gommino pulito, un velo di grasso sull'albero. PRIMA del braccio fallo andare e fermare: così l'albero è nella posizione di riposo."],
	["Rimetti il braccio", "braccio_tolto", 0.0, "Spazzola sul nastro, dado a mano, poi stretto. Bagna il vetro e prova: non deve battere sul bordo."],
	["Riaggancia le molle", "molle_tolte", 0.0, "Cilindro in alto, stelo in basso. Grasso sulle sfere, premi finché scatta, fermagli chiusi. Solo adesso l'altro può lasciare il portellone."],
	["Rimetti il maniglione", "maniglia_tolta", 0.0, "Prima la spina, poi le due M6: poca forza, tirano nella plastica. Prova il pulsante prima di andare avanti."],
	["Rimetti le luci targa", "luci_targa_tolte", 0.0, "Contattini puliti e stretti, un velo di vaselina. Accendi le posizioni: devono andare tutte e due, senza avaria luci sul quadro."],
	["Rimetti l'ugello", "ugello_tolto", 0.0, "Tubo ben infilato, poi l'ugello fino allo scatto. Spruzza PRIMA di chiudere il terzo stop: il getto deve cadere in alto sul vetro, e dentro restare asciutto."],
	["Rimetti il terzo stop", "terzo_stop_tolto", 0.0, "Fai premere il freno a un altro, o guarda il riflesso in un muro."],
	["Rimetti il pannello del portellone", "pannello_tolto", 0.0, "Prova TUTTO prima: serratura, tergi, targa, stop. Poi bottoni a fondo con un colpo di mano e per ultime le due viti."],
	["Chiudi il portellone", "portellone_aperto", 0.0, "Luce uguale ai due lati e filo coi fanali. Se batte sulle buche: due viti M6 allo scontrino, 8 Nm, e lo sposti nelle sue asole."],
	["Chiudi le porte", "porte_aperte", 0.0, "Il rumore deve essere uno solo. Se senti due colpi, lo scontrino non è registrato."],
]
const FIANCO := [Vector3(-0.5, -0.3, 1.2), 3.6, Vector2(0.45, 0.22)]
const RETRO := [Vector3(-0.6, -0.68, 2.5), 3.6, Vector2(-0.95, 0.28)]
const SGUARDI := {
	"dentro": [Vector3(-0.5, 0.2, 1.0), 2.6, Vector2(0.75, 0.2)], "vetri_tolti": [Vector3(-0.6, -0.4, 1.2), 4.2, Vector2(0.4, 0.4)], "alzacristalli_tolti": [Vector3(-0.6, -0.4, 1.2), 4.0, Vector2(0.4, 0.35)], "serrature_tolte": [Vector3(-0.5, -0.4, 1.2), 4.0, Vector2(0.4, 0.3)],
	"cilindretti_tolti": [Vector3(-0.72, 0.12, 1.15), 1.5, Vector2(0.75, 0.2)], "tiranti_tolti": [Vector3(-0.3, 0.05, 0.55), 1.3, Vector2(-0.35, 0.3)], "guarnizioni_porta_tolte": [Vector3(-0.6, -0.1, 1.2), 3.8, Vector2(0.6, 0.25)],
	"scontrini_tolti": [Vector3(-0.37, -0.05, 1.3), 0.9, Vector2(0.55, 0.25)],
	"porte_aperte": [Vector3(-0.5, -0.68, 1.2), 4.8, Vector2(1.9, 0.5)], "vetri_giu": [Vector3(-0.5, 0.2, 1.0), 2.6, Vector2(0.75, 0.2)],
	"portellone_aperto": RETRO, "sportello_aperto": [Vector3(-0.62, 0.05, 2.1), 1.4, Vector2(0.35, 0.2)],
	"tergilunotto": [Vector3(-1.25, -0.6, 3.2), 1.5, Vector2(-1.1, 0.75)], "molle_tolte": [Vector3(-0.95, -0.68, 2.7), 2.7, Vector2(-1.0, 0.12)],
	"braccio_tolto": [Vector3(-1.25, -0.6, 3.2), 1.5, Vector2(-1.1, 0.75)], "motorino_tolto": [Vector3(-1.2, -0.68, 3.1), 1.4, Vector2(-1.35, -0.3)], "serratura_tolta": [Vector3(-1.2, -0.68, 3.25), 1.2, Vector2(-1.35, -0.3)],
	"pannello_tolto": [Vector3(-1.2, -0.68, 3.0), 2.6, Vector2(-1.15, -0.25)], "terzo_stop_tolto": [Vector3(-1.25, -0.68, 2.75), 1.0, Vector2(-1.35, -0.4)], "ugello_tolto": [Vector3(-1.45, -0.68, 2.95), 0.9, Vector2(-1.2, 0.7)], "tamponi_tolti": [Vector3(-0.64, -0.68, 2.72), 2.0, Vector2(-1.2, 0.25)], "luci_targa_tolte": [Vector3(-1.4, -0.68, 3.3), 1.2, Vector2(-1.2, 0.6)], "maniglia_tolta": [Vector3(-1.4, -0.68, 3.2), 1.6, Vector2(-1.2, 0.6)],
	"scontrino_portellone_tolto": [Vector3(-0.35, -0.68, 2.78), 0.8, Vector2(-1.1, 0.5)],
	"portellone_tolto": [Vector3(-1.1, -0.68, 3.0), 3.6, Vector2(-1.0, 0.3)], "cerniere_portellone_tolte": [Vector3(-1.2, -0.45, 2.7), 0.9, Vector2(-0.9, 0.3)], "guarnizione_tolta": [Vector3(-0.8, -0.68, 2.7), 2.8, Vector2(-1.0, 0.2)],
	"griglia_tolta": [Vector3(-0.8, -0.68, 0.2), 2.2, Vector2(1.9, 0.5)],
	"altoparlanti_tolti": [Vector3(-0.3, 0.25, 0.8), 2.2, Vector2(-0.75, 0.25)], "pannelli_tolti": [Vector3(-0.6, -0.4, 1.2), 4.2, Vector2(0.4, 0.4)], "specchi_tolti": FIANCO, "porte_tolte": [Vector3(-0.5, -0.4, 1.2), 4.4, Vector2(0.5, 0.35)],
	"cerniere_tolte": [Vector3(-0.35, 0.0, 0.7), 1.7, Vector2(-0.5, 0.2)], "paraurti_tolto": RETRO,
}

## Pezzi che si muovono col portellone.
const COL_PORTELLONE := ["portellone", "lunotto", "serratura_portellone", "vite_serratura_portellone", "motorino_tergilunotto", "vite_tergilunotto", "braccio_tergilunotto", "dado_tergilunotto", "cablaggio_portellone", "perno_molla_gas portellone",
	"pannello_portellone", "vite_pannello_portellone", "bottone_portellone", "maniglia_portellone", "vite_maniglia_portellone", "targa_post", "luce_targa", "lampada_c5w destra", "lampada_c5w sinistra", "terzo_stop", "vite_terzo_stop", "ugello_lavalunotto", "tubo_lavalunotto portellone", "lampada_w5w vetro", "dado_portellone"]

var centro := Vector3(-0.5, -0.68, 1.1)
var _soffietti: Array[Dictionary] = []
## 1 = lamiere e pannelli delle porte in trasparenza.
var dentro := 0.0:
	set(v):
		dentro = v
		vela(["porta_ant", "porta_post", "pannello_porta"], v)
var porte_aperte := 0.0:
	set(v):
		porte_aperte = v
		_posa()
var vetri_giu := 0.0:
	set(v):
		vetri_giu = v
		_posa()
var portellone_aperto := 0.0:
	set(v):
		portellone_aperto = v
		_posa()
## 0 = spazzola a riposo, 1 = in cima alla corsa.
var tergilunotto := 0.0:
	set(v):
		tergilunotto = v
		_posa()


func file() -> String:
	return "porte"


func mosse() -> Dictionary:
	return MOSSE


func attorno() -> Dictionary:
	return ATTORNO


func con_ruote() -> bool:
	return true


## [porta, lato] a cui e' attaccato un pezzo; vuoto per gli altri.
static func porta_di(nome: String) -> Array:
	var lato := "sinistra" if "sinistr" in nome else "destra"
	if nome.begins_with("vite_cerniera_porta scocca") or (nome.begins_with("cerniera_porta") and nome.ends_with("fissa")):
		return []
	if nome.begins_with("scontrino_porta") or nome.begins_with("vite_scontrino") or nome.begins_with("guarnizione_porta") or (nome.begins_with("tirante_porta") and not nome.ends_with("guida")) or (nome.begins_with("cablaggio_porta") and nome.ends_with("innesto")):
		return []
	if nome.begins_with("specchio_est") or nome.begins_with("cilindretto_porta"):
		return ["ant", lato]
	if nome.begins_with("manovella_vetro"):
		return ["post", lato]
	for p in ["ant", "post"]:
		for inizio in ["porta_%s", "tirante_porta %s", "vite_portellone tirante %s", "vetro_porta_%s", "pannello_porta_%s", "maniglia_porta %s", "cerniera_porta %s", "vite_cerniera_porta porta %s", "serratura_porta %s", "vite_serratura_porta %s", "maniglia_interna %s", "alzacristallo_%s", "altoparlante %s", "vite_altoparlante %s", "dado_alzacristallo %s", "cablaggio_porta_%s"]:
			if nome.begins_with(inizio % p):
				return [p, lato]
	return []


## Gradi della forchetta: segue la barra dello scontrino mentre la porta si allontana, poi resta aperta.
func giro_forchetta(quale: String) -> float:
	var via: float = moti.braccio_serratura[quale] * sin(deg_to_rad(moti.apertura_porta * porte_aperte))
	return minf(moti.giro_forchetta, rad_to_deg(atan2(via, moti.barra[0] - moti.perno_forchetta[0])))


## Il braccio gira sul perno del montante e punta sempre alla bocca nella porta.
func moto_tirante(nome: String) -> Transform3D:
	var sinistra := "sinistra" in nome
	var dz: Vector3 = DIETRO * (float(moti.tirante.dz) if " post " in nome else 0.0)
	var p: Vector3 = _v(moti.tirante.perno) + dz
	var b: Vector3 = _v(moti.tirante.bocca) + dz
	if sinistra:
		p.y = 2.0 * moti.mezzeria - p.y
		b.y = 2.0 * moti.mezzeria - b.y
	var v: Vector3 = moto(nome.replace("braccio", "guida")) * b - p
	var g := Basis(Vector3.RIGHT, -atan2(v.y, v.z))
	return Transform3D(g, p - g * p)


func moto(nome: String) -> Transform3D:
	if nome.begins_with("tirante_porta") and nome.ends_with("braccio"):
		return moto_tirante(nome)
	var p := porta_di(nome)
	if p:
		var sinistra: bool = p[1] == "sinistra"
		var s := -1.0 if sinistra else 1.0
		var t := giro(moti["cerniera_" + p[0]], Vector3.RIGHT, -s * moti.apertura_porta * porte_aperte, sinistra)
		if nome.begins_with("serratura_porta") and nome.ends_with("forchetta"):
			t = t * giro(moti.perno_forchetta, DIETRO, -s * giro_forchetta(p[0]), sinistra)
		if nome.begins_with("manovella_vetro"):
			t = t * giro(moti.perno_manovella, DX, s * 360.0 * moti.giri_manovella * vetri_giu, sinistra)
		if nome.begins_with("vetro_porta") or (nome.begins_with("alzacristallo") and nome.ends_with("corsoio")):
			t = t * giro(moti.perno_vetro, DIETRO, -s * moti.corsa_vetro * vetri_giu, sinistra)
		return t
	if nome.begins_with("molla_gas_portellone"):
		return moto_molla(nome)
	if (not nome.ends_with("innesto") and COL_PORTELLONE.any(func(n: String) -> bool: return nome.begins_with(n))) or (nome.begins_with("cerniera_portellone") and nome.ends_with("mobile")):
		var t := giro_portellone()
		if nome == "serratura_portellone forchetta":
			t = t * giro(moti.forchetta_portellone.perno, Vector3.RIGHT, giro_forchetta_portellone())
		if nome.begins_with("braccio_tergilunotto"):
			t = t * spazzolata(nome)
		return t
	return Transform3D()


func giro_portellone() -> Transform3D:
	return giro(moti.perno_portellone, DX, -moti.apertura_portellone * portellone_aperto)


## Gradi della forchetta: segue la barra dello scontrino finche' il portellone si allontana di poco, poi resta aperta.
func giro_forchetta_portellone() -> float:
	var f: Dictionary = moti.forchetta_portellone
	var via: float = (giro_portellone() * _v(f.barra)).z - f.barra[2]
	return minf(f.giro, rad_to_deg(atan2(via, f.perno[1] - f.barra[1])))


## Centri delle due sfere di una molla a gas: portellone, scocca. mm.
func capi_molla(sinistra: bool) -> Array:
	var p := _v(moti.molla_gas.portellone)
	var s := _v(moti.molla_gas.scocca)
	if sinistra:
		p.y = 2.0 * moti.mezzeria - p.y
		s.y = 2.0 * moti.mezzeria - s.y
	return [p, giro_portellone() * p, s]


func _assi_molla(p: Vector3, s: Vector3) -> Basis:
	var z := (p - s).normalized()
	var x := (DX - z * z.y).normalized()
	return Basis(x, z.cross(x), z)


## Il cilindro segue la sfera sul portellone, lo stelo quella sulla scocca: restano allineati a ogni apertura.
func moto_molla(nome: String) -> Transform3D:
	var c := capi_molla("sinistra" in nome)
	var r := _assi_molla(c[1], c[2]) * _assi_molla(c[0], c[2]).transposed()
	return Transform3D(r, c[1] - r * c[0]) if nome.ends_with("cilindro") else Transform3D(r, c[2] - r * c[2])


## Il braccio gira attorno all'albero e intanto si alza sulla cerniera quanto basta a seguire il vetro.
func spazzolata(nome: String) -> Transform3D:
	var d: Dictionary = moti.tergilunotto
	var k: float = tergilunotto * (d.alzate.size() - 1)
	var i: int = mini(int(k), d.alzate.size() - 2)
	var t := giro(d.perno, _v(d.asse).normalized(), d.giro * tergilunotto)
	if nome.ends_with("attacco"):
		return t
	return t * giro(d.cerniera, _v(d.su).normalized(), -lerpf(d.alzate[i], d.alzate[i + 1], k - i))


func monta(usato: bool) -> void:
	var gomma := StandardMaterial3D.new()
	gomma.albedo_color = Color(0.05, 0.05, 0.055)
	gomma.roughness = 0.9
	gomma.cull_mode = BaseMaterial3D.CULL_DISABLED
	for porta in ["ant", "post"]:
		for lato in ["destra", "sinistra"]:
			var n := MeshInstance3D.new()
			n.name = "soffietto %s %s" % [porta, lato]
			n.material_override = gomma
			add_child(n)
			_soffietti.append({"nodo": n, "porta": porta, "sinistra": lato == "sinistra"})
	var dietro := MeshInstance3D.new()
	dietro.name = "soffietto portellone"
	dietro.material_override = gomma
	add_child(dietro)
	_soffietti.append({"nodo": dietro, "porta": "portellone", "sinistra": false})
	var acqua := MeshInstance3D.new()  # a destra passa il tubo del lavalunotto
	acqua.name = "soffietto lavalunotto"
	acqua.material_override = gomma
	add_child(acqua)
	_soffietti.append({"nodo": acqua, "porta": "lavalunotto", "sinistra": false})
	super(usato)


## Dopo LibreriaMateriali.vesti: i soffietti, disegnati qui, prendono la gomma degli innesti.
func rivestito() -> void:
	for v in voci:
		if v.id == "cablaggio_porta_ant" and v.materiale == "innesto":
			for s in _soffietti:
				s.nodo.material_override = Montaggio.mesh_di(v.nodo)[0].get_surface_override_material(0)
			return


func _posa() -> void:
	super()
	if not moti.has("passacavo"):
		return
	for s in _soffietti:
		s.nodo.visible = _stato_passi.get("portellone_tolto" if s.porta in ["portellone", "lavalunotto"] else "porte_tolte", 0.0) == 0.0
		s.nodo.mesh = _soffietto(capi_soffietto(s.porta, s.sinistra))


## Dove il soffietto dei fili si attacca al montante e alla porta, adesso, e i due versi in cui esce. mm.
func capi_soffietto(porta: String, sinistra: bool) -> Array:
	if porta in ["portellone", "lavalunotto"]:
		var g := giro_portellone()
		var dove: Array = moti.passacavo_portellone if porta == "portellone" else moti.passatubo_portellone
		return [_v(dove[0]), DIETRO, g * _v(dove[1]), g.basis * DIETRO]
	var a := _v(moti.passacavo[porta][0])
	var b := _v(moti.passacavo[porta][1])
	var via := DIETRO if porta == "ant" else (DIETRO + DX).normalized()
	if sinistra:
		var m := 2.0 * Punti.numero("mezzeria")
		a.y = m - a.y
		b.y = m - b.y
		via.y = -via.y
	var t := moto("porta_%s %s" % [porta, "sinistra" if sinistra else "destra"])
	return [a, via, t * b, t.basis * DIETRO]


## Tubo di gomma a pieghe tra i due capi: si allunga e si piega con la porta.
func _soffietto(c: Array) -> ArrayMesh:
	const GIRI := 28
	const LATI := 16
	var lungo: float = (c[0] as Vector3).distance_to(c[2])
	var punti := []
	for i in GIRI + 1:
		punti.append((c[0] as Vector3).bezier_interpolate(c[0] + c[1] * lungo * 0.4, c[2] - c[3] * lungo * 0.4, c[2], float(i) / GIRI))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var x := (c[1] as Vector3).cross(SU).normalized()
	for i in GIRI + 1:
		var d: Vector3 = (punti[mini(i + 1, GIRI)] - punti[maxi(i - 1, 0)]).normalized()
		x = (x - d * x.dot(d)).normalized()
		var y := d.cross(x)
		var r := 9.0 if i % 4 < 2 else 7.4
		for k in LATI:
			var a := TAU * k / LATI
			st.add_vertex((punti[i] + (x * cos(a) + y * sin(a)) * r) / 1000.0)
	for i in GIRI:
		for k in LATI:
			var p := i * LATI + k
			var q := i * LATI + (k + 1) % LATI
			for j in [p, q, p + LATI, q, q + LATI, p + LATI]:
				st.add_index(j)
	st.generate_normals()
	return st.commit()
