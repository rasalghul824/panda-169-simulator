class_name Parte
extends RefCounted
## Scheda di un pezzo, letta da res://dati/parti/<id>.json.

var dati: Dictionary


static func carica(id: String) -> Parte:
	var testo := FileAccess.get_file_as_string("res://dati/parti/%s.json" % id)
	var letto: Variant = JSON.parse_string(testo)
	if not letto is Dictionary:
		push_error("Scheda non valida: " + id)
		return null
	var p := Parte.new()
	p.dati = letto
	return p


func quota(nome: String) -> float:
	return dati.quote[nome].valore


func modello(variante: String) -> Node3D:
	return (load(dati.varianti[variante].modello) as PackedScene).instantiate()


## Esito del controllo: {esito, testo} e, per i pezzi soggetti a usura, anche {misura}.
func controlla(variante: String) -> Dictionary:
	if dati.has("ispezione"):
		return {"esito": int(dati.ispezione[variante].esito), "testo": dati.ispezione[variante].testo}
	var c: Dictionary = dati.controllo
	var mm: float = dati.varianti[variante].spessore
	var esito := Diagnosi.usura(mm, quota(c.quota_nuovo), quota(c.quota_minimo))
	return {"esito": esito, "misura": mm, "testo": c.testi[esito]}


## Quote non ancora verificate su catalogo o pezzo reale.
func da_verificare() -> Array:
	return dati.quote.keys().filter(func(q): return not dati.quote[q].stato in ["catalogo", "misurato"])
