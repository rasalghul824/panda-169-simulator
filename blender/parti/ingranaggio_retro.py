"""Rinvio della retro, folle sul suo perno: si infila tra primario e manicotto 1-2. In sede a riposo. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import C, CORSA_RINVIO, G, RETRO, RINVIO, R_RETRO, R_RINVIO, TEMPRATO, TEMPRATO_VECCHIO, Z_RETRO, Z_RINVIO, elicoidale, fase_rinvio, fondi, genera, pezzo, quote, ruota, sottrai  # noqa: E402

ID = "ingranaggio_retro"


def crea(variante="nuovo"):
    s0, s1 = (s + CORSA_RINVIO for s in RETRO)
    sag, _, rf, _ = ruota(Z_RETRO, Z_RINVIO, R_RETRO + R_RINVIO, 0, RINVIO, fase_rinvio(), False, scheggiata=variante != "nuovo")
    o = elicoidale(sag, s0, s1)
    fondi(o, G(RINVIO, [(6, s0 - 7), (17, s0 - 7), (17, s0 - 6.3), (12, s0 - 6.3), (12, s0 - 0.7), (17, s0 - 0.7), (17, s0 + 2), (6, s0 + 2)]))
    sottrai(o, C(RINVIO, s0 - 20, s1 + 10, quote("perno_retro")["diametro"] / 2 + 0.05, 64, 0.1))
    return pezzo(ID, [(o, "acciaio", TEMPRATO if variante == "nuovo" else TEMPRATO_VECCHIO)])


if __name__ == "__main__":
    genera(ID, crea)
