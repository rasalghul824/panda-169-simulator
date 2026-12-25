"""Traversa superiore: chiude in alto il vano radiatore, avvitata alle due colonne; il telaio alto porta serratura, griglia e paraurti. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import MONTANTE, NERO_LAMIERA, IND, SU, TRAVE, VITI_STAFFE, VITI_TRAVERSA, GIOCO, QSR, altro_lato, blocco, dado_saldato, filettato, finito, fondi, foro, genera, meno, quote, scatola, somma  # noqa: E402

ID = "traversa_superiore_ant"


def crea(variante="nuova"):
    q = quote(ID)
    s, t = q["spessore"], q["spessore_attacco"]
    su0, su1, z0, z1 = TRAVE
    a, c = altro_lato(MONTANTE[0]) + 6, MONTANTE[0] - 6
    corpo = scatola(su0, su1, a - 0.0, c, z0, z1, 2.5)
    meno(corpo, [scatola(su0 + s, su1 - s, a + s, c - s, z0 + s, z1 - s, 1.5)])
    for y0, y1 in ((c - 3, MONTANTE[1]), (altro_lato(MONTANTE[1]), a + 3)):
        fondi(corpo, scatola(su0, su0 + t, y0, y1, z0, z1, 0.4))
    # Telaio alto: tubo sotto il bordo del cofano, due gambe, lamiera della serratura. Usa posizioni di carrozzeria.py, importate qui per non creare un giro.
    from carrozzeria import GAMBE, LASTRA_S, M, QB_, QG, SU, TELAIO, TELAIO_Y, VITI_G, VITI_PA, VITI_S, QS, AV
    t0, t1, f0, f1 = TELAIO
    tubo = scatola(t0, t1, M - TELAIO_Y, M + TELAIO_Y, f0, f1, 1.5)
    meno(tubo, [scatola(t0 + s, t1 - s, M - TELAIO_Y + s, M + TELAIO_Y - s, f0 + s, f1 - s, 0.8)])
    for y0, y1, a0, a1 in ((M - GAMBE - 14, M - GAMBE + 14, f0 + 1, f1 - 1.7), (M + GAMBE - 14, M + GAMBE + 14, f0 + 1, f1 - 1.7), (M - 78, M + 78, *LASTRA_S)):
        if a0 == LASTRA_S[0]:                       # la lamiera si appoggia davanti ai due tubi, le gambe stanno in mezzo
            fondi(tubo, scatola(su1 - 14, t0 + 14, y0, y1, a0, a1, 0.4))
        else:
            fondi(tubo, scatola(su1 - 0.6, t0 + 0.6, y0, y1, a0, a1, 0.4))
    fondi(corpo, tubo)
    fronte = [(p, AV, "vite_carrozzeria_m6", QS["spessore"] + LASTRA_S[1] - LASTRA_S[0] + 2 * GIOCO) for p in VITI_S]
    fronte += [(p, SU, "vite_paraurti", QB_["spessore"] + s + 2 * GIOCO) for p, _ in VITI_PA]
    fronte += [(p, SU, "vite_autofilettante", QG["spessore"] + s + 2 * GIOCO) for p in VITI_G]
    # Linguette per i fari, una coppia per lato: in alto sul telaio, in basso sulla traversa.
    from carrozzeria import LINGUA_ALTA, LINGUA_BASSA, S_ORECCHIA, VITI_F
    from mathutils import Vector
    for l0, l1, y0, y1, za, zb in (LINGUA_ALTA, LINGUA_BASSA):
        for ya, yb in ((y0, y1), (altro_lato(y1), altro_lato(y0))):
            fondi(corpo, scatola(l0, l1, ya, yb, za, zb, 0.3))
    for (p, v), lingua in zip(VITI_F[:2], (LINGUA_ALTA, LINGUA_BASSA)):
        fronte += [(c, v, "vite_carrozzeria_m6", S_ORECCHIA + lingua[1] - lingua[0] + 2 * GIOCO) for c in (p, Vector((p.x, altro_lato(p.y), p.z)))]
    from aria import QP, VITE_PRESA                 # presa d'aria del filtro
    fronte.append((VITE_PRESA, SU, "vite_filtro_aria", QP["spessore"] + s + 2 * GIOCO))
    viti = [(p, IND, "vite_scocca_m6", QSR["spessore"] + s + 2 * GIOCO) for p in VITI_STAFFE] + fronte
    for v in viti:
        fondi(corpo, dado_saldato(*v))
    vuoti = [filettato(*v[:3]) for v in viti] + [foro(p, SU, quote("vite_scocca_m8")["diametro_filetto"] / 2 + 0.6, 8) for p in VITI_TRAVERSA]
    meno(corpo, vuoti)
    if variante != "nuova":                         # colpo da parcheggio: la faccia davanti rientra
        ym = (a + c) / 2 + 90
        for k in range(5):
            meno(corpo, [blocco((-(su0 + su1) / 2, ym + 22 * (k - 2), z0), (9, 7, 0.9 - 0.15 * abs(k - 2)), 0)])
    return finito(ID, [(corpo, "vernice", NERO_LAMIERA)])


if __name__ == "__main__":
    genera(ID, crea)
