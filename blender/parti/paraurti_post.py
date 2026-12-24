"""Paraurti posteriore: pelle, labbro sopra e sotto avvitati alla coda, una linguetta per lato. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from porte import A, AV, CODA, GIOCO, GIU, IND, M, RUOTA_P, SOTTO_P, SU, SU_P, S_P, TINTA, VITI_P_POST, Vector, asta, dado_saldato, filettato, finito, fondi, foro, genera, giro_post, guscio, lin, meno, pelle, scatola, specchio  # noqa: E402

ID = "paraurti_post"


def crea(variante="buono"):
    righe = []
    for d, z in giro_post():
        dietro = max(0.0, min(1.0, (z - 2690.0) / 90.0))
        r = []
        for su, dentro in [(SU_P, 2.0 + 62.0 * dietro), (SU_P, 2.0 + 20.0 * dietro), (SU_P, 5.0), (SU_P - 3.0, 1.5)] + [(su, 0.0) for su in lin(SU_P - 8.0, SOTTO_P + 9.0, 18)] + [(SOTTO_P + 3.0, 1.5), (SOTTO_P, 5.0), (SOTTO_P, 2.0 + 40.0 * dietro), (SOTTO_P, 2.0 + 118.0 * dietro)]:
            giu = 12.0 * ((su - 380.0) / 200.0) ** 2 * (0.3 + 0.7 * dietro)
            t = dentro + giu
            k = min(1.0, d / 745.0) ** 4            # indietro in mezzeria, di lato ai fianchi
            r.append(A(su, M + d - t * k, z - t * (1 - k)))
        righe.append(r)
    altra = [[Vector((p.x, 2 * M - p.y, p.z)) for p in r] for r in righe[:0:-1]]
    o = guscio(altra + righe, S_P, (len(altra), 14, IND))
    z, su, r = RUOTA_P
    meno(o, [asta(A(su, -1700.0, z), A(su, 300.0, z), r, 160, 0.1)])
    p = VITI_P_POST[1][0]
    viti = []
    for q in (p, specchio(p)):
        s = 1 if q.y > M else -1
        ext = M + s * (pelle(2650.0, 330.0) - M - 2.0)
        y = sorted((q.y - s * 12.0, ext))
        fondi(o, scatola(300.0, 344.0, *y, CODA[1] + GIOCO, CODA[1] + GIOCO + 3.0, 0.4))
        fondi(o, asta(q + IND * 7.3, q + IND * 24.0, 8.0, 32))
        viti.append((q, AV))
    meno(o, [filettato(q, v, "vite_paraurti_post") for q, v in viti])
    for (q, v) in (VITI_P_POST[0], VITI_P_POST[2]):
        meno(o, [foro(w, v, 3.6, 12) for w in (q, specchio(q))])
    if variante != "buono":                         # crepa in un angolo
        meno(o, [scatola(150.0 + 45 * k, 197.0 + 45 * k, M + 470.0 + 9 * (k % 2), M + 473.5 + 9 * (k % 2), 2700.0, 2900.0, 0) for k in range(5)])
    return finito(ID, [(o, "carrozzeria", TINTA)], 40)


if __name__ == "__main__":
    genera(ID, crea)
