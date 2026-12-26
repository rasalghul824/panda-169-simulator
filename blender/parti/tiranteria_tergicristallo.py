"""Tiranteria del tergicristallo (disegno Fiat 2046915): telaio con due canotti, due alberi con la leva, due aste. In sede, a riposo."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import tergi as T  # noqa: E402
from auto import asta, finito, giro, meno, piastra  # noqa: E402
from cellula import RIPIANO, scatola  # noqa: E402
from comune import fondi  # noqa: E402
from elettrico import SU, SX, V  # noqa: E402
from minuteria import gambo, genera, quote  # noqa: E402
from tergi import PERNI, PIANO as P  # noqa: E402

ID = "tiranteria_tergicristallo"


def lamiera(punti, u0, u1):
    """Lastra tra due u, col contorno in (v, w)."""
    return piastra(punti, P.p(u0, 0, 0), P.v, P.w, u1 - u0, 0)


def crea(variante="buona"):
    q = quote(ID)
    s, r, rt = q["spessore"], q["diametro_perno"] / 2, q["diametro_tubo"] / 2
    t = lambda u, v, w0, w1, raggio, k=0.4, n=40: asta(P.p(u, v, w0), P.p(u, v, w1), raggio, n, k)  # noqa: E731
    (gu, gv, gw), (pu, pv, pw) = PERNI["guida"], PERNI["pass"]
    telaio = asta(P.p(pu - 22.0, T.V_TUBO, T.W_TUBO), P.p(gu + 22.0, T.V_TUBO, T.W_TUBO), rt, 48, 0.4)
    for u, v in ((gu, gv), (pu, pv)):
        fondi(telaio, t(u, v, -46.8, -31.5, 12.5, 0.6, 48))
    # Piastra del motorino e due nervature che passano sotto le aste.
    mu, mv = T.MANOVELLA
    base = T.W_MOTORE + 20.05
    piano = piastra([(mu - 36.0, mv - 32.0), (mu + 36.0, mv - 32.0), (mu + 36.0, -10.0), (mu - 36.0, -10.0)], P.p(0, 0, base), P.u, P.v, s, 0)
    for u in (mu - 35.4, mu + 32.3):
        fondi(piano, lamiera([(-97.0, base + 0.5), (-9.0, base + 0.5), (-9.0, T.W_TUBO), (-20.0, T.W_TUBO), (-26.0, -57.0), (-97.0, base + s + 3.0)], u, u + s))
    fondi(telaio, piano)
    # Orecchie verso il ripiano della paratia.
    viti = T.viti_tiranteria()
    for k, (u, d) in enumerate(((gu, 1.0), (pu, -1.0))):
        c = viti[k][0]
        su0, su1 = RIPIANO - 0.05 - s, RIPIANO - 0.05
        y, z = c.y, c.z
        a = P.p(u + d * 18.0, T.V_TUBO, T.W_TUBO)
        fondi(telaio, scatola(su0, su1, y - (13.3 if d > 0 else 18.0), y + (18.0 if d > 0 else 13.7), z - 14.1, z + 12.7, 0))
        fondi(telaio, asta(V((-(su0 - 3.2), y + (13.5 if d > 0 else -13.5), z - 2.0)), a, 5.0, 24, 0))
    meno(telaio, [t(u, v, -80.0, -10.0, r + 0.1, 0) for u, v in ((gu, gv), (pu, pv))] + [t(mu, mv, -90.0, -60.0, 8.0, 0)] + [asta(p - v * 9, p + v * 9, 3.4, 32, 0) for p, v in viti])
    pezzi = [(telaio, "telaio", ((0.10, 0.10, 0.105), 0.4, 0.5))]
    z = quote("dado_tergicristallo")
    fm, passo = q["diametro_filetto"] / 2, q["passo_filetto"]
    bianco = ((0.62, 0.62, 0.60), 1.0, 0.4) if variante == "buona" else ((0.34, 0.17, 0.08), 0.5, 0.9)
    for k in ("guida", "pass"):
        u, v, w = PERNI[k]
        a, p, m = T._leva(k, T.G0)
        # Albero: liscio nel canotto, millerighe, poi il filetto; sotto la leva.
        lung = z["altezza"] + 1.4
        testa = P.p(u, v, w)
        albero = asta(P.p(u, v, T.W_LEVA - 3.0), testa - P.w * 9.0, r, 40, 0.3)
        fondi(albero, asta(testa - P.w * 9.4, testa - P.w * 0.3, 5.2, 24, 0.3))
        fondi(albero, _filetto(testa, fm, passo, lung))
        d = V((p[0] - u, p[1] - v, 0)).normalized()
        largo = V((-d.y, d.x, 0))
        contorno = [(-9.0, -9.0), (T.LEVA + 7.0, -7.0), (T.LEVA + 7.0, 7.0), (-9.0, 9.0)]
        fondi(albero, piastra(contorno, P.p(u, v, T.W_LEVA - 1.5), P.verso(d), P.verso(largo), 3.0, 0.4))
        fondi(albero, t(p[0], p[1], T.W_LEVA, T.W_ASTA[k] + 3.8, 4.0, 0.5, 32))
        pezzi.append((albero, f"leva_{k}", bianco))
        # Asta: barra con due occhi.
        w = T.W_ASTA[k]
        barra = asta(P.p(m[0], m[1], w), P.p(p[0], p[1], w), 3.2, 24, 0.2)
        for c in (m, p):
            fondi(barra, t(c[0], c[1], w - 3.4, w + 3.4, 8.5, 0.5, 36))
        meno(barra, [t(c[0], c[1], w - 9.0, w + 9.0, 4.15, 0, 36) for c in (m, p)])
        pezzi.append((barra, f"asta_{k}", ((0.55, 0.55, 0.53), 1.0, 0.45)))
    return finito(ID, pezzi)


def _filetto(testa, r, passo, lung):
    """Gambo filettato che esce dalla testa dell'albero, verso fuori."""
    return giro([(0, 0.5), (0, -lung), *gambo(r, passo, lung), (r - 0.9, 0.5)][1:] + [(0, 0.5)], testa, -P.w, 48)


if __name__ == "__main__":
    genera(ID, crea)
