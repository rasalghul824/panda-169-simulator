"""Tubo rigido sull'assale: dal flessibile al raccordo del cilindretto. Origine come il freno posteriore destro."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import dado_tubo, finito, inizio, lungo, morbida, punto, tubo  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402

ID = "tubo_assale_post"
ARRIVO = (-60.0, -106.05, 0.0)  # fine dello spezzone gia' modellato col raccordo


def crea(variante="nuovo"):
    p, v = punto("tubo_post_assale"), -punto("tubo_post_assale_verso").normalized()
    linea = morbida([inizio(p, v), lungo(p, v, 26), (-76, -140, -190), (-74, -132, -60), (-60, -128, 0), ARRIVO], 14, 4)
    scuro = ((0.10, 0.12, 0.11), 0.4, 0.45) if variante == "nuovo" else ((0.33, 0.17, 0.09), 0.2, 0.9)
    return finito(ID, [(tubo(linea, quote("tubi_freno")["diametro"] / 2, 12), "tubo", scuro), (dado_tubo(p, v), "raccordo", ZINCO)])


if __name__ == "__main__":
    genera(ID, crea)
