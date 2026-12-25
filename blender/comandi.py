"""Comandi di frizione e cambio: pedale, leva, cavi. Coordinate dell'auto, come blender/auto.py: x = basso, y = verso la ruota destra, z = indietro.

Le lunghezze dei cavi sono di catalogo: qui gli attacchi stanno dove le parti scoperte tornano giuste, e il percorso delle guaine si stira finche' misura il dovuto.
`python3 blender/comandi.py` scrive game/dati/comandi.json: attacchi, leve e posizioni, letti da tests/comandi.py e game/script/comandi.gd.
"""
import json
import math

from cambio import COLLO_CAPO, FINE_GUAINA, OCCHIO, SFERA_INNESTO, SFERA_SELEZIONE, verso_y  # noqa: F401
from auto import ACCIAIO, GOMMA, PLASTICA, asta, b, blocco, finito, giro, lunghezza, meno, morbida, piastra, punto, somma, tubo  # noqa: F401
from comune import DATI, fondi, posa, sottrai  # noqa: F401
from comandi_sfere import palla, sfera_con_gambo, terminale  # noqa: F401
from minuteria import FASE, ZINCO, esagono, femmina, filetto, genera, quote  # noqa: F401
from mathutils import Vector

DX, SU, DIETRO = Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1))
SX, GIU, AVANTI = -DX, -SU, -DIETRO
MOTORE = punto("motore")
PARATIA = punto("servofreno").z
FILO = ((0.45, 0.45, 0.46), 1.0, 0.45)
RUGGINE = ((0.27, 0.13, 0.06), 0.4, 0.85)

QP, QL = quote("pedale_frizione"), quote("leva_cambio")
CAVI = {"frizione": "cavo_frizione", "innesto": "cavo_innesto", "selezione": "cavo_selezione"}
QV = {k: quote(i) for k, i in CAVI.items()}


def dal_motore(p):
    """(altezza, s, indietro) del cambio -> punto dell'auto."""
    return Vector((-p[0], -p[1], p[2])) + MOTORE


# --- Lato cambio ------------------------------------------------------------------------------------------------------
SNODO = {"frizione": dal_motore(OCCHIO), "innesto": dal_motore(SFERA_INNESTO), "selezione": dal_motore(SFERA_SELEZIONE)}
USCITA = {k: Vector((p.x, p.y, FINE_GUAINA[k] + MOTORE.z)) for k, p in SNODO.items()}   # fine della guaina
SCOPERTO = {k: q["lunghezza"] - q["lunghezza_guaina"] for k, q in QV.items()}
OLTRE = QV["frizione"]["sporgenza_tirante"]

# --- Lato abitacolo ---------------------------------------------------------------------------------------------------
PERNO_PEDALE = punto("frizione_perno")
ANGOLO_PEDALE = 2 * math.asin(QP["corsa"] / 2 / QP["braccio_lungo"])
_a = ANGOLO_PEDALE / 2
GANCIO = PERNO_PEDALE + Vector((-QP["braccio_corto"] * math.cos(_a), 0, -QP["braccio_corto"] * math.sin(_a)))
ARRETRATO = 78.0                    # il gommino a riposo sta dietro il perno: a fondo corsa non deve toccare la paratia
PIEDE = PERNO_PEDALE + Vector((math.sqrt(QP["braccio_lungo"] ** 2 - ARRETRATO ** 2), 0, ARRETRATO))
PERNO_LEVA = punto("leva_cambio_perno")
SFERA_BASSA = PERNO_LEVA + GIU * QL["braccio_innesto"]
SFERA_LATO = PERNO_LEVA + SX * QL["braccio_laterale"]
PERNO_SQUADRETTA = SFERA_LATO + DIETRO * QL["braccio_rinvio"]
SFERA_ALTA = PERNO_SQUADRETTA + SU * QL["braccio_cavo"]


def _davanti(p, k):
    """Fine della guaina davanti a p, alla distanza che completa la parte scoperta del cavo."""
    resto = SCOPERTO[k] - (USCITA[k] - SNODO[k]).length - (OLTRE if k == "frizione" else 0)
    return p - DIETRO * resto


ATTACCO = {"frizione": GANCIO, "innesto": SFERA_BASSA, "selezione": SFERA_ALTA}
ENTRATA = {k: _davanti(p, k) for k, p in ATTACCO.items()}

