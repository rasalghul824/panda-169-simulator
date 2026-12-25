"""Motorino del tergilunotto (N16): riduttore nella finestra del portellone, albero che esce sotto il lunotto, gommino. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from portellone_comune import ASSE_T, FILETTO_T, MOTORE_T, SPINA_N16, S_ORECCHIA, VITI_TERGI, borchia, nel_piano  # noqa: E402
from porte import A, AV, GIOCO, M, asta, finito, fondi, foro, genera, meno, quote, scatola  # noqa: E402
from auto import ACCIAIO, ALLUMINIO, GOMMA, giro  # noqa: E402
from elettrico import terna_porta, tondo  # noqa: E402
from minuteria import gambo  # noqa: E402

ID = "motorino_tergilunotto"
SPORGE = 8.0                                        # filetto oltre il mozzo del braccio


def crea(variante="nuovo"):
    q = quote(ID)
    s0, s1, d0, d1, z0, z1 = MOTORE_T
    cassa = scatola(s0, s1, M + d0, M + d1, z0, z1, 4.0)
    for su, d in VITI_TERGI:
        z = borchia(su, d) - GIOCO
        dentro_d, dentro_su = max(d0 + 6.0, min(d1 - 6.0, d)), max(s0 + 6.0, su)
        a, b = sorted((d, dentro_d))
        fondi(cassa, scatola(su - 9.0, dentro_su + 9.0, M + a - 9.0, M + b + 9.0, z - S_ORECCHIA, z, 0.4))
        meno(cassa, [foro(A(su, M + d, z), AV, 3.4, 8)])
    fondi(cassa, terna_porta(SPINA_N16, AV).lastra(tondo(10.6, 5.1, 1.2, 3), -9.0, 0, 0.3))
    meno(cassa, [asta(nel_piano(0, 0, -34.0), nel_piano(0, 0, 20.0), 5.7, 40, 0)])
    r = q["diametro_motore"] / 2
    motore = giro([(0, 0.05), (r, 0.05), (r, 74), (r - 4, 82), (6, 82), (6, 87), (0, 87)], A(798.0, M + d0, 2721.0 + r), (0, -1, 0), 48)
    # Albero: grosso fin sotto il mozzo, poi liscio, in cima il filetto del dado.
    fino = FILETTO_T - 6.0
    albero = giro([*gambo(4.0, 1.25, SPORGE), (3.9, 0.4), (3.9, fino), (0, fino), (0, -SPORGE)], nel_piano(0, 0, FILETTO_T), -ASSE_T, 48)
    fondi(albero, asta(nel_piano(0, 0, -33.5), nel_piano(0, 0, 8.9), 5.5, 40, 0.3))
    gommino = giro([(5.65, -4), (9.8, -4), (9.8, 3.3), (13, 3.6), (12, 5.6), (7, 7.5), (5.65, 7.5)], nel_piano(0, 0, 0), ASSE_T, 48)
    fermo = variante != "nuovo"
    return finito(ID, [(cassa, "cassa", ALLUMINIO), (motore, "motore", ((0.35, 0.35, 0.36), 0.9, 0.4) if not fermo else ((0.27, 0.15, 0.08), 0.5, 0.85)), (albero, "albero", ACCIAIO if not fermo else ((0.30, 0.16, 0.08), 0.4, 0.9)), (gommino, "gommino", GOMMA)])

if __name__ == "__main__":
    genera(ID, crea)
