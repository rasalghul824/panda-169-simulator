"""Fili del portellone: innesto e tratto fino al soffietto, che restano sulla scocca; fascio accanto al lunotto e spine di tergilunotto e serratura. In sede. Il soffietto lo disegna il gioco."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from fili_porta import fascio, spina  # noqa: E402
from portellone_comune import INNESTO_P, PASSA_P, FORO_F40, SPINA_F40, SPINA_I33, SPINA_MAN, SPINA_N16, SPINA_N57, SPINA_TARGA, dentro, nel_montante  # noqa: E402
from porte import A, AV, IND, M, asta, finito, fondi, genera, scatola  # noqa: E402
from auto import morbida, tubo  # noqa: E402
from elettrico import GRIGIO, NASTRO, presa  # noqa: E402

ID = "cablaggio_portellone"


def crea(variante="buono"):
    p = INNESTO_P
    innesto = scatola(1158.0, 1180.0, p.y - 12.0, p.y + 12.0, p.z - 23.0, p.z + 23.0, 0.8)
    fondi(innesto, presa("PTL", 8.1))
    a, b = PASSA_P
    fondi(innesto, tubo(morbida([A(1170.0, p.y, p.z + 14.0), A(1172.0, p.y + 2.0, p.z + 31.0), A(1188.0, p.y + 36.0, p.z + 44.0), a - IND * 0.2], 14.0, 4.0), 4.0, 14))
    fondi(innesto, asta(a - IND * 5.0, a - IND * 0.2, 8.6, 32, 0.5))
    giu = [nel_montante(su) for su in (1120.0, 1080.0, 1035.0, 990.0, 945.0, 900.0)]
    strada = [b + IND * 0.2, A(1168.0, M - 527.0, dentro(1168.0, 527.0) + 18.0), *giu, A(850.0, M - 550.0, dentro(850.0, 550.0) + 18.0), A(790.0, M - 330.0, dentro(790.0, 330.0) + 18.0), A(750.0, M - 240.0, dentro(750.0, 240.0) + 10.0),
              A(738.0, M - 180.0, 2745.0), A(720.0, M - 90.0, 2738.0), A(700.0, M - 36.0, 2716.0), A(650.0, M - 23.0, 2712.0), SPINA_I33 + AV * 26.0, SPINA_I33 + AV * 18.4]
    rami = [[A(702.0, M - 40.0, 2718.0), A(690.0, M + 20.0, 2706.0), A(640.0, M + 33.0, 2704.0), SPINA_N57 + AV * 20.0, SPINA_N57 + AV * 12.4],
            [A(721.0, M - 94.0, 2738.0), A(742.0, M - 40.0, 2716.0), A(790.0, M + 20.0, 2700.0), SPINA_N16 + AV * 26.0, SPINA_N16 + AV * 18.4]]
    # Luci della targa e pulsante: nel vuoto tra le due lamiere, davanti alla pelle.
    def capo(q):
        return [A(-q.x - 9.0, q.y - 9.0, 2776.5), A(-q.x, q.y, 2776.5), q + AV * 12.4]
    altra = A(-SPINA_TARGA.x, 2 * M - SPINA_TARGA.y, SPINA_TARGA.z)
    bassa = [A(738.0, M - 100.0, 2776.5), A(738.0, M + 30.0, 2776.5)]
    rami += [[A(790.0, M - 330.0, dentro(790.0, 330.0) + 18.0), A(752.0, M - 215.0, 2777.0), *capo(altra)],
             [A(752.0, M - 215.0, 2777.0), A(740.0, M - 160.0, 2776.5), *bassa, *capo(SPINA_MAN)],
             [*bassa, A(740.0, M + 100.0, 2776.5), *capo(SPINA_TARGA)]]
    # Terzo stop: sopra il lunotto, poi fuori dalla lamiera interna.
    f = FORO_F40
    rami.append([A(1168.0, M - 527.0, dentro(1168.0, 527.0) + 18.0), A(1188.0, M - 500.0, dentro(1188.0, 500.0) + 17.0), A(1192.0, M - 400.0, dentro(1192.0, 400.0) + 17.0), A(1193.0, M - 250.0, dentro(1193.0, 250.0) + 17.0), A(1193.2, M - 125.0, dentro(1193.2, 125.0) + 17.0),
                 f + IND * 12.0, f + AV * 13.0, SPINA_F40 + AV * 24.0, SPINA_F40 + AV * 12.4])
    fili = fascio(strada, rami)
    rame = ((0.72, 0.42, 0.25), 1.0, 0.35)
    nero = ((0.10, 0.10, 0.11), 0.0, 0.5)
    return finito(ID, [(innesto, "innesto", GRIGIO), (fili, "fili", NASTRO if variante == "buono" else rame), (spina(SPINA_I33, 4), "spina_contatti", nero), (spina(SPINA_N57, 2), "spina_serratura", nero), (spina_larga(SPINA_N16), "spina_tergilunotto", nero),
                       (spina(altra, 2), "spina_targa_sx", nero), (spina(SPINA_TARGA, 2), "spina_targa_dx", nero), (spina(SPINA_MAN, 2), "spina_maniglia", nero), (spina(SPINA_F40, 2), "spina_stop", nero)])


def spina_larga(p):
    """Come `spina`, a quattro vie ma col lato lungo di traverso."""
    from elettrico import terna_porta, tondo
    t = terna_porta(p + AV * 0.15, AV)
    o = t.lastra(tondo(12, 6.5, 1.8, 3), 0, 18, 0.4)
    fondi(o, t.box(-4.2, 4.2, 5.9, 8.1, 1.5, 15, 0.3))
    return o

if __name__ == "__main__":
    genera(ID, crea)
