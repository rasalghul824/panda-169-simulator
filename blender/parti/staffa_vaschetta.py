"""Staffa della vaschetta di espansione: piede sul puntone sinistro, traversino sotto la vaschetta, due linguette per le orecchie. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import CORPO_Y, GIOCO, NERO_LAMIERA, ORECCHIE, PIEDE_V, SOPRA, SOTTO_ORECCHIE, SU, SU_FONDO, VASCHETTA, VITI_VASCHETTA, dado_saldato, filettato, finito, fondi, foro, genera, meno, quote, scatola, somma  # noqa: E402

ID = "staffa_vaschetta"


def crea(variante="nuova"):
    s, z = quote(ID)["spessore"], VASCHETTA.z
    base = SOPRA + GIOCO
    sx, dx = VASCHETTA.y - CORPO_Y - 1.2, VASCHETTA.y + CORPO_Y + 1.2
    f0, f1 = sx - 22.0, dx + 20.6                   # facce esterne delle due gambe
    pezzi = [scatola(base, base + s, -1199, f0 + s - 0.6, z - 14, z + 24, 0.4), scatola(base + 0.3, SOTTO_ORECCHIE - 0.4, f0, f0 + s, z - 13.2, z + 46, 0.4)]
    pezzi += [scatola(SU_FONDO - 10, SU_FONDO - 10 + s, f0 + 0.5, f1 - 0.5, z + 22, z + 45.2, 0.3), scatola(SU_FONDO - 9.5, SU_FONDO - 2, f0 + 0.8, f1 - 0.8, z + 43.4, z + 45.6, 0.3)]
    pezzi += [scatola(SU_FONDO - 10.7, SOTTO_ORECCHIE - 0.4, f1 - s, f1, z - 13.2, z + 46, 0.4)]
    pezzi += [scatola(SOTTO_ORECCHIE - s, SOTTO_ORECCHIE, f0 + 0.5, sx, z - 14, z + 14, 0.4), scatola(SOTTO_ORECCHIE - s, SOTTO_ORECCHIE, dx, f1 - 0.5, z - 14, z + 14, 0.4)]
    o = somma(pezzi)
    viti = [(p, SU, "vite_scocca_m6", 4.0 + s + 2 * GIOCO) for p in VITI_VASCHETTA]
    for v in viti:
        fondi(o, dado_saldato(*v))
    meno(o, [filettato(*v[:3]) for v in viti] + [foro(p, SU, 3.5, 6) for p in PIEDE_V])
    return finito(ID, [(o, "vernice", NERO_LAMIERA)])


if __name__ == "__main__":
    genera(ID, crea)
