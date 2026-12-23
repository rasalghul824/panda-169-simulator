"""Cinghia dentata tesa tra albero motore, pompa acqua, camme e tenditore. Assi del motore. UV: u = ascissa / lunghezza, v = distanza dalla primitiva / 20 + 0,5."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import DORSO, GOMMA, MEZZO_CINGHIA, PLD, anello_chiuso, percorso, rifinisci, vesti  # noqa: E402
from comune import materiale  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "cinghia_distribuzione"


def crea(variante="nuova"):
    q = quote(ID)
    linea, passo, denti = percorso(), q["passo_denti"], int(q["denti"])
    tot, m, terra, dorso = denti * passo, q["larghezza"] / 2, -PLD + 0.03, DORSO - PLD - 0.05
    vecchia = variante != "nuova"

    def su_linea(s):
        x = (s % tot) / tot * len(linea)
        k = int(x)
        u, z, a, c = (p + (r - p) * (x - k) for p, r in zip(linea[k % len(linea)], linea[(k + 1) % len(linea)]))
        n = math.hypot(a, c)
        return u, z, a / n, c / n
    stazioni, ascisse = [], []
    for k in range(denti):
        mangiato = vecchia and k in (40, 41, 42, 77)
        dente = [(-2.62, terra)] + [(2.6 * math.cos(t), terra - 0.75 + 2.6 * math.sin(t)) for t in (math.radians(d) for d in range(188, 353, 15))] + [(2.62, terra)]
        if mangiato:
            dente = [(d, max(n, terra - 0.6)) for d, n in dente]
        for d, n in dente:
            s = k * passo + d
            u, z, a, c = su_linea(s)
            stazioni.append([(u + a * n, MEZZO_CINGHIA - m, z + c * n), (u + a * n, MEZZO_CINGHIA + m, z + c * n), (u + a * dorso, MEZZO_CINGHIA + m, z + c * dorso), (u + a * dorso, MEZZO_CINGHIA - m, z + c * dorso)])
            ascisse.append((s, n))
    ultimo = len(ascisse)
    uv = lambda i, k: ((ascisse[i % ultimo][0] + (tot if i >= ultimo else 0)) / tot, (ascisse[i % ultimo][1] if k < 2 else dorso) / 20 + 0.5)  # noqa: E731
    o = anello_chiuso(ID, stazioni, uv)
    vesti(o, materiale("gomma", *(GOMMA if not vecchia else ((0.075, 0.068, 0.06), 0.0, 0.95))))
    rifinisci(o, 35)
    o.name = ID
    return o


if __name__ == "__main__":
    genera(ID, crea)
