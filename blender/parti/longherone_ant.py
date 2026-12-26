"""Puntone: fine del longherone davanti alla ruota, con la colonna che porta la traversa superiore. In sede, lato destro; il sinistro prosegue sotto ABS e batteria. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import A, AV, FINE_SX, FLANGIA, GIOCO, MONTANTE, PIEDE_B, P_SU0, P_SU1, P_Y0, P_Y1, P_Z0, P_Z1, QT, SOPRA, SU, SU_MONTANTE, VERNICE, VITI_M10, VITI_TRAVERSA, Vector, altro_lato, dado_saldato, filettato, finito, fondi, foro, genera, meno, quote, scatola, somma  # noqa: E402

ID = "longherone_ant"


def crea(variante="nuovo", sinistra=False):
    s = quote(ID)["spessore"]
    e = s * 0.5
    y0, y1, z0, z1 = MONTANTE
    # Davanti basso, poi sale: scatolati fusi insieme, svuotati dopo con lo stesso percorso.
    pieni = [scatola(P_SU0, P_SU1, P_Y0, P_Y1, P_Z0, P_Z1, 2), scatola(P_SU1 - 15, SOPRA, -244, P_Y1 - 0.7, -360, P_Z1 + 0.9, 2)]
    vuoti = [scatola(P_SU0 + s, P_SU1 - s, P_Y0 + s, P_Y1 - s, P_Z0 + s, P_Z1 - s, 1), scatola(P_SU1 - 15 + s, SOPRA - s, -244 + s, P_Y1 - 0.7 - s, -360 + s, P_Z1 + 0.9 - s, 1)]
    if sinistra:
        pieni.append(scatola(175, SOPRA - 0.03, -306, -230, -302, FINE_SX, 2))
        vuoti.append(scatola(175 + s, SOPRA - s - 0.3, -306 + s, -230 - s, -302 + s, FINE_SX - s, 1))
    corpo = somma(pieni)
    meno(corpo, [somma(vuoti)])
    # Flangia davanti, mensola e colonna fino alla traversa superiore.
    fondi(corpo, scatola(60, 250, P_Y0 - 5, P_Y1 + 5, FLANGIA, P_Z0 + e, 0.4))
    fondi(corpo, scatola(P_SU1 - e, P_SU1 + 3, y0 - 1.3, P_Y1 - 1.7, z0 - 1.1, FLANGIA + 1.3, 0.4))
    colonna = scatola(P_SU1 + 1, SU_MONTANTE, y0, y1, z0, z1, 1.5)
    meno(colonna, [scatola(P_SU1 + 6, SU_MONTANTE - s, y0 + s, y1 - s, z0 + s, z1 - s, 1)])
    fondi(corpo, colonna)
    viti = [(p, AV, "vite_scocca_m10", 2.5 + 2.9 + 2 * GIOCO) for p in VITI_M10[:2]] + [(p, SU, "vite_scocca_m8", QT["spessore_attacco"] + s + 2 * GIOCO) for p in VITI_TRAVERSA[:2]]
    if sinistra:
        di_qua = lambda p: Vector((p.x, altro_lato(p.y), p.z))  # noqa: E731
        viti += [(di_qua(p), SU, "vite_scocca_m8", quote("supporto_batteria")["spessore"] + s + 2 * GIOCO) for p in PIEDE_B]
    if not sinistra:                                 # le due viti del serbatoio lavavetri
        from tergi import VITI_SERBATOIO
        from scocca import DX
        viti += [(p, DX, "vite_lavavetri", 3.0 + s + 2 * GIOCO) for p in VITI_SERBATOIO]
    for v in viti:
        fondi(corpo, dado_saldato(*v))
    meno(corpo, [filettato(*v[:3]) for v in viti])
    return finito(ID, [(corpo, "vernice_scocca", VERNICE)])


if __name__ == "__main__":
    genera(ID, crea)
