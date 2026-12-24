"""Scatola del riscaldatore intera, da tagliare in due: camera del radiatore, presa d'aria, chiocciola della ventola. Sagome ipotizzate, disposizione dai disegni Fiat."""
import math

from aria import A, ASSE_V, ATTACCHI, AV, BOCCA_ALTA, BOCCA_CENTRO, BOCCA_PIEDI, CASSA, CHIOCCIOLA, CONDOTTO, DENTRO, DX, FUORI, GIOCO, LINGUETTE, PERNO_ALTO, PERNO_M, PERNO_PIEDI, PERNO_R, PRESA_AB, RESISTENZA, SOGLIA, SPACCO, SU, SU_ATTACCHI, SX, T, VANO, VITI_RESISTENZA, VITI_RIPARO, VITI_SCATOLA, VITI_VENTOLA, Y_LEVE, asta, filettato, fondi, foro, meno, quote, scatola

PERNO = 3.0         # raggio dei perni degli sportelli


def dentro(c, t=T):
    return (c[0] + t, c[1] - t, c[2] + t, c[3] - t, c[4] + t, c[5] - t)


def meta(destra):
    s0, s1, y0, y1, z0, z1 = CASSA
    rc, c0, c1 = CHIOCCIOLA
    v0, v1, w0, w1 = VANO
    asse = lambda y: A(ASSE_V[0], y, ASSE_V[1])  # noqa: E731
    corpo = scatola(*CASSA, 5.0)
    if destra:
        fondi(corpo, scatola(*PRESA_AB, 4.0))
        fondi(corpo, asta(asse(c0), asse(c1), rc, 96, 1.0))
        fondi(corpo, scatola(376.0, ASSE_V[0], c0 + 0.4, c1 - 0.4, 350.6, 447.6, 1.0))
        fondi(corpo, scatola(*CONDOTTO, 1.0))
    vuoti = [scatola(*dentro(CASSA), 1.5)]
    if destra:
        # La parete tra camera e presa d'aria e' quella della camera; il condotto la attraversa.
        vuoti += [scatola(PRESA_AB[0] + T, PRESA_AB[1] - T, y1 + 0.5, c0 - 0.5, PRESA_AB[4] + T, PRESA_AB[5] - T, 1.0), asta(asse(c0 + 2.0), asse(c1 - T), rc - T, 96, 0.3),
                  scatola(376.0 + T, ASSE_V[0], c0 + 2.5, c1 - T - 0.4, 350.5 + T, 447.5 - T, 0.5), scatola(CONDOTTO[0] + T, CONDOTTO[1] - T, y1 - 8, c0 + 8, 350.7 + T, 447.0 - T, 0.5),
                  asta(asse(c0 - 5), asse(c0 + 6), 48.0, 64, 0.1), asta(asse(c1 - 8), asse(c1 + 5), 64.0, 64, 0.1),
                  scatola(FUORI[2], FUORI[3], FUORI[0], FUORI[1], PRESA_AB[4] - 5, PRESA_AB[4] + 8, 0), scatola(PRESA_AB[1] - 8, PRESA_AB[1] + 5, DENTRO[0], DENTRO[1], DENTRO[2], DENTRO[3], 0),
                  scatola(-RESISTENZA.x - 22, -RESISTENZA.x + 22, c1 - 8, c1 + 5, RESISTENZA.z - 13, RESISTENZA.z + 13, 0)]
    else:
        vuoti += [scatola(v0, v1, y0 - 5, y0 + 6, w0, w1, 0)]
    meno(corpo, vuoti)
    # Guide del radiatore: chiudono sotto e sopra, cosi' l'aria passa solo attraverso.
    interne = [scatola(s0 + 1, v0, y0 + 0.5, y1 - 0.5, w0 - 3, w1 + 3, 0), scatola(v1, v1 + 3.0, y0 + 0.5, y1 - 0.5, w0 - 1, w1 + 3.4, 0), scatola(SOGLIA, s1 - 1, y0 + 0.5, y1 - 0.5, PERNO_M[1] - 1.5, PERNO_M[1] + 1.5, 0)]
    for o in interne:
        fondi(corpo, o)
    if destra:
        fondi(corpo, scatola(RESIDUO[0], RESIDUO[1], y1 - 6.0, y1 - 1.0, w0 - 2.4, w1 + 2.4, 0))      # fondo del vano
        for p, v in VITI_RESISTENZA:
            fondi(corpo, asta(p - DX * 3.5, p - DX * 15.0, 5.0, 24, 0.3))
    else:
        # Incavo dietro: in terza il pomello del cambio arriva fin qui.
        fondi(corpo, scatola(453.0, 503.0, -713.0, -644.0, 545.0, z1 - 1.0, 0))
        meno(corpo, [scatola(456.0, 500.0, -710.0, -647.0, 548.0, z1 + 12, 0)])
        for p, v in VITI_RIPARO:
            fondi(corpo, asta(p - SX * 2.65, p - SX * 14.0, 5.2, 24, 0.3))
        # Borchie dove la traversa della plancia regge la scatola.
        for y, z in ATTACCHI:
            fondi(corpo, asta(A(s1 - 1.0, y, z), A(SU_ATTACCHI, y, z), 7.5, 32, 0.3))
    # Finestre: parabrezza sopra, bocchette e piedi dietro. Un collarino attorno a ognuna.
    a0, a1, b0, b1 = BOCCA_ALTA
    finestre = [scatola(s1 - 8, s1 + 10, a0, a1, b0, b1, 0)]
    collari = [scatola(s1 - 1, s1 + 8, a0 - T, a1 + T, b0 - T, b1 + T, 0.4)]
    for m0, m1, n0, n1 in (BOCCA_CENTRO, BOCCA_PIEDI):
        finestre.append(scatola(n0, n1, m0, m1, z1 - 12, z1 + 20, 0))
        collari.append(scatola(n0 - T, n1 + T, m0 - T, m1 + T, z1 - 1, z1 + 10, 0.4))
    n0, n1, m0, m1 = BOCCA_CENTRO[2], BOCCA_CENTRO[3], BOCCA_CENTRO[0], BOCCA_CENTRO[1]
    collari.append(scatola(n0 - 1.6, n1 + 1.6, m0 - 1.6, m1 + 1.6, z1 - 7.4, z1 - 0.7, 0))       # battuta per lo sportello alto
    for o in collari:
        fondi(corpo, o)
    meno(corpo, finestre)
    perni = [PERNO_M, PERNO_ALTO, PERNO_PIEDI]
    # Ogni perno gira in due occhi: uno passante a sinistra, uno cieco a destra.
    meno(corpo, [asta(A(su, y0 - 8, z), A(su, y1 - 1.6, z), PERNO + 0.25, 32, 0.1) for su, z in perni])
    if destra:
        meno(corpo, [asta(A(PERNO_R[0], y1 - 1.2, PERNO_R[1]), A(PERNO_R[0], c0 + 6, PERNO_R[1]), PERNO + 0.25, 32, 0.1)])
    # Linguette attorno allo spacco, poi il taglio.
    for su, z in LINGUETTE:
        fuori = 0 if z < z1 else 1
        if fuori:
            fondi(corpo, scatola(su - 8, su + 8, SPACCO - 5, SPACCO + 12, z1 - 1.0, z + 7, 0.3))
        else:
            fondi(corpo, scatola(min(su - 7, s1 - 1), max(su + 7, s1 - 1), SPACCO - 5, SPACCO + 12, z - 8, z + 8, 0.3) if su > s1 else scatola(su - 7, s0 + 1.0, SPACCO - 5, SPACCO + 12, z - 8, z + 8, 0.3))
    if destra:
        meno(corpo, [scatola(200, 900, -900, SPACCO, 200, 700, 0)])
        meno(corpo, [filettato(p, v, "vite_riscaldatore") for p, v in VITI_SCATOLA + VITI_VENTOLA + VITI_RESISTENZA])
    else:
        meno(corpo, [scatola(200, 900, SPACCO - GIOCO, -300, 200, 700, 0)])
        meno(corpo, [foro(p, v, quote("vite_riscaldatore")["diametro_filetto"] / 2 + 0.4, 8) for p, v in VITI_SCATOLA] + [filettato(p, v, "vite_riscaldatore") for p, v in VITI_RIPARO] + [filettato(A(SU_ATTACCHI + 2.6, y, z), SU, "vite_plancia") for y, z in ATTACCHI])
    return corpo


RESIDUO = (CASSA[0] + 1.0, VANO[1] + 1.0)
