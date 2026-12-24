"""Gruppo immerso: flangia con attacco rapido e spina, cestello con pompa e filtro, galleggiante dell'indicatore. In sede, galleggiante al livello di 20 litri."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from alimentazione import A, ACCIAIO_CHIARO, AV, BENZINA, GIU, IND, LITRI_MODELLO, MANDATA, MANDATA_LUNGA, PERNO_G, BRACCIO, PLASTICA_CHIARA, PLASTICA_SCURA, POMPA_Y, POMPA_Z, QP, RAGGIO_G, SPORGE_CONNETTORI, SU, SU_FLANGIA, SX, Vector, angolo_galleggiante, asta, blocco, bocchettone, finito, fondi, genera, giro, livello, meno, quote  # noqa: E402

ID = "pompa_benzina"


def crea(variante="nuova"):
    q = quote(ID)
    debole = variante != "nuova"
    asse, r, rc = A(0, POMPA_Y, POMPA_Z), q["diametro_flangia"] / 2, q["diametro_cestello"] / 2
    s = lambda su: asse + SU * su  # noqa: E731
    h = SU_FLANGIA
    # Flangia: disco, spallamento che entra nel collo, spina elettrica, attacco della mandata.
    fl = giro([(0, h - 7), (58, h - 7), (58, h + 0.03), (r, h + 0.03), (r, h + 4), (52, h + 4), (50, h + 6), (0, h + 6)], asse, SU, 96)
    fondi(fl, blocco((-(h + 4 + SPORGE_CONNETTORI / 2), POMPA_Y + 26, POMPA_Z + 14), (SPORGE_CONNETTORI / 2, 15, 9), 1.2))
    fondi(fl, asta(MANDATA + GIU * 9, MANDATA + SU * 6, 7.5, 40, 0.6))
    fondi(fl, giro(bocchettone(q["diametro_mandata"], MANDATA_LUNGA), MANDATA, AV, 32))
    meno(fl, [asta(MANDATA + AV * (MANDATA_LUNGA + 3), MANDATA, 2.5, 24, 0.1), asta(MANDATA + SU * 0.5, MANDATA + GIU * 30, 2.5, 24, 0.1),
              blocco((-(h + 4 + SPORGE_CONNETTORI), POMPA_Y + 26, POMPA_Z + 14), (10, 12.5, 6.5), 0.5)])
    meno(fl, [asta(s(h - 12) + v, s(h - 2) + v, 3.05, 24, 0.1) for v in _colonne()])
    # Cestello: fa da riserva per la pompa in curva. Pompa e filtro dentro, colonne scorrevoli: le molle lo tengono sul fondo.
    ce = giro([(0, 0.3), (rc - 2, 0.3), (rc, 2.3), (rc, 104), (rc - 2.5, 104), (rc - 2.5, 5), (0, 5)], asse, SU, 72)
    fondi(ce, giro([(23, 98), (rc - 1, 98), (rc - 1, 102), (23, 102)], asse, SU, 72))
    meno(ce, [asta(s(90) + v, s(110) + v, 4.5, 30, 0.1) for v in _colonne()])
    for v in _colonne():            # canne gia' forate: le colonne ci scorrono dentro
        fondi(ce, giro([(3.05, 84), (6.2, 84), (6.2, 116), (3.05, 116)], asse + v, SU, 36))
    for v in (-1, 1):               # forcella: due guance, il braccio ci gira in mezzo
        fondi(ce, blocco((PERNO_G.x, PERNO_G.y + 6.0, PERNO_G.z + v * 5.9), (9.0, 8.5, 3.1), 0.8))
    meno(ce, [asta((PERNO_G.x, PERNO_G.y, PERNO_G.z - 20), (PERNO_G.x, PERNO_G.y, PERNO_G.z + 20), 1.6, 24, 0.1)])
    meno(ce, [asta(s(11) + Vector((0, rc - 8, 0)), s(11) + Vector((0, rc + 6, 0)), 4.0, 24, 0.1)])      # valvola di fondo: la benzina entra
    colonne = [asta(s(90) + v, s(h - 2.1) + v, 3.0, 24, 0.3) for v in _colonne()]
    molle = [_molla(s(117) + v, s(h - 7.2) + v) for v in _colonne()]
    motore = giro([(0, 14), (17, 14), (19, 16), (19, 118), (17, 121), (6, 121), (6, 130), (0, 130)], asse, SU, 48)
    filtro = giro([(0, 5.2), (30, 5.2), (32, 7), (32, 12), (30, 13.8), (0, 13.8)], asse, SU, 48)
    # Tubetto dal motore alla flangia, con una curva: il cestello scorre.
    from auto import tubo
    from alimentazione import morbida
    tubetto = tubo(morbida([s(130.1), s(146), s(158) + IND * 18, s(178) + IND * 18, MANDATA + GIU * 36, MANDATA + GIU * 23.5], 12, 2.5), 4.0, 20)
    # Galleggiante: braccio sul perno, sempre mezzo immerso.
    import math
    a = math.radians(angolo_galleggiante(livello(LITRI_MODELLO)))
    verso = SX * math.cos(a) + SU * math.sin(a)
    centro = PERNO_G + verso * BRACCIO
    leva = asta(PERNO_G + verso * 1.0, centro - verso * (RAGGIO_G - 0.2), 1.5, 20, 0.2)
    fondi(leva, asta(PERNO_G - IND * 8.5, PERNO_G + IND * 8.5, 1.5, 24, 0.2))
    gall = asta(centro - IND * 22, centro + IND * 22, RAGGIO_G, 40, 1.5)
    meno(gall, [asta(centro - verso * (RAGGIO_G + 3), centro - verso * (RAGGIO_G - 0.4), 1.55, 24, 0.05)])
    from comune import unisci
    chiaro = PLASTICA_CHIARA if not debole else ((0.42, 0.33, 0.20), 0.0, 0.7)
    return finito(ID, [(fl, "flangia", PLASTICA_SCURA), (ce, "cestello", chiaro), (unisci(colonne, "c"), "colonne", ACCIAIO_CHIARO), (unisci(molle, "m"), "molle", ACCIAIO_CHIARO), (motore, "motore", ACCIAIO_CHIARO if not debole else ((0.35, 0.27, 0.20), 0.8, 0.6)),
                       (filtro, "filtro", ((0.75, 0.75, 0.70), 0.0, 0.9) if not debole else ((0.16, 0.10, 0.05), 0.0, 0.95)), (tubetto, "tubetto", ((0.08, 0.08, 0.085), 0.0, 0.5)), (leva, "leva", ACCIAIO_CHIARO), (gall, "galleggiante", PLASTICA_SCURA)])


def _colonne():
    return [Vector((0, 0, v * 40.0)) for v in (-1, 1)]


def _molla(p0, p1, r=5.2, filo=0.8, spire=9):
    import math
    from auto import tubo
    n = spire * 14
    c = [p0.lerp(p1, (filo + k / n * ((p1 - p0).length - 2 * filo)) / (p1 - p0).length) for k in range(n + 1)]
    return tubo([q + Vector((0, math.cos(2 * math.pi * k / 14), math.sin(2 * math.pi * k / 14))) * r for k, q in enumerate(c)], filo, 8)


if __name__ == "__main__":
    genera(ID, crea)
