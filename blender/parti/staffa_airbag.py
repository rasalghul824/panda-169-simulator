"""Staffa dell'airbag del passeggero: piastra coi dadi e due bracci saldati alla traversa. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import A, GIOCO, GIU, IND, MODULO_AIRBAG, R_TUBO, SU, TRAVERSA, TUBO, VITI_AIRBAG, asta, dado_saldato, filettato, finito, fondi, genera, meno, piastra, quote, scatola  # noqa: E402

ID = "staffa_airbag"


def crea(variante="unica"):
    s, su0 = quote(ID)["spessore"], MODULO_AIRBAG[1] + 2.0
    o = scatola(su0, su0 + s, -444.0, -224.0, 628.0, 674.0, 0.4)
    meno(o, [scatola(su0 - 5.0, su0 + 9.0, -418.0, -250.0, 640.0, 690.0, 0)])
    tubo_ = A(TUBO[0], 0, TUBO[1])
    for y in (-420.0, -250.0):
        b = piastra([(628.5, su0 + 0.4), (672.0, su0 + 0.4), (672.0, su0 + 9.0), (640.0, su0 + 16.0), (470.0, 762.0), (445.0, 762.0), (445.0, 736.0), (560.0, su0 + 4.0)], (0, y + s / 2, 0), IND, SU, s, 0)
        fondi(o, b)
    meno(o, [asta(tubo_ + (A(0, -500.0, 0)), tubo_ + A(0, -100.0, 0), R_TUBO + 0.1, 64, 0)])
    viti = [(A(MODULO_AIRBAG[1] + 0.05, y, z), GIU, "vite_airbag", 1.95 + s) for z, y in VITI_AIRBAG]
    for v in viti:
        fondi(o, dado_saldato(*v))
    meno(o, [filettato(*v[:3]) for v in viti])
    return finito(ID, [(o, "vernice", TRAVERSA)])


if __name__ == "__main__":
    genera(ID, crea)
