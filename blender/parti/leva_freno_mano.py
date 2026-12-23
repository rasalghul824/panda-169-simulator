"""Leva del freno a mano tra i sedili, con tirante, dado di registro e bilanciere. Nasce in sede, abbassata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, PLASTICA, asta, blocco, finito, giro, meno, piastra, somma  # noqa: E402
from freni import ATTACCO_LEVA, BILANCIERE, DX, PERNO_LEVA, SCARTO, cavo  # noqa: E402
from minuteria import FASE, ZINCO, esagono, femmina, filetto, genera, quote  # noqa: E402
from auto import b  # noqa: E402
from comune import posa, sottrai  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "leva_freno_mano"


def crea(variante="nuova"):
    q = quote(ID)
    p, n = PERNO_LEVA, q["lunghezza"]
    # Di fianco: u = in basso, v = indietro.
    forma = unary_union([Point(0, 0).buffer(22, 32), LineString([(0, 0), (45, 4)]).buffer(11, 16), LineString([(0, 0), (-14, -70), (-14, -110)]).buffer(11, 16)]).buffer(-4).buffer(4)
    lama = piastra(list(forma.exterior.coords)[:-1], p + DX * 3, (1, 0, 0), (0, 0, 1), 6, 0.8)
    leva = somma([lama, asta(p + Vector((-14, 0, -90)), p + Vector((-14, 0, -n + 20)), 9, 32, 1), asta(p - DX * 11, p + DX * 11, 11, 40, 0.5)])
    rp, rt, st = q["diametro_perno"] / 2, q["diametro_filetto"] / 2, q["passo_filetto"]
    meno(leva, [asta(p - DX * 40, p + DX * 40, rp + 0.1, 40, 0.1), asta(ATTACCO_LEVA - DX * 40, ATTACCO_LEVA + DX * 40, 4.1, 32, 0.1)])
    manico = giro([(9.05, 0), (14, 0), (16, 4), (17, 60), (15, 118), (12, 126), (9.05, 126)], p + Vector((-14, 0, -n + 140)), (0, 0, -1), 40)
    pulsante = giro([(0, 0.1), (6, 0.1), (6, 12), (4, 14), (0, 14)], p + Vector((-14, 0, -n + 20)), (0, 0, -1), 32)
    # Supporto con il settore dentato, avvitato al tunnel.
    base = blocco(p + Vector((72, 0, -10)), (2, 46, 70), 0.5)
    fianchi = [piastra([(-16, -20), (-16, 16), (0, 24), (72, 40), (72, -60), (0, -46)], p + DX * v, (1, 0, 0), (0, 0, 1), 3, 0.4) for v in (-11.6, 14.6)]
    supporto = somma([base] + fianchi)
    meno(supporto, [asta(p - DX * 40, p + DX * 40, rp + 0.1, 40, 0.1)] + [asta(p + Vector((60, y, z)), p + Vector((90, y, z)), 4.5, 32, 0.1) for y in (-34, 34) for z in (-62, 42)])
    perno = asta(p - DX * 20, p + DX * 20, rp, 40, 0.6)
    # Tirante filettato: il dado in fondo tende i cavi.
    a = ATTACCO_LEVA
    coda = BILANCIERE.z - a.z + 34.0
    vite = giro([(0, 18), (rt - 0.1, 18), (rt - 0.1, 44), *filetto(rt, st, 45, coda - 0.4, coda - FASE), (rt - 1.0, coda), (0, coda)], a, (0, 0, 1))
    occhio = somma([vite, blocco(a + Vector((0, 0, 19)), (6, 9.4, 3), 0.5)] + [blocco(a + Vector((0, y, 5)), (6, 3, 14), 0.5) for y in (-6.6, 6.6)])
    meno(occhio, [asta(a - DX * 40, a + DX * 40, 4.1, 32, 0.1)])
    spina = asta(a - DX * 11, a + DX * 11, 4, 32, 0.5)
    bil = blocco(BILANCIERE, (9, SCARTO + 9, 5), 1.5)
    meno(bil, [asta(BILANCIERE - Vector((0, 0, 30)), BILANCIERE + Vector((0, 0, 30)), rt + 0.4, 32, 0.1)] + [asta(BILANCIERE + Vector((0, y, -30)), BILANCIERE + Vector((0, y, 30)), 2.2, 24, 0.1) for y in (-SCARTO, SCARTO)])
    dado = posa(esagono(q["chiave_registro"], -8, 0), (0, 0, 0))
    sottrai(dado, femmina(rt, st, -12, 4, -(BILANCIERE.z + 5.05 - a.z) + coda - FASE))
    posa(dado, b(BILANCIERE + Vector((0, 0, 5.05))), b((0, 0, -1)).to_track_quat("Z", "Y"))
    # Staffa che ferma le guaine.
    fz = [cavo(l, *(quote("cavo_freno_mano")[k] for k in c))[1] for l, c in ((1, ("lunghezza", "lunghezza_guaina")), (-1, ("lunghezza_sinistra", "lunghezza_guaina_sinistra")))]
    fermi = []
    for f in fz:
        s = blocco(f + Vector((6, 0, 16.5)), (22, 12, 1.4), 0.3)
        meno(s, [asta(f + Vector((0, 0, -20)), f + Vector((0, 0, 30)), 6.6, 32, 0.1)])
        fermi.append(s)
    pezzi = [(leva, "leva", ((0.06, 0.06, 0.065), 0.4, 0.45)), (manico, "manico", PLASTICA), (pulsante, "pulsante", ((0.2, 0.2, 0.2), 0, 0.4)), (supporto, "supporto", ZINCO), (perno, "perno", ACCIAIO),
             (occhio, "tirante", ZINCO), (spina, "spina", ACCIAIO), (bil, "bilanciere", ZINCO), (dado, "registro", ZINCO)]
    return finito(ID, pezzi + [(f, "fermo_" + n_, ZINCO) for f, n_ in zip(fermi, ("dx", "sx"))])


if __name__ == "__main__":
    genera(ID, crea)
