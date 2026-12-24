"""Tubetto di sfiato dal radiatore alla vaschetta. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import GOMMA, finito, genera, manicotto, quote  # noqa: E402

ID = "tubo_sfiato"


def crea(variante="nuovo"):
    q = quote(ID)
    o = manicotto(ID, (q["diametro_interno"], q["diametro_interno"]), q["spessore"], 0.0)
    return finito(ID, [(o, "gomma", GOMMA if variante == "nuovo" else ((0.20, 0.19, 0.17), 0.0, 0.8))])


if __name__ == "__main__":
    genera(ID, crea)
