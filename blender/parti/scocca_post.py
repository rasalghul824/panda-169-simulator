"""Tratto di scocca: longherone con appoggio della molla, perno del tampone e fori filettati. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import cilindro, estruso, fondi, posa, sottrai  # noqa: E402
from assale import BOCCOLA, LINGUETTA, MOLLA, OCCHIO, nella_scocca  # noqa: E402
from minuteria import FASE, fascia, femmina, finisci, genera, quote  # noqa: E402
from staffa_assale_post import fori  # noqa: E402
from mathutils import Euler  # noqa: E402
from shapely.geometry import Point, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
import math  # noqa: E402

ID = "scocca_post"
FIANCO = -195.5  # faccia contro il canotto alto dell'ammortizzatore


def crea(variante="nuovo"):
    q, qs, qa, qv, qn = (quote(i) for i in (ID, "staffa_assale_post", "ammortizzatore_post", "vite_staffa_assale_post", "vite_ammortizzatore_post"))
    basso = -q["alto_appoggio_molla"]
    a = math.radians(q["inclinazione_ammortizzatore"])
    alto = (OCCHIO[0] - qa["lunghezza_estesa"] * math.cos(a), OCCHIO[1] + qa["lunghezza_estesa"] * math.sin(a))
    ogg = estruso("trave", [(basso, -80), (basso, 460), (basso - 80, 460), (basso - 80, -80)], -338, FIANCO, 3)
    sottrai(ogg, estruso("vano", [(basso - 5, -75), (basso - 5, 455), (basso - 100, 455), (basso - 100, -75)], -333, FIANCO - 5))
    # Perno del tampone, dentro la molla.
    xs = basso + q["lunghezza_perno_tampone"]
    fondi(ogg, cilindro((basso - 2, *MOLLA), (xs, *MOLLA), 29, 64, 1))
    fondi(ogg, cilindro((xs - 2, *MOLLA), (xs + 70, *MOLLA), 6.4, 40, 2))
    # Piede su cui si avvita la staffa dell'assale.
    x0 = BOCCOLA[0] - qs["altezza"] - 0.05
    punti = [nella_scocca(u, v) for u, v in fori(qs)]
    piede = unary_union([unary_union([Point(*p).buffer(18, 24) for p in punti]).convex_hull, box(340, -215, 450, -130)])
    fondi(ogg, fascia(piede, "x", x0 - 12, x0))
    fondi(ogg, fascia(box(340, -215, 450, FIANCO), "x", basso - 3, x0 - 2))
    # Bussola filettata dell'ammortizzatore.
    fondi(ogg, cilindro((*alto, FIANCO - 32), (*alto, FIANCO - 1), 12, 48, 1))
    r, p = qn["diametro_filetto"] / 2, qn["passo_filetto"]
    sottrai(ogg, posa(femmina(r, p, -qa["lunghezza_canotto_alto"] - 40, -qa["lunghezza_canotto_alto"] + 6, -qn["lunghezza"] + FASE), (*alto, FIANCO + 0.05 + qa["lunghezza_canotto_alto"])))
    r, p = qv["diametro_filetto"] / 2, qv["passo_filetto"]
    for y, z in punti:
        sottrai(ogg, posa(femmina(r, p, -40, 2, -qv["lunghezza"] + FASE), (x0 + 0.05 + qs["spessore"], y, z), Euler((0, math.radians(90), 0))))
    # Due fori M6 per il filtro a carboni attivi, solo a destra: a sinistra restano liberi.
    from alimentazione import VITI_CANISTER
    from auto import punto
    qc = quote("vite_canister")
    for p in VITI_CANISTER:
        d = p - punto("posteriore")
        sottrai(ogg, posa(femmina(qc["diametro_filetto"] / 2, qc["passo_filetto"], -qc["lunghezza"] - 4, 0.0, -qc["lunghezza"] + FASE), (d.x, -d.z, d.y)))
    return finisci(ogg, ((0.62, 0.20, 0.03), 0.0, 0.35), "vernice_scocca")


if __name__ == "__main__":
    genera(ID, crea)
