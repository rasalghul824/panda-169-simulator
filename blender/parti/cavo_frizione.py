"""Cavo della frizione: capocorda sul pedale, guaina attraverso la paratia, tirante filettato sulla leva del cambio. In sede, pedale su."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from comandi import ACCIAIO, AVANTI, DIETRO, DX, ENTRATA, FASE, FILO, GANCIO, GOMMA, NASCOSTO, OLTRE, PLASTICA, RUGGINE, SNODO, USCITA, ZINCO, asta, capo, filetto, finito, fondi, genera, giro, guaina, quote, rivestimento, tubo  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = "cavo_frizione"


def crea(variante="nuovo"):
    q, linea = quote(ID), guaina("frizione")
    rf, rt, passo = q["diametro_fune"] / 2, q["diametro_filetto"] / 2, q["passo_filetto"]
    vecchio = variante != "nuovo"
    fine, uscita, punta = ENTRATA["frizione"], USCITA["frizione"], SNODO["frizione"] - DIETRO * OLTRE
    gommino = giro([(4.48, 0.1), (13, 0.1), (13, 8), (8.6, 8), (8.6, 13), (4.48, 13)], fine, DIETRO, 40)
    capocorda = asta(GANCIO - DX * 6.8, GANCIO + DX * 6.8, 4, 32, 0.4)
    fondi(capocorda, asta(GANCIO, fine + AVANTI * NASCOSTO, rf, 20, 0.2))
    # Tirante: filetto, tratto liscio, manicotto aggraffato, fune.
    n = (uscita - punta).length + NASCOSTO
    tirante = giro([(0, 0), (rt - 1.1, 0), *filetto(rt, passo, FASE - passo / 2, 52, FASE), (rt - 0.05, 53.5), (rt - 0.05, 60), (3.9, 60.5), (3.9, 82), (3.2, 83), (rf, 83), (rf, n), (0, n)], punta, DIETRO, 40)
    if vecchio:
        for k, (x, y) in enumerate(((1, 0.2), (-0.6, 0.9), (0.1, -1), (-1, -0.3))):
            c, v = punta + DIETRO * (96 + 5 * k), Vector((x, y, 0)).normalized()
            fondi(tirante, tubo([c + v * 1.0, c + v * 2.6 + DIETRO * 3, c + v * 5 + DIETRO * 5, c + v * 8 + DIETRO * (4 + k)], 0.35, 6))
    filo = RUGGINE if vecchio else FILO
    return finito(ID, [(rivestimento(linea, q), "guaina", GOMMA), (capo(linea, q), "capo_cambio", PLASTICA), (capo(linea[::-1], q, 14.0), "capo_pedale", ZINCO), (gommino, "gommino", GOMMA),
                       (capocorda, "fune_pedale", ACCIAIO), (tirante, "tirante", filo)])


if __name__ == "__main__":
    genera(ID, crea)