# Punti intermedi delle guaine. I due delle marce rifatti con la leva 180 mm piu' indietro: stesse lunghezze di catalogo, almeno 15 mm da tutto. Trovati cercando curve da 75 mm che non toccano niente. L'ultimo numero e' il punto che si sposta per far tornare la lunghezza.
_VIA = {
    "frizione": ([(0, 0, 45)], [(-322, -862, 203), (-507, -1069, 118)], [(0, 0, -60)], 3),
    "innesto": ([(0, 0, 47.5)], [(-215.5, -878.2, 251.9), (-75.8, -838.2, 249.0), (-101.2, -709.7, 169.1), (-251.2, -668.1, 256.5), (-251.2, -668.1, 390.0)], [(0, 0, -41.3)], 3),
    "selezione": ([(0, 0, 41.8)], [(-212.8, -927.1, 265.6), (-173.0, -830.0, 296.0), (-214.8, -749.5, 227.2), (-346.7, -738.1, 255.0), (-346.7, -738.1, 380.0)], [(0, 0, -33.8)], 3),
}


def guaina(k, passo=5.0):
    """Linea d'asse della guaina dal cambio all'abitacolo, lunga quanto dice il catalogo."""
    prima, mezzo, dopo, quale = _VIA[k]
    p = [USCITA[k]] + [USCITA[k] + Vector(v) for v in prima] + [Vector(v) for v in mezzo] + [ENTRATA[k] + Vector(v) for v in dopo] + [ENTRATA[k]]
    corda = (p[quale - 1] + p[quale + 1]) / 2
    fuori = (p[quale] - corda).normalized()

    def linea(d):
        return morbida(p[:quale] + [p[quale] + fuori * d] + p[quale + 1:], 75.0, passo)
    basso, alto, voluta = -60.0, 60.0, QV[k]["lunghezza_guaina"]
    for _ in range(50):
        m = (basso + alto) / 2
        basso, alto = (m, alto) if lunghezza(linea(m)) < voluta else (basso, m)
    assert abs(lunghezza(linea(m)) - voluta) < 0.05, (k, lunghezza(linea(m)))
    return linea(m)


def tratto(linea, da, a):
    """Pezzo di spezzata tra due distanze dall'inizio."""
    out, s = [], 0.0
    for p, q in zip(linea, linea[1:]):
        d = (q - p).length
        for t in (da, a):
            if s <= t <= s + d and (not out or (p.lerp(q, (t - s) / d) - out[-1]).length > 0.01):
                out.append(p.lerp(q, (t - s) / d))
        if da < s + d < a:
            out.append(q)
        s += d
    return out


# --- Solidi comuni ai tre cavi ----------------------------------------------------------------------------------------
NASCOSTO = 26.0                     # quanto la fune sta dentro la guaina, da ogni lato: scorre senza uscire


def rivestimento(linea, q):
    """Guaina forata ai due capi, dove scorre la fune."""
    rg, rf = q["diametro_guaina"] / 2, q["diametro_fune"] / 2 + 0.6
    o = tubo(linea, rg, 16)
    for l in (linea, linea[::-1]):
        inizio = [l[0] - (l[1] - l[0]).normalized() * 2]
        sottrai(o, tubo(inizio + tratto(l, 0, NASCOSTO + 20), rf, 16))
    return o


def capo(linea, q, naso=0.0):
    """Capo della guaina con la gola per staffa e molletta. naso = beccuccio oltre la fine della guaina."""
    v = (linea[1] - linea[0]).normalized()
    rg, a, z = q["diametro_guaina"] / 2, *COLLO_CAPO
    rf = q["diametro_fune"] / 2 + 1.0
    esterno = ([(rf, -naso), (rf + 1.8, -naso), (rf + 1.8, 0)] if naso else [(rg + 0.06, 0)]) + [(8.5, 0), (8.5, a), (5.5, a), (5.5, z), (8.5, z), (8.5, z + 2.2), (7, z + 2.8), (6.6, 20), (rg + 0.06, 20)]
    if naso:
        esterno += [(rg + 0.06, -0.06), (rf, -0.06)]
    return giro(esterno, linea[0], v, 40)


def gommino(linea):
    """Anello di gomma dove la guaina passa la paratia."""
    for p, q in zip(linea, linea[1:]):
        if (p.z - PARATIA) * (q.z - PARATIA) <= 0 and p.z != q.z:
            c, v = p.lerp(q, (PARATIA - p.z) / (q.z - p.z)), (q - p).normalized()
            return giro([(4.75, -7), (12, -7), (15, -4), (15, -1), (11, -1), (11, 1), (15, 1), (15, 4), (12, 7), (4.75, 7)], c, v, 40)
    raise RuntimeError("la guaina non passa la paratia")


