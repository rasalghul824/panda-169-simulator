class_name SospensioneAnteriore
extends Avantreno
## Come si toglie la gamba molleggiata dall'auto. Per aprirla c'e' la vista GambaMolleggiata. Braccio, sfera, barra e semiasse arrivano ai passi 2b e 2c.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Bulloni allentati a terra, poi si alza. Guarda la molla: si distende di %s mm prima che la ruota si stacchi. Cavalletti sotto la scocca, mai solo il cric."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17, per ultimo uno in alto."],
	["Togli la ruota", "ruota_tolta", 1.0, "Due mani, schiena dritta."],
	["Sgancia il tubo", "tubo_sganciato", 1.0, "Il gommino esce di lato dalla staffa sul montante. Il freno resta chiuso: niente spurgo. Se non lo fai, abbassando il montante il tubo si strappa."],
	["Svita il morsetto", "vite_morsetto_tolta", 1.0, "Una vite sola stringe il montante attorno all'ammortizzatore. Sul vero ci sono anche la bielletta e il cavo del sensore: qui mancano ancora."],
	["Abbassa il montante", "montante_abbassato", 1.0, "Cric sotto, leva nel taglio: aprilo appena, l'alluminio si crepa. Il montante scende e l'ammortizzatore esce. Forse sull'auto va staccata anche la sfera: da confermare."],
	["Svita il duomo", "viti_duomo_tolte", 1.0, "Tre viti dal vano motore. Un aiutante tiene la gamba da sotto. NON toccare il dado al centro: trattiene la molla."],
	["Togli la gamba", "gamba_tolta", 1.0, "Giù e poi verso di te, intera. Pesa circa 8 chili. La molla dentro è ancora compressa: si apre solo al banco, col compressore."],
	["Rimetti la gamba", "gamba_tolta", 0.0, "Le tre orecchie sotto i fori del duomo. Molla, supporto e tampone si guardano adesso, non dopo."],
	["Avvita il duomo", "viti_duomo_tolte", 0.0, "Imboccale tutte e tre a mano, poi stringi. Coppia della casa non trovata."],
	["Alza il montante", "montante_abbassato", 0.0, "Il tubo pulito entra nel morsetto finché il gradino appoggia. Se resta alto, la ruota è storta."],
	["Avvita il morsetto", "vite_morsetto_tolta", 0.0, "Vite nuova. Coppia della casa non trovata: è un pezzo di sicurezza, cercala prima di toccare un'auto vera."],
	["Riaggancia il tubo", "tubo_sganciato", 0.0, "Gommino a fondo nella staffa, tubo non girato. Sterza tutto a destra e a sinistra: non deve tirare né toccare."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Facce di disco e cerchio pulite."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "A mano, senza olio né grasso, poi accostali in diagonale."],
	["Stringi a terra", "alzata", 0.0, "Abbassa: la molla si carica di nuovo. 80 Nm, poi 130, in diagonale."],
]
const SGUARDI := {
	"alzata": [Vector3(-0.2, -0.05, 0.0), 2.3, Vector2(0.95, 0.12)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(0.4, 0.15)],
	"ruota_tolta": [Vector3(-0.3, 0.0, -0.02), 1.8, Vector2(0.85, 0.15)],
	"tubo_sganciato": [Vector3(-0.19, -0.17, -0.12), 0.75, Vector2(1.9, 0.2)],
	"vite_morsetto_tolta": [Vector3(-0.17, -0.17, 0.0), 0.62, Vector2(-2.0, 0.2)],
	"montante_abbassato": [Vector3(-0.36, -0.13, 0.0), 1.75, Vector2(0.9, 0.12)],
	"viti_duomo_tolte": [Vector3(-0.78, -0.26, 0.0), 0.75, Vector2(0.5, 0.75)],
	"gamba_tolta": [Vector3(-0.42, 0.05, 0.0), 2.1, Vector2(0.95, 0.12)],
}


func _init() -> void:
	centro = Vector3(-0.22, -0.08, -0.03)


func valori(proprieta: String) -> String:
	return "%d" % posti_gamba().corsa_a_terra if proprieta == "alzata" else super(proprieta)
