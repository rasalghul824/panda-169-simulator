"""Collettore di aspirazione in plastica: flangia, quattro condotti, polmone. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ASPIRAZIONI, ATTACCO_DEPRESSIONE, ATTACCO_VAPORI, DX, FARFALLA, IND, K43, P, PIEDI_FILTRO, PLASTICA, POLMONE, PORTO, SOTTO_TESTA, SU, VITE_K43, VERSO_DEPRESSIONE, VITI_ASPIRAZIONE, box, cil, filettato, fondi, foro, giro, meno, parete, passante, pezzo, scatola, sottrai, tubo_cavo  # noqa: E402
from auto import bocchettone  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "collettore_aspirazione"


def crea(variante="nuovo"):
    q = quote(ID)
    r, rp, S = q["diametro_condotti"] / 2, q["diametro_polmone"] / 2, SOTTO_TESTA
    flangia = parete(box(-135, S + 5, 135, S + 60).buffer(-5).buffer(5), 63.05, 75, 0.8)
    linea = lambda y, z0: [P(PORTO, y, z0), P(PORTO, y, 104), P(S + 58, y * 0.96, 138), P(S + 100, y * 0.96, 138)]  # noqa: E731
    o = flangia
    for y in ASPIRAZIONI:
        fondi(o, tubo_cavo(linea(y, 70), r + 3))
        fondi(o, cil(P(PORTO, y, 84), SU, 0, 24, 10, 32, 0.6))
    fondi(o, giro([(0, -147), (rp - 12, -147), (rp - 3, -143), (rp, -134), (rp, 104), (rp - 4, 110), (rp - 14, 113), (0, 113)], POLMONE, DX, 64))
    fondi(o, cil(P(-POLMONE.x, FARFALLA.y, POLMONE.z), SU, 0, -FARFALLA.x + POLMONE.x - 0.02, 40, 64, 0.6))      # bocca per il corpo farfallato
    for y in (-75.0, -25.0, 25.0, 75.0):
        fondi(o, giro([(rp - 5, y - 1.5), (rp + 2.5, y - 1.5), (rp + 2.5, y + 1.5), (rp - 5, y + 1.5)], POLMONE, DX, 64))
    # Attacco rapido per i vapori della benzina.
    fondi(o, giro([(0, -4), (8, -4), (7, 2), (0, 2)], ATTACCO_VAPORI, SU, 32))
    fondi(o, giro(bocchettone(8.0, 22.0), ATTACCO_VAPORI, SU, 32))
    # Presa per il servofreno.
    fondi(o, giro([(0, -5), (12, -5), (10, 2), (0, 2)], ATTACCO_DEPRESSIONE, VERSO_DEPRESSIONE, 32))
    fondi(o, giro(bocchettone(11.0, 22.0), ATTACCO_DEPRESSIONE, VERSO_DEPRESSIONE, 32))
    # Piano d'appoggio del sensore di pressione.
    fondi(o, scatola(-K43.x - 9, -K43.x, K43.y - 22.4, K43.y + 22.4, K43.z - 13, K43.z + 13, 0.8))
    vuoti = [cil(FARFALLA, SU, -30, 8, 21, 64, 0.1), giro([(0, -144), (rp - 14, -144), (rp - 5, -141), (rp - 3, -133), (rp - 3, 103), (rp - 15, 110), (0, 110)], POLMONE, DX, 64)]
    vuoti += [tubo_cavo(linea(y, 55), r) for y in ASPIRAZIONI] + [cil(P(PORTO + 6, y, 84), SU, 0, 40, 6.6, 32, 0.1) for y in ASPIRAZIONI]
    vuoti += [passante(P(u, y, 75), IND, 4.3, -10, 30) for u, y in VITI_ASPIRAZIONE]
    vuoti.append(cil(ATTACCO_VAPORI, SU, -8, 25, 2.5, 24, 0.1))
    vuoti.append(cil(ATTACCO_DEPRESSIONE, VERSO_DEPRESSIONE, -9, 25, 3.8, 24, 0.1))
    meno(o, vuoti)
    p = K43 + DX * -VITE_K43
    fondi(o, cil(p, SU, -11.5, -1.5, 5, 32, 0.4))
    q43 = quote("sensore_pressione")
    meno(o, [foro(q43, p, SU, 8.5), cil(K43, SU, -20, 3, q43["diametro_becco"] / 2 + 0.15, 40, 0.1)])
    # Due piedi per la scatola del filtro dell'aria.
    for p in PIEDI_FILTRO:
        fondi(o, cil(p, SU, -POLMONE.x - 14 + p.x, -0.05, 7.0, 32, 0.4))
        fondi(o, scatola(-POLMONE.x - 12, -POLMONE.x + 30, p.y - 3, p.y + 3, POLMONE.z + 20, p.z, 0.4))
    meno(o, [filettato("vite_filtro_aria", p + SU * 4.05, SU, 2.0, 18.0) for p in PIEDI_FILTRO])
    if variante != "nuovo":
        sottrai(o, scatola(S + 132, S + 150, -22, 13, 137.4, 138.4, 0))
    return pezzo(ID, [(o, "plastica", PLASTICA)])


if __name__ == "__main__":
    genera(ID, crea)
