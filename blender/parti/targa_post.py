"""Targa posteriore 360 x 110, sigla inventata: lo stesso disegno di quella davanti. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from targa_ant import MM, _disegno, materiale, tondo  # noqa: E402
from portellone_comune import TARGA_P, z_portellone  # noqa: E402
from porte import DX, M, SU, finito, genera, meno, quote, scatola  # noqa: E402
from auto import piastra  # noqa: E402

ID = "targa_post"


def crea(variante="nuova"):
    q = quote(ID)
    a, h, s = q["larghezza"] / 2, q["altezza"] / 2, q["spessore"]
    su = sum(TARGA_P) / 2
    z = z_portellone(660.0, 0.0) + 0.3              # il punto piu' in fuori della lamiera
    # DX x SU guarda indietro.
    o = piastra(tondo(a, h, 5, 5), (-su, M, z), DX, SU, s, 0)
    if variante != "nuova":                         # angolo strappato
        meno(o, [scatola(su - h - 5.0, su - h + 26.0, M + a - 40.0, M + a + 5.0, z - 5.0, z + 9.0, 0)])
    uv = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap")
    for f in o.data.polygons:
        for i in f.loop_indices:
            p = o.data.vertices[o.data.loops[i].vertex_index].co / MM
            uv.data[i].uv = ((p.z - (M - a)) / (2 * a), (-p.x - (su - h)) / (2 * h))
    return finito(ID, [(o, "targa", materiale("targa", (1, 1, 1), 0.0, 0.35, immagine=_disegno()))])


if __name__ == "__main__":
    genera(ID, crea)
