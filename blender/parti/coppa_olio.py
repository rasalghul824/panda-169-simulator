"""Coppa in lamiera, con tappo di scarico dietro. Assi del motore."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import FONDO, GIU, IND, LAMIERA, P, VITI_COPPA, bmesh, box, chiudi, cil, filettato, fondi, meno, passante, pezzo, piano, scatola, sottrai, unary_union  # noqa: E402
from comune import MM  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "coppa_olio"


def ammacca(o, fondo, raggio=60.0, alta=11.0):
    """La botta: infittisce il fondo e lo spinge in su, dentro e fuori insieme. Il solido resta chiuso."""
    chiudi(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    sotto = lambda v: v.co.x / MM > -fondo - 3  # noqa: E731
    for _ in range(12):
        lunghi = [e for e in bm.edges if e.calc_length() > 7 * MM and all(sotto(v) for v in e.verts)]
        if not lunghi:
            break
        bmesh.ops.subdivide_edges(bm, edges=lunghi, cuts=1)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    for v in bm.verts:
        d = math.hypot(v.co.z / MM - 10, v.co.y / MM + 5) / raggio
        if sotto(v) and d < 1:
            v.co.x -= alta * MM * (1 - d * d) ** 2
    bm.to_mesh(o.data)
    bm.free()


def crea(variante="nuova"):
    q = quote(ID)
    s, fondo = q["spessore_lamiera"], FONDO - q["profondita"]
    dentro = unary_union([box(-76, -166, 76, 166), box(-24, 160, 24, 184)]).buffer(-7, 8).buffer(15, 8).buffer(-8, 8)
    fuori = dentro.buffer(s)
    flangia = box(-95, -182, 95, -182 + q["lunghezza"]).buffer(-4).buffer(4)
    o = piano(fuori, fondo, FONDO + 8, 4)
    sottrai(o, scatola(FONDO - 0.6, FONDO + 20, -300, 300, -300, 300, 0))
    fondi(o, cil(P(-112, -90, 60), IND, 0, 23.95, 14, 48, 0.6))
    fondi(o, piano(flangia, FONDO - s, FONDO, 0.2))
    vano = piano(dentro, fondo + s, FONDO + 20, 3)
    sottrai(o, vano)
    # Il bossolo del tappo sporge dentro: il foro lo attraversa.
    bossolo = cil(P(-112, -90, 70), IND, 0, 11, 13, 40, 0.6)
    fondi(o, bossolo)
    meno(o, [filettato("tappo_coppa", P(-112, -90, 84), IND, -2, 24, 1)] + [passante(P(FONDO - 6.5, y, z), GIU, 3.3, -10, 20) for z, y in VITI_COPPA])
    if variante != "nuova":
        ammacca(o, fondo)
    return pezzo(ID, [(o, "lamiera", LAMIERA if variante == "nuova" else ((0.10, 0.075, 0.05), 0.5, 0.75))])


if __name__ == "__main__":
    genera(ID, crea)
