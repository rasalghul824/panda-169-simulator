"""Serbatoio del liquido freni sopra la pompa. Nasce in sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import GOMMA, PLASTICA, asta, blocco, finito, giro, meno, somma  # noqa: E402
from freni import AVANTI, POMPA, SU  # noqa: E402
from minuteria import genera, quote  # noqa: E402
from pompa_freni import ATTACCHI  # noqa: E402

ID = "serbatoio_freni"
FONDO = 34.0


def crea(variante="nuovo"):
    q = quote(ID)
    h, s = q["altezza"], q["spessore"]
    c = POMPA + AVANTI * (sum(ATTACCHI) / 2 + 2) + SU * (FONDO + h / 2)
    mx, my, mz = h / 2, q["larghezza"] / 2, q["lunghezza"] / 2
    cima = c + SU * mx
    vaso = somma([blocco(c, (mx, my, mz), 5)] + [asta(POMPA + AVANTI * a + SU * 16, POMPA + AVANTI * a + SU * (FONDO + 4), 6.0, 32, 0.8) for a in ATTACCHI] + [asta(cima - SU * 3, cima + SU * 14, 20, 48, 0.8)])
    meno(vaso, [blocco(c, (mx - s, my - s, mz - s), 3), asta(cima - SU * 6, cima + SU * 30, 20 - s, 48, 0.1)] + [asta(POMPA + AVANTI * a, POMPA + AVANTI * a + SU * (FONDO + 8), 3.6, 24, 0.1) for a in ATTACCHI])
    pieno = 0.72 if variante == "nuovo" else 0.22
    alto = (h - 2 * s) * pieno
    liquido = blocco(c + SU * (alto / 2 - mx + s + 0.8), (alto / 2, my - s - 0.8, mz - s - 0.8), 2.5)
    tappo = giro([(20.2, 2), (24, 2), (24, 15), (22, 18), (0, 18), (0, 14.1), (20.2, 14.1)], cima, SU, 48)
    gomme = [giro([(6.1, 27.05), (13, 27.05), (13, 33), (11, 33.9), (6.1, 33.9)], POMPA + AVANTI * a, SU, 40) for a in ATTACCHI]
    fluido = ((0.75, 0.60, 0.22), 0, 0.2) if variante == "nuovo" else ((0.20, 0.11, 0.05), 0, 0.3)
    pezzi = [(vaso, "plastica", ((0.80, 0.79, 0.74), 0, 0.45)), (liquido, "liquido", fluido), (tappo, "tappo", PLASTICA)]
    for g, n in zip(gomme, "ab"):
        pezzi.append((g, "gommino_" + n, GOMMA))
    ogg = finito(ID, pezzi)
    m = next(m for m in ogg.data.materials if m.name.startswith("plastica"))
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Alpha"].default_value = 0.45  # si deve vedere il livello
    m.surface_render_method = "BLENDED"
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
