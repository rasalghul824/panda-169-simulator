"""Dado ramato M8 per flangia e fascetta. z=0 = faccia d'appoggio, dado verso -Z. Il filetto maschio sporge di 11 mm."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from minuteria import dado, genera, quote  # noqa: E402

ID = "dado_scarico"


def crea(variante="nuovo"):
    q = quote(ID)
    if variante != "nuovo":
        return dado(ID, {**q, "chiave": q["chiave"] - 0.7}, 0.0, 11.0, ((0.24, 0.12, 0.07), 0.5, 0.9))
    return dado(ID, q, 0.0, 11.0, ((0.62, 0.36, 0.22), 1.0, 0.4))


if __name__ == "__main__":
    genera(ID, crea)
