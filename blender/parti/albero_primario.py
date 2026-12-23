"""Albero primario: millerighe per il disco e i pignoni di 1a, retro, 2a, 3a e 4a in un pezzo solo. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import FASE, G, MODULO_RETRO, PIANO_MOTORE, PRIMARIO, QP, RETRO, RINVIO, R_RETRO, TEMPRATO, Z_RETRO, coppia, direzione, elicoidale, filetto, fondi, genera, millerighe, pezzo, quote, ruota, Z_RINVIO, R_RINVIO  # noqa: E402

ID = "albero_primario"


def crea(variante="nuovo"):
    qd, rc = quote("disco_frizione"), QP["diametro_cuscinetti"] / 2
    re, ri = qd["profilo_esterno"] / 2 - 0.06, qd["profilo_interno"] / 2 - 0.06
    creste = filetto(10.0, 1.5, 488.0, 499.0, 499.2 - FASE)
    o = G(PRIMARIO, [(0, PIANO_MOTORE + 38), (ri - 0.8, PIANO_MOTORE + 38), (ri, PIANO_MOTORE + 39), (ri, 231), (9.0, 232), (9.0, 255.8), (rc, 256), (rc, 271), (15, 271.05), (15, 274), (11.3, 276), (11.2, 354.3), (15, 355),
                     (15, 446.9), (rc, 447), (rc, 462), (11.1, 463), (11.1, 486.0), (9.0, 486.15), *creste, (9.0, 499.4), (0, 499.4)])
    fondi(o, elicoidale(millerighe(int(qd["denti"]), re, ri), PIANO_MOTORE + 39.5, 230.5))
    fondi(o, elicoidale(millerighe(24, 12.34, 11.14), 462.5, 485.8))
    for n in ("prima", "seconda", "terza", "quarta"):
        fondi(o, coppia(n, True, variante != "nuovo" and n == "prima")[0])
    # La retro ha denti diritti: il rinvio ci si infila di lato.
    sag, *_ = ruota(Z_RETRO, Z_RINVIO, R_RETRO + R_RINVIO, 0, PRIMARIO, direzione(PRIMARIO, RINVIO))
    fondi(o, elicoidale(sag, *RETRO))
    return pezzo(ID, [(o, "acciaio", TEMPRATO)])


if __name__ == "__main__":
    genera(ID, crea)
