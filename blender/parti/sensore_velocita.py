"""Tappo nella sede del sensore di velocita', oppure il sensore delle auto senza ABS. y=0 = faccia della borchia, filetto verso -Y."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import ACCIAIO_SCURO, DX, NERO, OTTONE, cil, fondi, giro, pezzo, quote, genera, scatola  # noqa: E402
from minuteria import gambo  # noqa: E402

ID = "sensore_velocita"
PLASTICA = ((0.03, 0.03, 0.033), 0.0, 0.6)


def crea(variante="tappo"):
    q = quote(ID)
    r, n, e = q["diametro_filetto"] / 2, q["lunghezza_filetto"], q["chiave"] / 1.7321
    f = gambo(r, q["passo_filetto"], n)
    corpo = giro([(0, -n), *f[:-1], (f[-1][0], 0.05), (14, 0.05), (14, 2), (0, 2)], (0, 0, 0), DX, 64)
    fondi(corpo, giro([(0, 1), (e - 1, 1), (e - 1, 9.3), (e - 2, 10), (0, 10)], (0, 0, 0), DX, 6))
    if variante != "sensore":
        return pezzo(ID, [(corpo, "ottone", OTTONE if variante == "tappo" else ((0.10, 0.075, 0.045), 0.4, 0.2))])
    punta = giro([(0, -q["sporgenza_sensore"]), (6.4, -q["sporgenza_sensore"]), (6.9, -q["sporgenza_sensore"] + 0.5), (6.9, -n - 0.05), (0, -n - 0.05)], (0, 0, 0), DX, 48)
    testa = giro([(0, 10.05), (10.5, 10.05), (11, 10.5), (11, 25), (9, 28), (0, 28)], (0, 0, 0), DX, 48)
    fondi(testa, scatola(-6, 6, 14, 24, 5, 24, 1.0))        # presa di lato: tre fili
    return pezzo(ID, [(corpo, "ottone", OTTONE), (punta, "punta", ACCIAIO_SCURO), (testa, "plastica", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
