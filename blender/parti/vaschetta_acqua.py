"""Vaschetta di espansione: guscio di plastica col collo filettato, liquido dentro. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import A, AV, BORDINO, COLLO, CORPO_Y, CORPO_Z, DENTRO_V, DX, FASE, GIU, IND, LIVELLI, PORTA_SFIATO, QF, SOTTO_V, SPORGE_SOTTO, SU, SU_COLLO, SU_FONDO, SU_TETTO, SX, VASCHETTA, asta, b, blocco, bocchettone, dipingi, filetto, finito, fondi, genera, giro, meno, piastra, quote, sagoma_vaschetta, scatola  # noqa: E402

ID = "vaschetta_acqua"


def crea(variante="nuova"):
    q = quote(ID)
    s, rc, d = q["spessore"], q["diametro_collo"] / 2, q["diametro_bocchettone"]
    V = VASCHETTA
    corpo = _strato(sagoma_vaschetta(), SU_FONDO, SU_TETTO, 3.0)
    # Collo filettato: creste in fase col tappo, contate dal bordo in giu'.
    h, passo = SU_COLLO - SU_TETTO, q["passo_filetto"]
    f = filetto(rc - 0.35, passo, -22, -3, -5.0)
    fondi(corpo, giro([(0, -h - 1), (rc - 2.9, -h - 1), (rc - 2.9, f[0][1] - 0.5), *f, (rc - 2.9, f[-1][1] + 0.4), (rc - 2.9, 0), (0, 0)], COLLO, SU, 64))
    fondi(corpo, giro([(rc - 5, -h - 1), (rc + 4, -h - 1), (rc - 2.8, -33), (rc - 5, -33)], COLLO, SU, 64))
    porte = [(SOTTO_V, GIU, d, SPORGE_SOTTO, 2.5), (PORTA_SFIATO, AV, QF["diametro_interno"], 24.0, 1.5)]
    for p, v, dp, n, _ in porte:
        fondi(corpo, giro([(0, -2), (dp / 2 + 3, -2), (dp / 2 + 3, 1.2), (0, 1.2)], p, v, 40))
        fondi(corpo, giro(bocchettone(dp, n), p, v, 40))
    # Orecchie: due ai fianchi, una dietro. Con gli attacchi fanno l'ingombro di catalogo.
    sp = q["lunghezza"] / 2 - CORPO_Y
    for v in (-1, 1):
        y = V.y + v * (CORPO_Y + sp / 2 - 1.5)
        fondi(corpo, blocco((-SU_FONDO - 20, y, V.z), (2, sp / 2 + 1.5, 15), 0.6))
    dietro = q["larghezza"] - 24.0 - 2 * CORPO_Z
    fondi(corpo, blocco((-SU_FONDO - 20, V.y, V.z + CORPO_Z + dietro / 2 - 1.5), (2, 14, dietro / 2 + 1.5), 0.6))
    # Tacche del livello sul davanti.
    for k, su in LIVELLI.items():
        fondi(corpo, blocco((-su, V.y + 25, V.z - CORPO_Z), (0.6, 14 if k == "max" else 9, 0.8), 0.2))
    vuoti = [_strato(sagoma_vaschetta(s), SU_FONDO + s, SU_TETTO - s, 1.0), asta(COLLO + GIU * (h + 6), COLLO + SU * 6, rc - 5.2, 48, 0.1)]
    vuoti += [asta(p - v * 7.3, p + v * (n + 5), dp / 2 - t, 30, 0.1) for p, v, dp, n, t in porte]
    vuoti += [asta((-SU_FONDO - 28, V.y + v * (CORPO_Y + sp * 0.55), V.z), (-SU_FONDO - 12, V.y + v * (CORPO_Y + sp * 0.55), V.z), 3.4, 32, 0.1) for v in (-1, 1)]
    crepata = variante != "nuova"
    if crepata:
        vuoti += [blocco((-SU_FONDO - 30 - 6 * k, V.y - 8 + 5 * k, V.z - CORPO_Z), (3.6, 0.35, 0.9), 0) for k in range(5)]
    meno(corpo, vuoti)
    colore = ((0.80, 0.81, 0.78), 0.0, 0.45) if not crepata else ((0.62, 0.50, 0.27), 0.0, 0.6)
    # Liquido a freddo, meta' tra MIN e MAX (basso, se la vaschetta perde). Il gioco lo alza e lo abbassa da qui.
    livello = LIVELLI["min"] - 6 if crepata else (LIVELLI["min"] + LIVELLI["max"]) / 2
    liquido = _strato(sagoma_vaschetta(s + 0.3), SU_FONDO + s + 0.05, livello, 0)
    return finito(ID, [(corpo, "plastica", colore), (liquido, "liquido", ((0.75, 0.08, 0.16), 0.0, 0.15))])


def _strato(sagoma, su0, su1, smusso):
    """Sagoma (y, z) attorno al centro della vaschetta, da su0 a su1."""
    return piastra([(z, y) for y, z in list(sagoma.simplify(0.01).exterior.coords)[:-1]], (-su0, VASCHETTA.y, VASCHETTA.z), IND, DX, su1 - su0, smusso)


if __name__ == "__main__":
    genera(ID, crea)
