"""Albero tra piantone e scatola sterzo, con due giunti cardanici. Nasce in sede, a ruote dritte.

Ogni parte che ruota per conto suo ha il suo materiale: il gioco le gira attorno al proprio asse.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import ACCIAIO, asta, b, finito, giro, meno, somma  # noqa: E402
from comune import posa  # noqa: E402
from giunti import crociera, forcella  # noqa: E402
from minuteria import FASE, ZINCO, femmina, genera, quote  # noqa: E402
from sterzo import ALBERO, GIUNTO_ALTO, GIUNTO_BASSO, PERNO_1, PERNO_2, PERNO_3, PERNO_4, PIANTONE, PIGNONE  # noqa: E402

ID = "albero_sterzo"
FUORI_ASSE = 10.0  # il bullone passa di fianco allo stelo, nella sua gola


def crea(variante="nuovo"):
    q, qv = quote(ID), quote("bullone_snodo_sterzo")
    rs = q["diametro_stelo"] / 2
    # Morsetto sul pignone.
    lato = PERNO_1
    asse = PIGNONE.cross(lato).normalized()  # il bullone
    m = GIUNTO_BASSO - PIGNONE * q["distanza_bullone"] + lato * FUORI_ASSE
    bassa = somma([forcella(q, GIUNTO_BASSO, -PIGNONE, PERNO_1, 52, 13), asta(m - asse * 13, m + asse * 13, 9, 40, 0.8)])
    r, p = qv["diametro_filetto"] / 2, qv["passo_filetto"]
    testa = m + asse * 13.05
    meno(bassa, [giro([(0, 23.5), (rs + 0.05, 23.5), (rs + 0.05, 70), (0, 70)], GIUNTO_BASSO, -PIGNONE),
                 posa(femmina(r, p, -40, -12.5, -qv["lunghezza"] + FASE), b(testa), b(asse).to_track_quat("Z", "Y")),
                 asta(m, m + asse * 30, r + 0.25, 40, 0.1)])
    mezzo = somma([forcella(q, GIUNTO_BASSO, ALBERO, PERNO_2, 60, q["diametro_albero"] / 2), forcella(q, GIUNTO_ALTO, -ALBERO, PERNO_3, 60, q["diametro_albero"] / 2),
                   asta(GIUNTO_BASSO + ALBERO * 50, GIUNTO_ALTO - ALBERO * 50, q["diametro_albero"] / 2 - 0.5, 48, 0.3)])
    ra = quote("piantone_sterzo")["diametro_albero"] / 2
    alta = meno(forcella(q, GIUNTO_ALTO, PIANTONE, PERNO_4, 56, 14.5), [giro([(0, 23.5), (ra + 0.05, 23.5), (ra + 0.05, 90), (0, 90)], GIUNTO_ALTO, PIANTONE)])
    grigio = ((0.30, 0.30, 0.31), 1.0, 0.45)
    return finito(ID, [(bassa, "forcella_pignone", grigio), (crociera(q, GIUNTO_BASSO, PERNO_1, PERNO_2), "crociera_bassa", ZINCO), (mezzo, "asta", ACCIAIO),
                       (crociera(q, GIUNTO_ALTO, PERNO_3, PERNO_4), "crociera_alta", ZINCO), (alta, "forcella_piantone", grigio)])


if __name__ == "__main__":
    genera(ID, crea)
