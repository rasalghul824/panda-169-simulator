"""Targa anteriore italiana, 360 x 110. La sigla AA 000 AA e' inventata. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import math  # noqa: E402

from carrozzeria import DX, GIOCO, IND, M, QPT, QTG, SU, SU_TARGA, VITI_TG, Z_TARGA, Vector, bpy, finito, foro, genera, meno, piastra, quote  # noqa: E402
from comune import MM, materiale  # noqa: E402
from elettrico import tondo  # noqa: E402

ID = "targa_ant"
L, H = 1440, 440                                # 4 punti per mm


def _disegno():
    """Fondo bianco, due fasce blu, caratteri neri fatti di tratti."""
    import numpy as np
    y, x = np.mgrid[0:H, 0:L].astype(float)
    x, y = x / 4, y / 4                         # mm, dal basso a sinistra
    px = np.ones((H, L, 4), np.float32) * np.array([0.90, 0.90, 0.87, 1.0], np.float32)
    px[(x < 32) | (x > 328)] = (0.01, 0.06, 0.38, 1)
    for k in range(12):                         # dodici punti gialli: il cerchio di stelle
        a = math.tau * k / 12
        px[np.hypot(x - 16 - 8.5 * math.cos(a), y - 80 - 8.5 * math.sin(a)) < 1.4] = (0.95, 0.75, 0.05, 1)

    def tratto(x0, y0, x1, y1, largo, colore):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        px[np.hypot(x - x0 - t * dx, y - y0 - t * dy) < largo / 2] = colore
    nero, bianco = (0.02, 0.02, 0.02, 1), (0.95, 0.95, 0.95, 1)
    tratto(16, 22, 16, 40, 4.5, bianco)         # I
    sotto, alto, m = 24.0, 86.0, 11.5
    for c, segno in zip((52, 84, 128, 160, 192, 236, 268), "AA000AA"):
        c += 16
        if segno == "A":
            for v in (-1, 1):
                tratto(c + v * m, sotto, c, alto, 8.5, nero)
            tratto(c - m * 0.6, sotto + 19, c + m * 0.6, sotto + 19, 7.5, nero)
        else:
            u, v = (x - c) / 15.5, (y - (sotto + alto) / 2) / 35.5
            r = (abs(u) ** 2.6 + abs(v) ** 2.6) ** (1 / 2.6)
            ui, vi = (x - c) / 7.5, (y - (sotto + alto) / 2) / 27.0
            ri = (abs(ui) ** 2.6 + abs(vi) ** 2.6) ** (1 / 2.6)
            px[(r < 1) & (ri > 1)] = nero
    img = bpy.data.images.new("t_targa", L, H)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def crea(variante="nuova"):
    a, h, s = QTG["larghezza"] / 2, QTG["altezza"] / 2, QTG["spessore"]
    z = Z_TARGA - QPT["spessore"] - GIOCO - s
    o = piastra(tondo(a, h, 5, 5), (-SU_TARGA, M, z), DX, SU, s, 0)
    meno(o, [foro(p, v, quote("vite_autofilettante")["diametro_filetto"] / 2 + 0.4, 6) for p, v in VITI_TG])
    if variante != "nuova":                     # angolo piegato in avanti: si taglia fitta, poi si piega
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for k in range(1, 14):
            y = (M + a - 7.0 * k) * MM
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, y), plane_no=(0, 0, 1))
        bm.to_mesh(o.data)
        bm.free()
        for v in o.data.vertices:
            d = v.co.z / MM - (M + a - 90)
            if d > 0:
                v.co.y += 22 * (d / 90) ** 2 * MM
    uv = o.data.uv_layers.active or o.data.uv_layers.new(name="UVMap")
    for f in o.data.polygons:
        for i in f.loop_indices:
            p = o.data.vertices[o.data.loops[i].vertex_index].co / MM
            uv.data[i].uv = ((M + a - p.z) / (2 * a), (-p.x - (SU_TARGA - h)) / (2 * h))
    return finito(ID, [(o, "targa", materiale("targa", (1, 1, 1), 0.0, 0.35, immagine=_disegno()))])


if __name__ == "__main__":
    genera(ID, crea)
