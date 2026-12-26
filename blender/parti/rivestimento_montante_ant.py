"""Rivestimento del montante anteriore destro, a clip; aperto in alto e in basso: a sinistra ci passa il filo della plafoniera. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from interni import RIVESTIMENTO, finito, fondi, genera, meno, quote, scatola  # noqa: E402
from rivestimenti import P_MONTANTE, box, conchiglia, contorno_montante_ant  # noqa: E402

ID = "rivestimento_montante_ant"


def crea(variante="buono"):
    c = contorno_montante_ant()
    z0, s0, z1, s1 = c.bounds
    aperto = box(z0 - 50, s0 - 50, z1 + 50, s0 + 42).union(box(z0 - 50, s1 - 36, z1 + 50, s1 + 50))
    o = conchiglia(c, P_MONTANTE, quote(ID)["spessore"], aperto)
    if variante != "buono":
        meno(o, [scatola(1040.0, 1042.0, -200.0, 200.0, z0 - 9, z0 + 150.0, 0)])
        o = tieni_grande(o)
    return finito(ID, [(o, "plastica", RIVESTIMENTO)], 40)


def tieni_grande(o):
    """Crepa che non divide il pezzo in due: se lo fa, tiene il tratto piu' grande."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    resta, isole = set(bm.verts), []
    while resta:
        pila, isola = [resta.pop()], set()
        while pila:
            v = pila.pop()
            isola.add(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in resta:
                    resta.discard(w)
                    pila.append(w)
        isole.append(isola)
    isole.sort(key=len)
    bmesh.ops.delete(bm, geom=[v for i in isole[:-1] for v in i], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    return o


if __name__ == "__main__":
    genera(ID, crea)