def asta_e_fune(q, c, verso, scoperto, r_sfera, collo=12.0):
    """Stelo rigido che esce dal terminale, poi la fune fin dentro la guaina."""
    rs, rf = q["diametro_stelo"] / 2, q["diametro_fune"] / 2
    fine = scoperto - 32.0
    return giro([(0, r_sfera + collo + 0.03), (rs, r_sfera + collo + 0.03), (rs, fine - 2), (rf, fine), (rf, scoperto + NASCOSTO), (0, scoperto + NASCOSTO)], c, verso, 24)


def cavo_marce(id_, k, variante):
    """Cavo d'innesto o di selezione, con le due estremita' che scattano sulle sfere."""
    q, linea = quote(id_), guaina(k)
    vecchio = variante != "nuovo"
    r = {"innesto": QL["diametro_sfera_innesto"], "selezione": QL["diametro_sfera_selezione"]}[k] / 2
    basso = k == "innesto"          # in abitacolo la sfera d'innesto pende sotto la leva: il terminale ci va da sotto
    rotto = vecchio and k == "selezione"
    plastica = ((0.55, 0.53, 0.46), 0.0, 0.5) if k == "innesto" else ((0.08, 0.10, 0.22), 0.0, 0.5)
    gomma = GOMMA if not (vecchio and k == "innesto") else ((0.11, 0.075, 0.05), 0.0, 0.9)
    filo = RUGGINE if vecchio and k == "innesto" else FILO
    voci = [(rivestimento(linea, q), "guaina", gomma), (gommino(linea), "gommino", GOMMA)]
    for dove, l, c, su, v, sc in (("cambio", linea, SNODO[k], SU, DIETRO, (USCITA[k] - SNODO[k]).length), ("leva", linea[::-1], ATTACCO[k], GIU if basso else SU, AVANTI, (ENTRATA[k] - ATTACCO[k]).length)):
        voci += [(capo(l, q), "capo_" + dove, PLASTICA), (terminale(c, su, v, r, rotto=rotto and dove == "cambio"), "terminale_" + dove, plastica), (asta_e_fune(q, c, v, sc, r), "stelo_" + dove, filo)]
    return finito(id_, voci)


# --- Posizioni --------------------------------------------------------------------------------------------------------
QM = quote("molletta_cavo")
SPESSORE_STAFFA = 3.0
CENTRO_MOLLETTA = COLLO_CAPO[0] + 0.1 + SPESSORE_STAFFA + 0.1 + QM["spessore"] / 2


def sedi():
    """[(nome, id, posizione, base)]. base None = gia' in sede."""
    out = [(i, i, Vector((0, 0, 0)), None) for i in ("pedale_frizione", "cavo_frizione", "registro_frizione", "cavo_innesto", "cavo_selezione", "leva_cambio")]
    for k in ("innesto", "selezione"):
        out.append((f"molletta_cavo {k} cambio", "molletta_cavo", USCITA[k] + DIETRO * CENTRO_MOLLETTA, verso_y(DIETRO, SU)))
        out.append((f"molletta_cavo {k} leva", "molletta_cavo", ENTRATA[k] + AVANTI * CENTRO_MOLLETTA, verso_y(AVANTI, SU)))
    return out


def moti():
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    return {"snodo": {k: r(p) for k, p in SNODO.items()}, "uscita": {k: r(p) for k, p in USCITA.items()}, "attacco": {k: r(p) for k, p in ATTACCO.items()}, "entrata": {k: r(p) for k, p in ENTRATA.items()},
            "perno_pedale": r(PERNO_PEDALE), "piede": r(PIEDE), "angolo_pedale": round(math.degrees(ANGOLO_PEDALE), 5),
            "perno_leva": r(PERNO_LEVA), "pomello": r(PERNO_LEVA + SU * QL["altezza_pomello"]), "sfera_lato": r(SFERA_LATO), "perno_squadretta": r(PERNO_SQUADRETTA)}


if __name__ == "__main__":
    voci = [{"nome": n, "id": i, "p": [round(c, 4) for c in p], **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m in sedi()]
    testo = '{\n"nota": "Scritto da blender/comandi.py: non modificare a mano. mm, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti(), indent=1)
    testo += ',\n"sedi": [\n  ' + ",\n  ".join(json.dumps(v) for v in voci) + "\n]\n}\n"
    (DATI.parent / "comandi.json").write_text(testo, encoding="utf-8")
    print("creato comandi.json:", len(voci), "pezzi")
