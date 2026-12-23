"""Bottiglia per lo spurgo: attrezzo, non un pezzo dell'auto. Origine: centro del fondo, +Z verso l'alto."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import PLASTICA, finito  # noqa: E402
from comune import tornito  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "bottiglia_spurgo"


def crea(variante="attrezzo"):
    q = quote(ID)
    r, h = q["diametro"] / 2, q["altezza"]
    vaso = tornito("vaso", [(0, 0), (r - 2, 0), (r, 2), (r, h - 25), (14, h - 6), (14, h), (12.5, h), (12.5, h - 7), (r - 1.5, h - 26), (r - 1.5, 2), (0, 2)], 48)
    liquido = tornito("liquido", [(0, 2.1), (r - 1.7, 2.1), (r - 1.7, h * 0.4), (0, h * 0.4)], 48)
    tappo = tornito("tappo", [(3.2, h + 0.1), (15.5, h + 0.1), (15.5, h + 9), (3.2, h + 9)], 40)
    ogg = finito(ID, [(vaso, "vaso", ((0.85, 0.88, 0.9), 0, 0.15)), (liquido, "liquido", ((0.55, 0.35, 0.12), 0, 0.2)), (tappo, "tappo", PLASTICA)])
    m = next(m for m in ogg.data.materials if m.name.startswith("vaso"))
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = 0.3
    m.surface_render_method = "BLENDED"
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
