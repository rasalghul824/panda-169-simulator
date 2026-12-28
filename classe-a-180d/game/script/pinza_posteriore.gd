class_name PinzaPosteriore
extends Retrotreno
## Cambiare la pinza dietro, o il suo tubo: qui l'impianto dei freni si apre, e dopo si spurga.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Cunei alle ruote DAVANTI e cambio in P: il freno di stazionamento va aperto. Mezzo giro per bullone, in diagonale. Poi si alza, cavalletti sotto."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17, per ultimo uno in alto."],
	["Togli la ruota", "ruota_tolta", 1.0, "Due mani, schiena dritta. Occhiali e guanti da adesso: il liquido dei freni rovina occhi, pelle e vernice."],
	["Modo officina", "modo_officina", 1.0, "Con lo strumento di diagnosi, che nel gioco arriva al passo 22: qui vedi solo che cosa succede dentro. DITA LONTANE. Poi quadro spento e spina del motorino staccata. Se il motorino non risponde: vista 'Motorino freno'."],
	["Togli la vite forata", "vite_tubo_tolta", 1.0, "Finché la pinza è ancora avvitata e sta ferma. Vaschetta sotto. Due rondelle di rame: si buttano."],
	["Scosta il tubo", "tubo_scostato", 1.0, "In alto e tappato: così non gocciola e non entrano aria e sporco. Senza piegarlo stretto."],
	["Svita la pinza", "viti_pinza_tolte", 1.0, "Due viti dal lato interno: tieni fermo il perno con la chiave da 15."],
	["Togli la pinza", "pinza_staccata", 1.0, "All'indietro, col suo motorino. Tappa il foro: dentro c'è ancora liquido. Le pastiglie restano nel supporto."],
	["Svita il tubo rigido", "raccordo_tubo_svitato", 1.0, "Solo se cambi anche il tubo. Chiave per raccordi, tieni fermo il flessibile. Tappo subito sul tubo rigido."],
	["Togli il tubo", "tubo_tolto", 1.0, "Esce dalla sua staffa. Il sistema è aperto da tutte e due le parti: tappi."],
	["Rimetti il tubo", "tubo_tolto", 0.0, "Stessa lunghezza, stesso codice. Prima nella staffa, senza girarlo su se stesso."],
	["Avvita il tubo rigido", "raccordo_tubo_svitato", 0.0, "Tre giri con le dita, poi chiave per raccordi."],
	["Rimetti la pinza", "pinza_staccata", 0.0, "Lato giusto: lo spurgo sta in ALTO, o l'aria non esce più. Pistoncino e madrevite tutti indietro. Infilala sulle pastiglie."],
	["Avvita la pinza", "viti_pinza_tolte", 0.0, "Viti nuove. Tieni fermo il perno."],
	["Avvicina il tubo", "tubo_scostato", 0.0, "Togli il tappo all'ultimo momento. Facce della pinza e dell'occhiello pulite."],
	["Stringi la vite forata", "vite_tubo_tolta", 0.0, "Due rondelle NUOVE: una sotto la testa, una contro la pinza. Coppia della casa non trovata: cercala prima di farlo su un'auto vera."],
	["Chiudi il modo officina", "modo_officina", 0.0, "PRIMA lo spurgo e il pedale duro (passo 6: per ora si legge), poi la spina, poi lo strumento. Dita lontane: il motorino avanza e stringe da solo."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Facce di disco e cerchio pulite e asciutte."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "Tutti a mano, SENZA olio né grasso. Poi accostali in diagonale: la coppia si dà a terra."],
	["Stringi a terra", "alzata", 0.0, "Abbassa l'auto. Due giri in diagonale: 80 Nm, poi 130. L'auto non si muove finché il pedale non è alto e duro e non perde niente."],
]
const DURATE := {"modo_officina": 4.0}
const SGUARDI := {
	"alzata": [Vector3(0.04, 0.02, 0.0), 1.55, Vector2(-0.6, 0.12)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(-0.4, 0.15)],
	"ruota_tolta": [Vector3(0.0, 0.12, 0.02), 1.75, Vector2(-0.85, 0.18)],
	"modo_officina": [Vector3(0.0, -0.04, 0.115), 0.34, Vector2(-1.4, 0.55)],
	"viti_pinza_tolte": [Vector3(0.0, -0.06, 0.13), 0.62, Vector2(-2.45, 0.25)],
	"vite_tubo_tolta": [Vector3(0.0, -0.05, 0.15), 0.42, Vector2(-0.9, 0.35)],
	"tubo_scostato": [Vector3(-0.05, -0.08, 0.12), 0.7, Vector2(-1.5, 0.3)],
	"pinza_staccata": [Vector3(-0.02, -0.05, 0.18), 0.95, Vector2(-0.95, 0.22)],
	"raccordo_tubo_svitato": [Vector3(0.0, -0.15, 0.03), 0.45, Vector2(-2.3, 0.25)],
	"tubo_tolto": [Vector3(-0.05, -0.11, 0.1), 0.75, Vector2(-1.7, 0.25)],
}
