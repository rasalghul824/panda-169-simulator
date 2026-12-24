"""Cornice nera nel paraurti: foro del faretto, due lamelle, tre viti da davanti. In sede; la sinistra la specchia il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, AV, BAIA, FARETTO, IND, INCASSO, M, PLASTICA_NERA, QNB, VITI_CF, VITI_NB, Z_FARETTO, Z_ORECCHIE_NB, Vector, asta, filettato, finito, fondi, genera, guscio, lin, meno, quote, scatola, z_paraurti  # noqa: E402
from carrozzeria import DX, SU, piastra  # noqa: E402
from comune import interseca  # noqa: E402
from elettrico import tondo  # noqa: E402

ID = "cornice_fendinebbia"


def crea(variante="nuova"):
    q = quote(ID)
    s = q["spessore"]
    d0, d1, u0, u1 = BAIA
    corpo = guscio([[A(su, M + d, z_paraurti(d, su, INCASSO)) for su in lin(u0 - 4, u1 + 4, 14)] for d in lin(d0 - 4, d1 + 4, 40)], s, (20, 7, AV))
    # Contorno: un millimetro meno dell'apertura, angoli tondi.
    sagoma = [(x + (d0 + d1) / 2, y + (u0 + u1) / 2) for x, y in tondo(q["larghezza"] / 2, q["altezza"] / 2, 13.0, 5)]
    interseca(corpo, piastra(sagoma, (0, M, -760), DX, SU, 170, 0))
    d, su = FARETTO
    # Tubo attorno al faretto e colonnine dove si avvita da dietro.
    fondi(corpo, asta(A(su, M + d, Z_FARETTO - s + 0.6), A(su, M + d, Z_FARETTO + 10), QNB["diametro"] / 2 + 4, 64, 0.4))
    for p, _ in VITI_NB:
        fondi(corpo, asta(Vector((p.x, p.y, z_paraurti(p.y - M, -p.x, INCASSO) + 1.2)), Vector((p.x, p.y, Z_ORECCHIE_NB - 0.05)), 6.0, 24, 0.3))
    for p, _ in VITI_CF:                            # spianate sotto le teste
        fondi(corpo, asta(Vector((p.x, p.y, p.z + 0.05)), Vector((p.x, p.y, p.z + 0.6 + s)), 6.6, 24, 0.2))
    vuoti = [asta(Vector((p.x, p.y, p.z - 20)), p, 6.9, 32, 0) for p, _ in VITI_CF]
    vuoti += [asta(A(su, M + d, -760), A(su, M + d, -560), QNB["diametro"] / 2 + 0.8, 64, 0)]
    vuoti += [scatola(a, a + 17, M + 512, M + 590, -760, -600, 2) for a in (40, 65)]
    vuoti += [asta(p + AV * 20, p - AV * 20, quote("vite_autofilettante")["diametro_filetto"] / 2 + 0.4, 24, 0) for p, _ in VITI_CF]
    vuoti += [filettato(p, v, "vite_autofilettante") for p, v in VITI_NB]
    if variante != "nuova":
        vuoti.append(scatola(55, 67, M + 520, M + 580, -760, -600, 0))
    meno(corpo, vuoti)
    return finito(ID, [(corpo, "plastica", PLASTICA_NERA)])


if __name__ == "__main__":
    genera(ID, crea)
