"""Il tubo freno posteriore: una curva sola, come `piega_libera` in game/script/tubo_flessibile.gd. Nel sistema del disco posteriore. Chi cambia uno cambia l'altro."""
import numpy as np

from tubo import PASSO, Tubo, _curva, _u


class TuboPost(Tubo):
    def __init__(self, q, posti, attacco):
        t = posti["tubo"]
        a, da, b, db = np.array(attacco, float), _u(t["verso"]), np.array(t["capo"], float), _u(t["verso_capo"])
        s0, s1, n = q["fine_occhiello"], q["fine_guaina"], q["lunghezza_totale"]
        p, q_ = a + da * s0, b - db * (n - s1)
        self.tensione = np.linalg.norm(q_ - p) / (s1 - s0)
        c = _curva(p, da, q_, db, s1 - s0)
        self.punti = np.array([a + da * s if s <= s0 else c(s - s0) if s < s1 else b - db * (n - s) for s in (i * PASSO for i in range(int(n / PASSO) + 1))])

    def piega(self, m):
        return super().piega(m, (0.0, 1.0, 0.0))  # l'asse dell'occhiello e' radiale
