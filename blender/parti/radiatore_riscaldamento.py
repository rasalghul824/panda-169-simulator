"""Radiatore del riscaldamento: massa radiante, vaschetta coi due attacchi, flangia. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from aria import A, ALLUMINIO, AV, DAVANTI_SERBATOIO, DX, D_TUBO, GIOCO, IND, PLASTICA_NERA, RH, RS, RSU, RY, RZ, SU, SU_TUBI, VITE_TUBI, Y_FLANGIA, Y_TUBI, Z_PIASTRA, asta, blocco, filettato, finito, fondi, genera, meno, piastra, quote, scatola  # noqa: E402

ID = "radiatore_riscaldamento"


def crea(variante="nuovo"):
    q = quote(ID)
    y0, y1 = RY
    s0, s1, z0, z1 = RSU - RH / 2, RSU + RH / 2, RZ - RS / 2, RZ + RS / 2
    # Massa radiante: blocco con le file di alette tagliate da entrambe le facce.
    massa = scatola(s0, s1, y0 + 0.05, y1, z0, z1, 0.3)
    passo = q["passo_alette"]
    pettine = [(z, s) for z in (0,) for s in (0,)]
    for z in (z0, z1):
        pettine = [(y0 + 6, -20.0)]
        for k in range(int((y1 - y0 - 12) / passo)):
            y = y0 + 6 + passo * k
            pettine += [(y + 0.25 * passo, -20.0), (y + 0.25 * passo, 15.0), (y + 0.85 * passo, 15.0), (y + 0.85 * passo, -20.0)]
        pettine += [(y1 - 6, -20.0), (y1 - 6, -24.0), (y0 + 6, -24.0)]
        verso = IND if z == z0 else AV
        meno(massa, [piastra(pettine, A(s0 + 5, 0, z), DX, verso, 0.01, 0)] if False else [_pettine(pettine, z, verso, s0 + 5 + 37.5 * k, s0 + 5 + 37.5 * k + 32.5) for k in range(4)])
    fuori = scatola(s0 - 7, s1 + 7, *Y_FLANGIA, z0 - 4, z1 + 4, 0.4)
    t = q["spessore_vaschetta"]
    fondi(fuori, scatola(s0 + 2, s1 - 2, Y_FLANGIA[0] - 27, Y_FLANGIA[0] + 1, DAVANTI_SERBATOIO, z1 - 1, 3.0))
    c = [A(su, Y_TUBI, DAVANTI_SERBATOIO) for su in SU_TUBI]
    fondi(fuori, asta(A(-VITE_TUBI.x, Y_TUBI, Z_PIASTRA[1] + GIOCO), A(-VITE_TUBI.x, Y_TUBI, DAVANTI_SERBATOIO + 9), 6.5, 32, 0.3))
    for p in c:
        fondi(fuori, asta(p + AV * (DAVANTI_SERBATOIO - Z_PIASTRA[1] - GIOCO), p + IND * 6, D_TUBO / 2 + 3.0, 40, 0.3))
    interno = scatola(s0 + 2 + t, s1 - 2 - t, Y_FLANGIA[0] - 27 + t, y0 - 0.5, DAVANTI_SERBATOIO + t, z1 - 1 - t, 1.5)
    vuoti = [scatola(RSU - 1.2, RSU + 1.2, Y_FLANGIA[0] - 30, y0 + 5, DAVANTI_SERBATOIO + 2, z1 - 3, 0)]        # setto: mandata da una parte, ritorno dall'altra
    meno(interno, vuoti)
    meno(fuori, [interno] + [asta(p + AV * 10, p + IND * 5, D_TUBO / 2 + 0.1, 40, 0.1) for p in c] + [filettato(VITE_TUBI, AV, "vite_riscaldatore")])
    perde = variante != "nuovo"
    return finito(ID, [(massa, "alette", ALLUMINIO if not perde else ((0.36, 0.52, 0.42), 0.5, 0.7)), (fuori, "vaschetta", PLASTICA_NERA)])


def _pettine(punti, z, verso, s0, s1):
    """Tante fessure in una volta: contorno (y, profondita') estruso in altezza."""
    p = [(y, d) for y, d in punti]
    o = piastra(p, A(s0 if DX.cross(verso).dot(SU) > 0 else s1, 0, z), DX, verso, s1 - s0, 0)
    return o


if __name__ == "__main__":
    genera(ID, crea)
