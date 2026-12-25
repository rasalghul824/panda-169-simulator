"""Luce destra della targa (F55), nel maniglione: corpo con la presa verso l'interno, lente in basso. In sede; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from porte import AV, M, finito, fondi, genera, meno, scatola  # noqa: E402
from elettrico import GRIGIO, OSSIDO, terna_porta, tondo, trasparente  # noqa: E402

ID = "luce_targa"


def crea(variante="buona"):
    s0, s1, d, z0, z1 = T.LUCE_T
    a, b = M + d - 35.3, M + d + 35.3
    corpo = scatola(s0 + 2.05, s1, a, b, z0, z1, 1.0)
    meno(corpo, [scatola(s0 - 5.0, s1 - 2.0, a + 2.0, b - 2.0, z0 + 2.0, z1 - 2.0, 0.5)])
    fondi(corpo, terna_porta(T.SPINA_TARGA, AV).lastra(tondo(7.1, 5.1, 1.2, 3), -7.0, 0, 0.3))
    lente = scatola(s0, s0 + 2.0, a, b, z0, z1, 0.4)
    buona = variante == "buona"
    return finito(ID, [(corpo, "corpo", GRIGIO if buona else OSSIDO), (lente, "lente", trasparente("lente", (0.9, 0.9, 0.9) if buona else (0.6, 0.55, 0.35), 0.35 if buona else 0.8))])

if __name__ == "__main__":
    genera(ID, crea)
