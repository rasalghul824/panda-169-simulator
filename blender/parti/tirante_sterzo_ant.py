"""Tirante dello sterzo con controdado e snodo interno. z=0 = punta filettata, il tirante va verso -Z."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comune import chiudi, fondi, materiale, posa, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from minuteria import ZINCO, esagono, femmina, filetto, genera, quote, sfera  # noqa: E402
from testina_sterzo_ant import CRESTA, PRESA  # noqa: E402

ID = "tirante_sterzo_ant"


def crea(variante="nuovo"):
    q = quote(ID)
    r, p, ra, L, rs = q["diametro_filetto"] / 2, q["passo_filetto"], q["diametro_asta"] / 2, q["lunghezza"], q["diametro_snodo"] / 2
    lf, zg, rg = q["lunghezza_filetto"], -L + q["posizione_gola"], q["diametro_gola"] / 2
    gola = [(ra, zg - 7), (rg, zg - 6.4), (rg, zg + 6.4), (ra, zg + 7)]  # qui stringe la cuffia della scatola
    asta = tornito("asta", [*sfera(11, 48, cz=-L), (ra, -L + 11), *gola, (ra, -lf - 1), (r - 0.9, -lf), *filetto(r, p, -lf + 0.5, -0.4, -CRESTA), (r - 1.2, 0), (0, 0)], 48)
    dado = posa(esagono(q["chiave_controdado"], -8, 0), (0, 0, -PRESA - 0.05))
    sottrai(dado, femmina(r, p, -PRESA - 12, -PRESA + 4, -CRESTA))
    # Scodella dello snodo e perno filettato che entra nella cremagliera: la battuta e' a z = -L - spalla.
    b, n = -L - q["spalla_snodo"], q["lunghezza_filetto_snodo"]
    rf, pf = q["diametro_filetto_snodo"] / 2, q["passo_filetto_snodo"]
    snodo = tornito("snodo", [(0, b - n), (rf - 1.3, b - n), *filetto(rf, pf, b - n + 0.4, b - 1.2, b - n + 1.0), (rf - 1.2, b - 0.8), (rf - 1.2, b), (rs - 1, b), (rs, b + 1), (rs, -L + 6), (rs - 3, -L + 9), (11.8, -L + 9), (11.8, -L - 11.8), (0, -L - 11.8)], 64)
    for s in (-1, 1):  # due piani per la chiave
        from comune import estruso, rettangolo
        sottrai(snodo, estruso("piano", rettangolo(s * (rs - 1.5) if s > 0 else -30, 30 if s > 0 else -(rs - 1.5), -30, 30), -L - 9, -L + 3))
    pezzi = [(asta, materiale("asta", (0.50, 0.50, 0.51), 1.0, 0.4)), (dado, materiale("zinco", *ZINCO)), (snodo, materiale("snodo", (0.42, 0.42, 0.43), 1.0, 0.35))]
    for o, m in pezzi:
        vesti(o, m)
        chiudi(o)
    ogg = unisci([o for o, _ in pezzi], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    genera(ID, crea)
