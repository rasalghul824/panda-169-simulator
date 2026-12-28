class_name MotorinoPosteriore
extends Retrotreno
## Cambiare il motorino del freno di stazionamento: due viti da dietro, la pinza resta al suo posto e l'impianto dei freni non si apre.
## Se il motorino e' bloccato il modo officina non funziona: si toglie lui e si gira l'alberino a mano.

const PASSI := [
	["Allenta a terra", "alzata", 1.0, "Cunei alle ruote DAVANTI e cambio in P: tra poco il freno di stazionamento non terrà più niente. Mezzo giro per bullone, in diagonale. Poi si alza, cavalletti sotto."],
	["Togli i bulloni", "bulloni_ruota_tolti", 1.0, "Cinque da 17, per ultimo uno in alto."],
	["Togli la ruota", "ruota_tolta", 1.0, "Due mani, schiena dritta. Adesso si arriva al motorino, dietro la pinza."],
	["Svita il motorino", "viti_motorino_tolte", 1.0, "Quadro spento, chiave lontana, poi stacca la spina (il cavo qui non c'è ancora). Due viti da dietro. Impronta da confermare: esagono da 5 o Torx. Puliscila prima."],
	["Togli il motorino", "motorino_tolto", 1.0, "Tiralo dritto all'indietro: lascia nella pinza il codolo dell'alberino. Di liquido non ne esce: l'impianto resta chiuso."],
	["Gira l'alberino", "alberino_girato", 1.0, "A mano, piano: la madrevite arretra e il freno si apre. Serve quando il motorino è bloccato e il modo officina non parte. Se è duro anche così, il guasto è nella pinza. Verso di rotazione da confermare."],
	["Rimetti il motorino", "motorino_tolto", 0.0, "Tenuta nuova, sede asciutta e pulita. Fai entrare il codolo nel mozzetto: se la scatola non appoggia, gira appena l'alberino. Mai tirarla giù con le viti."],
	["Avvita il motorino", "viti_motorino_tolte", 0.0, "A mano, poi dinamometrica piccola: la scatola è di plastica. Coppia della casa non trovata. Poi riattacca la spina."],
	["Tira il freno", "alberino_girato", 0.0, "DITA LONTANE. Quadro acceso, batteria carica: il motorino nuovo porta avanti la madrevite. Tira e rilascia due o tre volte. Se la casa vuole una taratura si fa con lo strumento di diagnosi, che nel gioco arriva al passo 22."],
	["Rimetti la ruota", "ruota_tolta", 0.0, "Facce di disco e cerchio pulite e asciutte."],
	["Accosta i bulloni", "bulloni_ruota_tolti", 0.0, "Tutti a mano, SENZA olio né grasso. Poi accostali in diagonale: la coppia si dà a terra."],
	["Stringi a terra", "alzata", 0.0, "Abbassa l'auto. Due giri in diagonale: 80 Nm, poi 130. Poi la prova: tirato tiene in salita, aperto la ruota gira libera, spia rossa spenta e nessuna spia gialla."],
]
const DURATE := {"alberino_girato": 4.0}
const SGUARDI := {
	"alzata": [Vector3(0.04, 0.02, 0.0), 1.55, Vector2(-0.6, 0.12)],
	"bulloni_ruota_tolti": [Vector3(0.0, 0.05, 0.0), 0.72, Vector2(-0.4, 0.15)],
	"ruota_tolta": [Vector3(0.0, 0.12, 0.02), 1.75, Vector2(-0.85, 0.18)],
	"viti_motorino_tolte": [Vector3(0.02, -0.07, 0.115), 0.46, Vector2(-2.3, 0.25)],
	"motorino_tolto": [Vector3(0.0, -0.09, 0.11), 0.52, Vector2(-2.35, 0.3)],
	"alberino_girato": [Vector3(0.0, -0.075, 0.115), 0.38, Vector2(-1.6, 0.5)],
}
