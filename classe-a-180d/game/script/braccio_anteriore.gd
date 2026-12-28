class_name BraccioAnteriore
extends Avantreno
## Bielletta, sfera e braccio: come si cambiano. La barra e il telaietto restano sull'auto.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Bulloni allentati a terra, poi si alza. Guarda il braccio: la ruota scende e lui la segue, la barra gira nei gommini. Cavalletti sotto la scocca, mai solo il cric."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17, per ultimo uno in alto."],
	["Togli la ruota", "ruota_tolta", 1.0, "Due mani, schiena dritta."],
	["Svita la bielletta", "dadi_bielletta_tolti", 1.0, "Due dadi, uno sull'ammortizzatore e uno sulla barra. Tieni fermo il perno con la brugola in punta. Alza tutte e due le ruote davanti: se una resta a terra la barra tira."],
	["Togli la bielletta", "bielletta_tolta", 1.0, "I due perni escono da parti opposte. Muovi le sferette con le dita: devono essere dure e senza scatti."],
	["Svita la sfera", "dado_sfera_tolto", 1.0, "Il dado sopra il montante. Lascialo per ultimo di qualche giro: trattiene il braccio quando il cono si sblocca."],
	["Stacca la sfera", "sfera_staccata", 1.0, "Estrattore tra braccio e montante. Mai il martello sull'alluminio. Quando scatta, spingi giù il braccio con la leva."],
	["Svita il braccio", "viti_braccio_tolte", 1.0, "Una vite lunga davanti e tre sotto la staffa dietro. Il dado della vite lunga è prigioniero nel telaietto. Tieni il braccio: pesa tre chili e mezzo."],
	["Togli il braccio", "braccio_tolto", 1.0, "Giù e poi verso di te. La staffa dietro viene con lui: su un braccio nuovo è già montata."],
	["Metti il braccio", "braccio_tolto", 0.0, "Il silent block davanti nella sua scatola, la staffa dietro contro il telaietto. Bracci sempre a coppie."],
	["Accosta il braccio", "viti_braccio_tolte", 0.0, "Viti NUOVE, solo accostate. La coppia si dà a terra: stretto adesso, il silent block resta torto e si strappa presto."],
	["Riattacca la sfera", "sfera_staccata", 0.0, "Cono e bussola asciutti e puliti, senza grasso."],
	["Avvita la sfera", "dado_sfera_tolto", 0.0, "Dado NUOVO. Se il perno gira, spingi il braccio in su. Coppia della casa non trovata: è un pezzo di sicurezza."],
	["Rimetti la bielletta", "bielletta_tolta", 0.0, "Cuffie intere e non girate."],
	["Avvita la bielletta", "dadi_bielletta_tolti", 0.0, "Dadi NUOVI, perno tenuto fermo. Coppia della casa non trovata."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Facce di disco e cerchio pulite."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "A mano, senza olio né grasso, poi accostali in diagonale."],
	["Stringi a terra", "alzata", 0.0, "Auto sulle sue ruote: prima le viti del braccio, sul ponte o sulla fossa, poi i bulloni a 80 e 130 Nm. Alla fine va controllata la geometria delle ruote."],
]
const SGUARDI := {
	"alzata": [Vector3(-0.05, -0.12, 0.05), 1.9, Vector2(1.05, 0.1)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(0.4, 0.15)],
	"ruota_tolta": [Vector3(-0.05, 0.0, -0.02), 1.6, Vector2(0.85, 0.15)],
	"dadi_bielletta_tolti": [Vector3(-0.12, -0.2, 0.06), 0.95, Vector2(1.35, 0.15)],
	"bielletta_tolta": [Vector3(-0.1, -0.08, 0.12), 1.2, Vector2(1.1, 0.15)],
	"dado_sfera_tolto": [Vector3(0.08, -0.05, 0.0), 0.55, Vector2(0.75, 0.3)],
	"sfera_staccata": [Vector3(0.12, -0.14, 0.02), 0.85, Vector2(0.85, 0.12)],
	"viti_braccio_tolte": [Vector3(0.08, -0.36, 0.1), 1.0, Vector2(0.75, -0.35)],
	"braccio_tolto": [Vector3(0.1, -0.1, 0.1), 1.45, Vector2(0.85, 0.2)],
}


func _init() -> void:
	centro = Vector3(-0.02, -0.16, 0.05)
