"""Traversa di rinforzo: barra avvitata ai due puntoni, con sotto il traversino che porta i gommini bassi del radiatore. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import A, BARRA, FACCIA_BARRA, GIOCO, MEZZERIA, NERO_LAMIERA, PIOLI, P_Y0, P_Y1, RUGGINE, R_GOMMINO, SPESSORE_FLANGIA, SU, VITI_M10, Z_PIOLI, altro_lato, asta, dado_saldato, filettato, finito, fondi, foro, genera, meno, nella_gola, quote, scatola, somma  # noqa: E402
from raffreddamento import AV  # noqa: E402

ID = "traversa_rinforzo_ant"
BASSO = (-60.0, -14.0)                              # traversino sotto il radiatore


def crea(variante="nuova"):
    s = quote(ID)["spessore"]
    su0, su1, z0, z1 = BARRA
    ya, yb = altro_lato(P_Y1 + 5), P_Y1 + 5
    pieni, vuoti = [scatola(su0, su1, ya, yb, z0, z1, 3)], [scatola(su0 + s, su1 - s, ya - 5, yb + 5, z0 + s, z1 - s, 2)]
    for m in (P_Y0, P_Y1), (altro_lato(P_Y1), altro_lato(P_Y0)):        # distanziali verso i puntoni
        pieni.append(scatola(su0, su1, m[0] + 19, m[1] - 19, z1 - 1, FACCIA_BARRA - 1, 1))
        vuoti.append(scatola(su0 + s, su1 - s, m[0] + 19 + s, m[1] - 19 - s, z1 + 2, FACCIA_BARRA - SPESSORE_FLANGIA - 1, 0.5))
        pieni.append(scatola(su0, su1, m[0] - 5, m[1] + 5, FACCIA_BARRA - SPESSORE_FLANGIA, FACCIA_BARRA, 0.4))
    yc = [MEZZERIA - 300.0, MEZZERIA + 300.0]
    for y in yc:                                    # colonnine ai lati della massa radiante
        pieni.append(scatola(BASSO[0] + 4, su0 + 4, y - 17, y + 17, z0 + 3, z1 - 3, 1.5))
        vuoti.append(scatola(BASSO[0] + 8, su0 - 3, y - 17 + s, y + 17 - s, z0 + 3 + s, z1 - 3 - s, 1))
    pieni.append(scatola(*BASSO, yc[0] - 24, yc[1] + 60, z0, z1, 3))
    vuoti.append(scatola(BASSO[0] + s, BASSO[1] - s, yc[0] - 30, yc[1] + 70, z0 + s, z1 - s, 2))
    corpo = somma(pieni)
    meno(corpo, vuoti)
    # Barretta bassa: ci si avvita da sotto il paraurti. Posizioni di carrozzeria.py, importate qui per non creare un giro.
    from carrozzeria import QB_, SOSTEGNO, VITI_PB
    b0, b1, c0, c1, mezza = SOSTEGNO
    barra = scatola(b0, b1, MEZZERIA - mezza, MEZZERIA + mezza, c0, c1 + 1, 1.5)
    meno(barra, [scatola(b0 + s, b1 - s, MEZZERIA - mezza + s, MEZZERIA + mezza - s, c0 + s, c1 + 1 - s, 0.8)])
    fondi(corpo, barra)
    basse = [(p, v, "vite_paraurti", QB_["spessore"] + s + 2 * GIOCO) for p, v in VITI_PB]
    for v in basse:
        fondi(corpo, dado_saldato(*v))
    meno(corpo, [filettato(*v[:3]) for v in basse])
    # Mensola con i fori dei gommini, piegata sul traversino.
    a, c = nella_gola(2)
    fondi(corpo, scatola(a, c, yc[0] + 30, yc[1] + 58, z1 - 1.0, Z_PIOLI + 26, 0.3))
    fori = [foro(A((a + c) / 2, PIOLI[k][0].y, Z_PIOLI), SU, R_GOMMINO, 6) for k in (2, 3)]
    fori += [foro(p, AV, quote("vite_scocca_m10")["diametro_filetto"] / 2 + 0.6, 8) for p in VITI_M10]
    meno(corpo, fori)
    return finito(ID, [(corpo, "vernice", NERO_LAMIERA if variante == "nuova" else RUGGINE)])


if __name__ == "__main__":
    genera(ID, crea)
