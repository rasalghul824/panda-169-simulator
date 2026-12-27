"""Perno su cui scorre la pinza. z=0 = faccia dell'esagono che tocca la pinza, il gambo va a +Z dentro il supporto."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import freno_ant as F  # noqa: E402
import minuteria as M  # noqa: E402
from comune import chiudi, fondi, materiale, rifinisci, sottrai, tornito, uv_cubica, vesti  # noqa: E402

ID = "perno_guida_ant"


def crea(variante="nuovo"):
    q, v = M.quote(ID), M.quote("vite_pinza_ant")
    r, n, h = q["diametro_gambo"] / 2, q["lunghezza"], q["altezza_esagono"]
    ogg = tornito(ID, [(0, 1), (7.0, 1), (7.0, h - 0.2), (8.4, h - 0.2), (8.4, h + 1.0), (r, h + 1.6), (r, h + 2.5), (r - 1.2, h + 3), (r - 1.2, h + 5), (r, h + 5.5),
                       (r, n - 1.5), (r - 1.5, n), (0, n)], 48)
    fondi(ogg, M.esagono(q["esagono"], 0, h))
    orecchia = M.quote("pinza_freno_ant")["spessore_orecchie"]
    sottrai(ogg, M.femmina(v["diametro_filetto"] / 2 + 0.1, v["passo_filetto"], -3, q["profondita_foro"], v["lunghezza"] - orecchia - M.FASE))
    nuovo = variante == "nuovo"
    if not nuovo:
        uv_cubica(ogg, 25)
    vesti(ogg, materiale("zinco", (0.74, 0.73, 0.68) if nuovo else (0.4, 0.3, 0.2), 1.0 if nuovo else 0.3, 0.28 if nuovo else 0.75))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
