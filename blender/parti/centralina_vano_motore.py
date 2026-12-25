"""Centralina fusibili del vano motore (B1): scatola, piano delle sedi, coperchio che nel gioco si alza. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import PORTE, terna_porta, B1, FACCIA_B1, FILE_MINI, GRIGIO, MAXI, OSSIDO, PLASTICA, RELE, Terna, finito, fondi, genera, meno, presa, quote, sede_fusibile, somma, sottrai, tondo, unisci  # noqa: E402

ID = "centralina_vano_motore"


def crea(variante="nuova"):
    q, t = quote(ID), B1
    a, k = q["larghezza"] / 2, q["profondita"] / 2
    scatola = t.lastra(tondo(a, k, 5), -13.8, 46, 0.8)
    sottrai(scatola, t.lastra(tondo(a - 2.5, k - 2.5, 4), FACCIA_B1, 60, 0.1))
    vuoti = []
    for n in FILE_MINI + MAXI + RELE:
        p, (x, y, z) = sede_fusibile(n)
        lama = {"F": 4.05 if n in FILE_MINI else 10.2, "T": 6.0}[n[0]]
        for d in (-lama, lama):
            s = Terna(p + x * d, x, z)
            m = (1.6, 0.6) if n in FILE_MINI else (4.3, 0.8) if n in MAXI else (0.9, 3.4)
            vuoti.append(s.box(-m[0], m[0], -m[1], m[1], -15, 15, 0))
    meno(scatola, vuoti)
    meno(scatola, [terna_porta(*[PORTE[p][i] for i in (0, 1, 3)]).lastra(tondo(32.65, 9.65, 1.2, 3), -8.05, 10, 0) for p in ("B1 X", "B1 Y")])
    meno(scatola, [terna_porta(*[PORTE["B1 Z"][i] for i in (0, 1, 3)]).lastra(tondo(10.65, 5.15, 1.2, 3), -8.05, 10, 0)])
    prese = unisci([presa(p) for p in ("B1 X", "B1 Y", "B1 Z")], "prese")
    piedi = somma([t.box(-a - 11, -a + 0.5, -10, 10, -10, -6, 0.6)])
    meno(piedi, [t.cil((-a - 6, 0, -20), (-a - 6, 0, 0), 3.3, 24, 0.1)])
    fondi(scatola, piedi)
    coperchio = t.lastra(tondo(a + 2.6, k + 2.6, 6), 34, 84, 1.2)
    sottrai(coperchio, t.lastra(tondo(a + 0.4, k + 0.4, 5), 20, 81.5, 0.2))
    for v in (-20, 0, 20):
        fondi(coperchio, t.box(-a * 0.7, a * 0.7, v - 2, v + 2, 83.5, 85.5, 0.4))
    bagnata = variante != "nuova"
    voci = [(scatola, "scatola", PLASTICA), (prese, "prese", GRIGIO), (coperchio, "coperchio", ((0.045, 0.045, 0.05), 0, 0.5))]
    if bagnata:
        voci.append((unisci([t.cil((u, v, FACCIA_B1 + 0.05), (u, v, FACCIA_B1 + 0.7), 2.2, 9, 0.2) for u, v in ((-69.5, 23), (-20, -1), (14, 22), (16, -30))], "ossido"), "ossido", OSSIDO))
    return finito(ID, voci)


if __name__ == "__main__":
    genera(ID, crea)
