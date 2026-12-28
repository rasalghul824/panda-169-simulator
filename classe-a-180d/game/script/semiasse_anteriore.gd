class_name SemiasseAnteriore
extends Avantreno
## Come si toglie la semiasse: freno e mozzo restano al loro posto. Per cambiare il cuscinetto c'e' MozzoAnteriore.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Bulloni allentati a terra, poi si alza. Guarda la semiasse: la ruota scende, i giunti si piegano e quello interno scorre. Cavalletti sotto la scocca, mai solo il cric."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17, per ultimo uno in alto."],
	["Togli la ruota", "ruota_tolta", 1.0, "Due mani, schiena dritta."],
	["Svita la semiasse", "vite_semiasse_tolta", 1.0, "Una vite sola al centro del mozzo, stretta forte. Un aiutante preme il freno, o gira tutto. Da ora l'auto NON va appoggiata sulle ruote: il cuscinetto si rovina."],
	["Sgancia il tubo", "tubo_sganciato", 1.0, "Il gommino esce di lato dalla staffa sul montante. Se non lo fai, tirando in fuori il montante il tubo si tende come una corda e si rovina."],
	["Svita la sfera", "dado_sfera_tolto", 1.0, "Il dado sopra il montante. Lascialo per ultimo di qualche giro: trattiene il braccio quando il cono si sblocca."],
	["Stacca la sfera", "sfera_staccata", 1.0, "Estrattore, mai il martello sulla cuffia. Sull'auto vera va staccata anche la testina dello sterzo: qui arriva al passo 5."],
	["Sfila dal mozzo", "semiasse_sfilata", 1.0, "Tira in fuori il montante e spingi dentro il codolo. Se è piantato, estrattore o mazzuolo di plastica: mai il martello sul filetto. Non lasciarla penzolare."],
	["Togli la semiasse", "semiasse_tolta", 1.0, "Leva dietro il giunto interno: a destra si sfila dall'albero intermedio (dedotto dai cataloghi). A sinistra entra nel cambio e può uscire olio: vaschetta sotto. Mai tirare per l'albero: il giunto si apre."],
	["Infila la semiasse", "semiasse_tolta", 0.0, "Denti puliti e un velo di grasso. Spingi finché senti lo scatto, poi prova a tirarla dal giunto, non dall'albero."],
	["Infila nel mozzo", "semiasse_sfilata", 0.0, "Trenta denti contro trenta: gira piano finché entrano. Cuffie non girate e lontane dal braccio."],
	["Riattacca la sfera", "sfera_staccata", 0.0, "Cono e bussola asciutti e puliti, senza grasso."],
	["Avvita la sfera", "dado_sfera_tolto", 0.0, "Dado NUOVO. Se il perno gira, spingi il braccio in su. Coppia della casa non trovata: è un pezzo di sicurezza."],
	["Riaggancia il tubo", "tubo_sganciato", 0.0, "Gommino a fondo nella staffa, tubo non girato."],
	["Avvita la semiasse", "vite_semiasse_tolta", 0.0, "Vite NUOVA, freno premuto. Tiene insieme il cuscinetto: coppia della casa non trovata, cercala prima di toccare un'auto vera."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Facce di disco e cerchio pulite."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "A mano, senza olio né grasso, poi accostali in diagonale."],
	["Stringi a terra", "alzata", 0.0, "80 Nm, poi 130, in diagonale. Poi prova: sterza tutto e parti piano, non deve scattare niente."],
]
const SGUARDI := {
	"alzata": [Vector3(-0.03, -0.2, 0.05), 1.9, Vector2(1.25, 0.05)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(0.4, 0.15)],
	"ruota_tolta": [Vector3(-0.05, 0.0, -0.02), 1.6, Vector2(0.85, 0.15)],
	"vite_semiasse_tolta": [Vector3(0.0, 0.03, 0.0), 0.6, Vector2(0.4, 0.15)],
	"tubo_sganciato": [Vector3(-0.19, -0.17, -0.12), 0.75, Vector2(1.9, 0.2)],
	"dado_sfera_tolto": [Vector3(0.08, -0.05, 0.0), 0.55, Vector2(0.75, 0.3)],
	"sfera_staccata": [Vector3(0.12, -0.14, 0.02), 0.85, Vector2(0.85, 0.12)],
	"semiasse_sfilata": [Vector3(0.0, -0.19, 0.0), 1.05, Vector2(1.75, 0.12)],
	"semiasse_tolta": [Vector3(0.03, -0.15, -0.1), 1.6, Vector2(1.75, 0.18)],
}


func _init() -> void:
	centro = Vector3(-0.02, -0.18, 0.0)
