"""Parte centrale della traversa: scatolato tra i due tratti di culla e due torrette per la scatola sterzo. Nasce in sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import PUNTI, asta, b, blocco, finito, meno, piastra, somma  # noqa: E402
from comune import fondi, interseca  # noqa: E402
from minuteria import FASE, femmina, genera, quote  # noqa: E402

ID = "traversa_ant"
SU = (-1, 0, 0)
ALTO = 53.0  # faccia sopra dello scatolato: allineata alla culla
CULLA = 219.6  # dalla mezzeria alla fine dei tratti di culla
Z0 = 106.0  # davanti passa il differenziale


def crea(variante="nuova"):
    q, qs, qv = quote(ID), quote("scatola_sterzo_ant"), quote("vite_scatola_sterzo")
    x, yc, z = PUNTI["cremagliera"]
    h, w, s = q["altezza"], q["larghezza"], q["spessore"]
    cima, zf = x + 14 + qs["altezza_orecchie"] / 2, z + qs["indietro_fori"]
    trave = blocco((ALTO + h / 2, yc, Z0 + w / 2), (h / 2, CULLA, w / 2), 4)
    pezzi = [trave]
    for v in (-1, 1):
        y = yc + v * q["distanza_fori"] / 2
        base, su = 26, 11
        pezzi.append(piastra([(-ALTO - 3, -base), (-cima, -su), (-cima, su), (-ALTO - 3, base)], (0, y, zf + 10), SU, (0, 1, 0), 24, 1.5))
    corpo = somma(pezzi)
    meno(corpo, [blocco((ALTO + h / 2, yc, Z0 + w / 2), (h / 2 - s, CULLA + 20, w / 2 - s), 2)])
    # Arco per il tubo di scarico: la lamiera gli gira sopra.
    xs, ys, rs = q["basso_arco"], yc + q["destra_arco"], q["raggio_arco"]
    fodera = asta((xs, ys, Z0 - 5), (xs, ys, Z0 + w + 5), rs + s, 48, 0.1)
    interseca(fodera, blocco((ALTO + h / 2, ys, Z0 + w / 2), (h / 2 - 0.05, rs + 20, w / 2 - 0.05), 0.3))
    fondi(corpo, fodera)
    vuoti = [asta((xs, ys, Z0 - 10), (xs, ys, Z0 + w + 10), rs, 48, 0.1)]
    r, p = qv["diametro_filetto"] / 2, qv["passo_filetto"]
    for v in (-1, 1):
        y = yc + v * q["distanza_fori"] / 2
        vuoti.append(filetto(r, p, qv, (cima - qs["altezza_orecchie"], y, zf)))
    for dy in (-70, 0):  # alleggerimenti: dall'altra parte passa lo scarico
        vuoti.append(asta((ALTO - 20, yc + dy, Z0 + w / 2), (ALTO + h + 20, yc + dy, Z0 + w / 2), 24, 48, 0.1))
    meno(corpo, vuoti)
    return finito(ID, [(corpo, "vernice", ((0.035, 0.036, 0.04), 0.1, 0.45))])


def filetto(r, p, qv, testa):
    """Foro filettato con le gole sulle creste della vite, che ha la testa in `testa`."""
    from comune import posa
    u = femmina(r + 0.1, p, -qv["lunghezza"] - 8, -20, -qv["lunghezza"] + FASE)
    return posa(u, b(testa), b(SU).to_track_quat("Z", "Y"))


if __name__ == "__main__":
    genera(ID, crea)
