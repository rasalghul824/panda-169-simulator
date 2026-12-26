"""Portellone nudo, coi dadi e le mensoline di serratura, tergilunotto e molle a gas. In sede, chiuso."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import portellone_comune as T  # noqa: E402
from auto import giro  # noqa: E402
from minuteria import gambo  # noqa: E402
from porte import A, AV, Dietro, IND, M, TINTA, contorno_portellone, finito, foro, genera, meno, quote, ritaglio, scatolato, tondo, GIOCO, box, asta, dado_saldato, filettato, finestra_portellone, fondi, scatola, specchio  # noqa: E402

ID = "portellone"


def crea(variante="buono"):
    s = quote(ID)["spessore"]
    f = finestra_portellone()
    o = scatolato(Dietro, contorno_portellone(), 40.0, s, [(f.buffer(18.0), 7.0)], [f], (contorno_portellone().buffer(-12.0), 12.0))
    # Due fori di lavoro ai lati; in mezzo resta lamiera per serratura e tergilunotto.
    for a, b in ((-430.0, -100.0), (100.0, 430.0)):
        meno(o, [ritaglio(Dietro, tondo(box(a, 660.0, b, 815.0), 25.0), 36.0, 52.0)])
    s0, s1, d0, d1 = T.FORO_T
    meno(o, [ritaglio(Dietro, tondo(box(d0, s0, d1, s1), 8.0), 36.0, 52.0)])
    s0, s1, d0, d1, z0, z1 = T.INTAGLIO
    meno(o, [scatola(s0, s1, M + d0, M + d1, z0, z1, 0)])
    # Borchie piane coi dadi saldati, mensoline delle molle a gas, passaggi di albero e fili.
    viti = []
    for su, d in T.VITI_SERR_P + T.VITI_TERGI + T.VITI_PAN + T.VITI_F40:
        fondi(o, asta(A(su, M + d, T.borchia(su, d)), A(su, M + d, T.dentro(su, d) + s * 0.6), 9.0, 40, 0.2))
        viti.append((T.sotto_testa(su, d), AV, "vite_portellone", T.STRETTO))
    s0, s1, d0, d1 = T.MENSOLA_MP
    z0 = T.ATTACCO_P.z - 15.0
    for lato in (1, -1):
        y = lambda a, b: sorted((M + lato * a, M + lato * b))  # noqa: E731, B023
        fondi(o, scatola(s0, s1, *y(d0, d1), z0, T.dentro(s0, d1) + 0.4, 0.8))
        meno(o, [scatola(s0 + 2.0, s1 - 2.0, *y(d0 + 2.0, d1 - 2.0), z0 + 2.0, T.dentro(s1, d1) - 1.5, 0.2)])
        p = T.ATTACCO_P - T.DX * T.SFERA
        viti.append((p if lato > 0 else specchio(p), T.DX * lato, "perno_molla_gas", 2.0))
    for v in viti:
        fondi(o, dado_saldato(*v))
    meno(o, [filettato(*v[:3]) for v in viti])
    meno(o, [asta(T.nel_piano(0, 0, -20.0), T.nel_piano(0, 0, 20.0), 10.0, 40, 0), foro(T.PASSA_P[1], IND, 9.0, 4), foro(T.PASSA_T[1], IND, 9.0, 4)])
    a0, a1, m = T.ACCESSO_U                         # ugello del lavalunotto: foro e apertura per le dita dietro il terzo stop
    meno(o, [ritaglio(Dietro, box(-m, a0, m, a1), 36.0, 52.0), foro(A(T.UGELLO_P, M, T.z_portellone(T.UGELLO_P, 0.0)), IND, 3.9, 4)])
    # Prigionieri delle cerniere, sul gradino in cima.
    q = quote("dado_portellone")
    r = q["diametro_filetto"] / 2
    from superfici import SU
    for p in [*T.PRIGIONIERI, *map(specchio, T.PRIGIONIERI)]:
        fino = T.S_CERNIERA + 1.8
        fondi(o, giro([*gambo(r, q["passo_filetto"], T.SPORGE_PRIG), (r - 0.1, 0.4), (r - 0.1, fino), (0, fino), (0, -T.SPORGE_PRIG)], p, -SU, 32))
    # Lamiera di fuori: viti e pulsante del maniglione, luci della targa. Di dentro: bottoni del pannello, filo del terzo stop.
    for su, d in T.VITI_MAN:
        p = T.vite_maniglia(su, d) + IND * GIOCO
        fondi(o, asta(p, p + IND * 1.4, 8.5, 32, 0))
    fuori = [foro(A(su, M + d, T.z_portellone(su, d)), IND, 3.4, 6) for su, d in T.VITI_MAN]
    l0, l1, d, _, _ = T.LUCE_T
    fuori += [scatola(l0 - 0.5, l1 + 0.5, M + k * d - 35.8, M + k * d + 35.8, 2794.0, 2820.0, 0) for k in (-1, 1)]
    fuori.append(scatola(748.0, 766.0, M + 35.0, M + 55.0, 2794.0, 2820.0, 0))
    meno(o, fuori + [foro(A(su, M + d, T.dentro(su, d)), IND, 2.95, 5) for su, d in T.BOTTONI] + [foro(T.FORO_F40, IND, 4.0, 5)])
    if variante != "buono":                         # ruggine sotto il vetro
        meno(o, [foro(A(842.0 + 6 * (k % 2), M - 160.0 + 13.3 * k, 2790.0), IND, 10.5 - 1.3 * abs(k - 3), 60) for k in range(7)])
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
