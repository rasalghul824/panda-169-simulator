class_name FrenoPosteriore
extends Retrotreno
## Ruota e freno dietro: disco pieno, pastiglie, pinza col motorino del freno di stazionamento, supporto.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Cunei alle ruote DAVANTI e cambio in P: il freno di stazionamento lavora proprio qui dietro, e tra poco va aperto. Mezzo giro per bullone, in diagonale. Poi si alza, cavalletti sotto."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17, per ultimo uno in alto."],
	["Togli la ruota", "ruota_tolta", 1.0, "Due mani, schiena dritta. Se è incollata, mazzuolo sulla gomma, mai sul cerchio."],
	["Modo officina", "modo_officina", 1.0, "Con lo strumento di diagnosi: il motorino tira indietro la madrevite e libera il pistoncino. LONTANO LE DITA: si muove da solo. Lo strumento nel gioco non c'è ancora (passo 22): qui vedi solo che cosa succede dentro."],
	["Svita la pinza", "viti_pinza_tolte", 1.0, "Quadro spento, poi stacca la spina del motorino (il cavo qui non c'è ancora). Due viti dal lato interno: tieni fermo il perno con la chiave da 15."],
	["Togli la pinza", "pinza_tolta", 1.0, "Sfilala all'indietro e appendila al gancio: non deve pendere dal tubo né dal cavo. Da ora non premere il pedale e non toccare il tasto del freno di stazionamento."],
	["Pistoncino indietro", "pistoncino_dentro", 1.0, "Sporge di %s mm. Rientra spingendo piano, SOLO in modo officina. Se non va, fermati: a forza si rompe la vite dentro. Guarda la vaschetta."],
	["Togli le pastiglie", "pastiglie_tolte", 1.0, "Dietro sono uguali, dentro e fuori, e senza spia. Se le ali non scorrono nel supporto, la ruggine le stringe: è il freno che resta tirato."],
	["Sfila i perni", "perni_tolti", 1.0, "Escono a mano, girando. Se uno è duro, è lui che consuma una pastiglia sola."],
	["Svita il supporto", "viti_supporto_tolte", 1.0, "Due viti grosse dal lato interno. Leva lunga."],
	["Togli il supporto", "supporto_tolto", 1.0, "Esce all'indietro. Togli le quattro mollette e guarda la ruggine che c'è sotto."],
	["Svita il disco", "vite_disco_tolta", 1.0, "Una vite Torx. Pulisci l'impronta prima di infilare l'inserto."],
	["Togli il disco", "disco_tolto", 1.0, "Pieno, quattro chili. Se è incollato, mazzuolo di gomma sulla campana, girando."],
	["Rimetti il disco", "disco_tolto", 0.0, "Faccia del mozzo spazzolata fino al metallo. Disco nuovo: togli l'olio col pulitore freni."],
	["Avvita il disco", "vite_disco_tolta", 0.0, "Poca coppia: serve solo a tenerlo fermo finché monti la ruota."],
	["Rimetti il supporto", "supporto_tolto", 0.0, "Sedi pulite fino al metallo e mollette nuove."],
	["Avvita il supporto", "viti_supporto_tolte", 0.0, "Imboccale a mano, poi dinamometrica. Coppia della casa non trovata: è un pezzo di sicurezza."],
	["Rimetti i perni", "perni_tolti", 0.0, "Puliti, con grasso per freni sul gambo. La cuffia deve entrare nella sua gola."],
	["Rimetti le pastiglie", "pastiglie_tolte", 0.0, "L'attrito verso il disco. Devono scorrere nelle guide spingendole col dito."],
	["Rimetti la pinza", "pinza_tolta", 0.0, "Staccala dal gancio e infilala sulle pastiglie. Tubo non girato, cavo lontano dal cerchio."],
	["Avvita la pinza", "viti_pinza_tolte", 0.0, "Viti nuove. Tieni fermo il perno. Poi riattacca la spina."],
	["Premi il pedale", "pistoncino_dentro", 0.0, "Più volte, finché diventa duro. PRIMA il pedale, poi il motorino: se parte lui a vuoto deve fare tutta la strada."],
	["Chiudi il modo officina", "modo_officina", 0.0, "Dallo strumento di diagnosi. Dita lontane: il motorino avanza e stringe da solo. Poi tira e rilascia il freno di stazionamento due o tre volte e guarda che la spia si spenga."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Freno di stazionamento aperto. Facce di disco e cerchio pulite e asciutte."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "Tutti a mano, SENZA olio né grasso. Poi accostali in diagonale: la coppia si dà a terra."],
	["Stringi a terra", "alzata", 0.0, "Abbassa l'auto. In diagonale, due giri: prima 80 Nm, poi 130. Poi prova: la ruota deve girare libera, e il freno di stazionamento tenere in salita."],
]
const DURATE := {"modo_officina": 4.0}
const SGUARDI := {
	"alzata": [Vector3(0.04, 0.02, 0.0), 1.55, Vector2(-0.6, 0.12)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(-0.4, 0.15)],
	"ruota_tolta": [Vector3(0.0, 0.12, 0.02), 1.75, Vector2(-0.85, 0.18)],
	"modo_officina": [Vector3(0.0, -0.04, 0.115), 0.34, Vector2(-1.4, 0.55)],
	"viti_pinza_tolte": [Vector3(0.0, -0.06, 0.13), 0.62, Vector2(-2.45, 0.25)],
	"pinza_tolta": [Vector3(-0.03, -0.06, 0.15), 1.0, Vector2(-0.95, 0.22)],
	"pistoncino_dentro 1": [Vector3(-0.02, -0.09, 0.19), 0.5, Vector2(-0.75, 0.15)],
	"pistoncino_dentro 0": [Vector3(0.0, -0.03, 0.12), 0.5, Vector2(-1.3, 0.55)],
	"pastiglie_tolte": [Vector3(0.0, 0.01, 0.11), 0.55, Vector2(-1.0, 0.3)],
	"perni_tolti": [Vector3(0.0, -0.05, 0.13), 0.6, Vector2(-2.2, 0.35)],
	"viti_supporto_tolte": [Vector3(0.0, -0.04, 0.08), 0.6, Vector2(-2.5, 0.2)],
	"supporto_tolto": [Vector3(0.0, 0.0, 0.12), 0.8, Vector2(-0.8, 0.25)],
	"vite_disco_tolta": [Vector3(0.0, 0.03, 0.0), 0.6, Vector2(-0.35, 0.2)],
	"disco_tolto": [Vector3(-0.02, 0.05, 0.04), 1.0, Vector2(-0.6, 0.22)],
}
