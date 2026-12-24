"""Rampa del carburante con quattro iniettori. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, ASPIRAZIONI, ATTACCO_RAMPA, DX, P, RAMPA, SOTTO_TESTA, SU, cil, fondi, giro, pezzo, scatola, sottrai, tubo_cavo, unisci  # noqa: E402
from auto import bocchettone  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "rampa_iniettori"


def crea(variante="nuova"):
    q = quote(ID)
    r, ri, S = q["diametro_rampa"] / 2, q["diametro_iniettore"] / 2, SOTTO_TESTA
    rampa = cil(RAMPA, DX, -125, 118, r, 32, 1.0)
    for y in ASPIRAZIONI:
        fondi(rampa, cil(P(S + 74, y, 84), SU, 0, 20, 9, 32, 0.6))
        sottrai(rampa, cil(P(S + 70, y, 84), SU, 0, 16, ri + 0.05, 32, 0.1))
    fondi(rampa, tubo_cavo([RAMPA + DX * -122, RAMPA + DX * -150, RAMPA + DX * -168 + SU * 26, ATTACCO_RAMPA + SU * 14], 3.9))
    fondi(rampa, giro(bocchettone(8.0, 22.0), ATTACCO_RAMPA, SU, 32))     # attacco rapido per il tubo di mandata
    # Cava davvero: dall'attacco, lungo la rampa, fino alla sede di ogni iniettore.
    sottrai(rampa, tubo_cavo([RAMPA + DX * -118, RAMPA + DX * -150, RAMPA + DX * -168 + SU * 26, ATTACCO_RAMPA + SU * 26], 2.4))
    sottrai(rampa, cil(RAMPA, DX, -121, 114, r - 2, 32, 1.0))
    for y in ASPIRAZIONI:
        sottrai(rampa, cil(P(S + 84, y, 84), SU, 0, 9, 3.5, 24, 0.1))
    iniettori, spine = [], []
    for y in ASPIRAZIONI:
        iniettori.append(giro([(0, 44), (3, 44), (3, 50), (ri, 51), (ri, 56), (ri - 1, 57), (ri - 1, 68), (ri, 69), (ri, 85.5), (0, 85.5)], P(S, y, 84), SU, 32))
        spine.append(scatola(S + 60.3, S + 68, y + ri - 0.9, y + ri + 13, 79, 89, 1.5))
    perde = variante != "nuova"
    return pezzo(ID, [(rampa, "acciaio", ACCIAIO_SCURO), (unisci(iniettori, "i"), "iniettori", ((0.10, 0.10, 0.11), 0.4, 0.45) if not perde else ((0.16, 0.10, 0.03), 0.2, 0.12)), (unisci(spine, "s"), "spine", ((0.25, 0.25, 0.26), 0.0, 0.6))])


if __name__ == "__main__":
    genera(ID, crea)
