"""Bussola col cono tra perno della sfera e montante. Z = perno, z=0 = centro della sfera."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import braccio_ant as B  # noqa: E402
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import tornito  # noqa: E402

ID = "bussola_sfera_ant"


def crea(variante="nuova"):
    q, qb = M.quote(ID), M.quote("braccio_ant")
    piede, sotto, sopra = SO.POSTI["cono_sfera"]
    r, rp, g = q["diametro_esterno"] / 2, q["diametro_piede"] / 2, q["gioco"]
    dentro = [(B.raggio_cono(qb, sopra - 0.4) + g, sopra - 0.4), (B.raggio_cono(qb, piede) + g, piede)]
    ogg = tornito(ID, [*dentro, (rp - 3, piede), (rp, piede + 0.6), (rp, sotto - 0.8), (rp - 0.8, sotto), (r, sotto), (r, sopra - 1.2), (r - 0.8, sopra - 0.4)], 72)
    return M.finisci(ogg, M.ZINCO)


if __name__ == "__main__":
    M.genera(ID, crea)
