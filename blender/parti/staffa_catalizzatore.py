"""Staffa rigida tra basamento e tubo d'uscita del catalizzatore: piastra piegata a L. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scarico import DIETRO, DX, FACCIA_STAFFA, FIANCO_STAFFA, MOTORE, SU, VITE_STAFFA_TUBO, VITI_STAFFA_BLOCCO, asta, blocco, finito, fondi, genera, meno, quote  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "staffa_catalizzatore"


def crea(variante="nuova"):
    q = quote(ID)
    s, h, r = q["spessore"], q["larghezza"] / 2, q["diametro_fori"] / 2
    a, c = MOTORE + VITI_STAFFA_BLOCCO[0], MOTORE + VITI_STAFFA_BLOCCO[1]
    t = MOTORE + VITE_STAFFA_TUBO
    z0, y0 = MOTORE.z + FACCIA_STAFFA - 0.05, MOTORE.y + FIANCO_STAFFA + 0.05
    x = (a.x + c.x) / 2
    o = blocco((x, y0 + s / 2 - (y0 + s - a.y + 13) / 2 + s / 2, z0 - s / 2), (h, (y0 + s - a.y + 13) / 2, s / 2), 0.6)
    braccio = blocco((t.x, y0 + s / 2, (z0 + t.z - 13) / 2), (13, s / 2, (z0 - t.z + 13) / 2), 0.6)
    fondi(o, braccio)
    fondi(o, blocco((x, y0 + s / 2, z0 - 12), (h - 4, s / 2, 12), 0.6))         # spalla: la piega e' larga
    fori = [asta(p - DIETRO * 12, p + DIETRO * 12, r, 32, 0.1) for p in (a, c)] + [asta(t - DX * 12, t + DX * 12, r, 32, 0.1)]
    if variante != "nuova":
        fori.append(blocco(Vector((x + h - 7, y0, z0 - 24.5)), (16, 12, 0.35), 0))
    meno(o, fori)
    return finito(ID, [(o, "acciaio", ((0.36, 0.34, 0.32), 1.0, 0.55) if variante == "nuova" else ((0.27, 0.14, 0.07), 0.4, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
