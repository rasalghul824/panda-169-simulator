"""Il tubo freno piegato come fa game/script/tubo_flessibile.gd, nel sistema del disco. Chi cambia uno cambia l'altro."""
import numpy as np

PASSO, MEZZO_GOMMINO = 5.0, 12.5


def _u(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def _curva(p, dp, q, dq, lungo):
    """Curva di Bezier con la lunghezza voluta: si allargano le tangenti finche' non torna."""
    t = np.linspace(0, 1, 400)[:, None]
    basso, alto = 0.0, lungo * 2
    for _ in range(26):
        m = (basso + alto) / 2
        c = (1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * (p + dp * m) + 3 * (1 - t) * t * t * (q - dq * m) + t ** 3 * q
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        if s[-1] > lungo:
            alto = m
        else:
            basso = m
    return lambda d: np.array([np.interp(d, s, c[:, k]) for k in range(3)])


class Tubo:
    def __init__(self, q, posti, attacco, capo=None, verso_capo=None, sganciato=0.0):
        """attacco = centro dell'occhiello, in mm. capo e verso_capo: dove e' finito l'attacco della scocca, se si e' mossa.
        sganciato: 1 = il gommino e' fuori dalla sua staffa e il tubo fa una curva sola."""
        t = posti["tubo"]
        a, da, g, dg, b, db = np.array(attacco, float), _u(t["verso"]), np.array(t["gommino"]), _u(t["verso_gommino"]), np.array(t["capo"] if capo is None else capo, float), _u(t["verso_capo"] if verso_capo is None else verso_capo)
        s0, sg, s1, n = q["fine_occhiello"], q["posizione_gommino"], q["fine_guaina"], q["lunghezza_totale"]
        if sganciato:
            p, q_ = a + da * s0, b - db * (n - s1)
            c = _curva(p, da, q_, db, s1 - s0)
            g = g + (c(sg - s0) - g) * sganciato
            dg = _u(dg + (_u(c(sg - s0 + 2) - c(sg - s0 - 2)) - dg) * sganciato)
        l1, l2 = sg - MEZZO_GOMMINO - s0, s1 - sg - MEZZO_GOMMINO
        p1, q1, p2, q2 = a + da * s0, g - dg * MEZZO_GOMMINO, g + dg * MEZZO_GOMMINO, b - db * (n - s1)
        self.tensione = max(np.linalg.norm(q1 - p1) / l1, np.linalg.norm(q2 - p2) / l2)
        c1, c2 = _curva(p1, da, q1, dg, l1), _curva(p2, dg, q2, db, l2)
        punti = []
        for i in range(int(n / PASSO) + 1):
            s = i * PASSO
            punti.append(a + da * s if s <= s0 else c1(s - s0) if s < sg - MEZZO_GOMMINO else g + dg * (s - sg) if s <= sg + MEZZO_GOMMINO
                         else c2(s - sg - MEZZO_GOMMINO) if s < s1 else b - db * (n - s))
        self.punti = np.array(punti)

    def raggio_minimo(self):
        a, b, c = self.punti[:-4], self.punti[2:-2], self.punti[4:]
        lati = [np.linalg.norm(x, axis=1) for x in (b - a, c - b, c - a)]
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        k = area > 1e-3
        return (lati[0][k] * lati[1][k] * lati[2][k] / (2 * area[k])).min()

    def piega(self, m, verso_x=(0.0, 0.0, 1.0)):
        """m = tubo disteso negli assi di Blender (z = lungo il tubo)."""
        p, n = self.punti, len(self.punti)
        t = np.array([_u(p[min(i + 1, n - 1)] - p[max(i - 1, 0)]) for i in range(n)])
        x = [_u(np.array(verso_x) - t[0] * np.dot(verso_x, t[0]))]
        for i in range(1, n):  # trasporto senza torsione
            asse = np.cross(t[i - 1], t[i])
            v, c = x[-1], np.dot(t[i - 1], t[i])
            v = v * c + np.cross(asse, v) + asse * np.dot(asse, v) / (1 + c)
            x.append(_u(v - t[i] * np.dot(v, t[i])))
        x = np.array(x)
        w = np.cross(x, t)
        v = m.vertices
        k = np.clip(v[:, 2] / PASSO, 0, n - 1)
        i = np.minimum(k.astype(int), n - 2)
        f = (k - i)[:, None]

        def osso(j):
            return p[j] + x[j] * v[:, :1] - w[j] * v[:, 1:2] + t[j] * (v[:, 2] - j * PASSO)[:, None]

        out = m.copy()
        out.vertices = osso(i) * (1 - f) + osso(i + 1) * f
        return out
