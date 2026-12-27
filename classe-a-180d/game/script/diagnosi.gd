class_name Diagnosi
extends RefCounted
## Regole di diagnosi per i pezzi soggetti a usura.

enum Esito { OK, ATTENZIONE, SOSTITUIRE }

## Scelta didattica nostra, non un dato della casa: avvisa quando resta meno di un quarto dell'usura ammessa.
const SOGLIA_ATTENZIONE := 0.25


static func usura(misurato: float, nuovo: float, minimo: float) -> Esito:
	if misurato < minimo:
		return Esito.SOSTITUIRE
	if (misurato - minimo) / (nuovo - minimo) < SOGLIA_ATTENZIONE:
		return Esito.ATTENZIONE
	return Esito.OK
