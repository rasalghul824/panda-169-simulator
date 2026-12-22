class_name DiagnosiFreni
extends RefCounted
## Regole di diagnosi dell'impianto frenante.

enum Esito { OK, ATTENZIONE, SOSTITUIRE }

## Scelta didattica nostra, non un dato Fiat: avvisa quando resta meno di un quarto dell'usura ammessa.
const SOGLIA_ATTENZIONE := 0.25


static func spessore_disco(misurato: float, nuovo: float, minimo: float) -> Dictionary:
	var residuo := clampf((misurato - minimo) / (nuovo - minimo), 0.0, 1.0)
	var esito := Esito.OK
	if misurato < minimo:
		esito = Esito.SOSTITUIRE
	elif residuo < SOGLIA_ATTENZIONE:
		esito = Esito.ATTENZIONE
	var testo: String = {
		Esito.OK: "Disco utilizzabile",
		Esito.ATTENZIONE: "Vicino al limite: pianificare la sostituzione",
		Esito.SOSTITUIRE: "Sotto il minimo: sostituire entrambi i dischi dell'asse",
	}[esito]
	return {"esito": esito, "residuo": residuo, "testo": testo}
