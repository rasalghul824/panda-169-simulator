"""Posizioni dell'impianto freni, le stesse di game/script/impianto_freni.gd. mm, coordinate del gioco: vedi tests/sterzo.py."""
import numpy as np
import trimesh
from misure import scheda, solidi
from sterzo import MEZZO, P, R, T, base, specchia, unit

CENTRALI = ["pedale_freno", "servofreno", "pompa_freni", "serbatoio_freni", "centralina_abs", "tubi_freno", "tubo_depressione", "leva_freno_mano"]
IDS = CENTRALI + ["cavo_freno_mano", "tubo_freno_post", "tubo_assale_post", "bottiglia_spurgo", "dado_servofreno", "dado_pompa_freni", "fascetta_tubi_freno"]
S = {i: scheda(i) for i in IDS}
QI = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
SERVO, ABS = P["servofreno"], P["abs"]
POMPA = SERVO - [0, 0, 106.0]
POST = P["posteriore"]


def pezzi(id_, n=0):
    v = list(S[id_]["varianti"])
    return solidi(S[id_], v[min(n, len(v) - 1)])


COL_PEDALE = ("asta", "puntale", "piatto", "corpo_valvola", "filtro", "piattello", "disco")
MOLLA_SERVO = (15.8, 104.35)        # dalla paratia: appoggio sul piatto e sul guscio davanti


def servo_premuto(corsa, n=0):
    """Interno del servofreno col pedale premuto: il centro avanza, il bordo della membrana resta fermo, la molla si accorcia. Come ImpiantoFreni."""
    out = {}
    for k, m in pezzi("servofreno", n).items():
        m = m.copy()
        v = m.vertices.copy()
        if k in COL_PEDALE:
            v[:, 2] -= corsa
        elif k == "membrana":
            t = np.clip((np.hypot(v[:, 0] - SERVO[0], v[:, 1] - SERVO[1]) - 88) / (112 - 88), 0, 1)
            v[:, 2] -= corsa * (1 - t * t * (3 - 2 * t))
        elif k == "molla":
            fermo = SERVO[2] - MOLLA_SERVO[1]
            v[:, 2] = fermo + (v[:, 2] - fermo) * (1 - corsa / (MOLLA_SERVO[1] - MOLLA_SERVO[0]))
        m.vertices = v
        out[k] = m
    return out


def dadi():
    i, j = QI["servofreno"]["interasse_prigionieri"] / 2, QI["pompa_freni"]["interasse_fori"] / 2
    s, p = sum(pezzi("dado_servofreno").values()), sum(pezzi("dado_pompa_freni").values())
    # +Y del pezzo guarda verso la faccia d'appoggio: in avanti in abitacolo, indietro sulla pompa.
    out = {f"dado servo {k}": s.copy().apply_transform(T(SERVO + [a * i, d * i, 6.05]) @ base((0, 0, -1), (0, 1, 0))) for k, (a, d) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)))}
    return out | {f"dado pompa {k}": p.copy().apply_transform(T(POMPA + [0, d * j, -10.05]) @ base((0, 0, 1), (0, 1, 0))) for k, d in enumerate((-1, 1))}


FASCETTE = [(25.0, -1092.0, z) for z in (470.0, 760.0, 1050.0, 1340.0)]        # come blender/freni.py


def fascette(n=0):
    return {f"fascetta {k}": m.copy().apply_translation(p) for k, p in enumerate(FASCETTE) for m in pezzi("fascetta_tubi_freno", n).values()}


def davanti(n=0):
    """Pedale, servofreno, pompa, serbatoio, ABS, tubi e dadi."""
    out = {f"{i.split('_')[0]} {k}": m for i in CENTRALI[:-1] for k, m in pezzi(i, n).items()}
    return out | dadi() | fascette(n)


def freno_a_mano():
    out = {"leva " + k: m for k, m in pezzi("leva_freno_mano").items()}
    for v in ("destro", "sinistro"):
        out |= {f"cavo {v} {k}": m for k, m in solidi(S["cavo_freno_mano"], v).items()}
    return out


def dietro(gradi=0.0):
    """Assale, freni e scocca dei due lati, con tubo sull'assale e flessibile, nelle coordinate dell'auto."""
    from posteriore import monta as freno
    from sospensione_post import monta, ruota_assale
    mobile = ruota_assale(gradi)
    lato = monta(0, gradi) | {k: m.copy().apply_transform(mobile) for k, m in freno(0).items()}
    from posteriore import ruota_e_viti
    lato |= {k: m.copy().apply_transform(mobile) for k, m in ruota_e_viti().items() if k.startswith("raccordo")}
    lato |= {"tubo assale " + k: m.copy().apply_transform(mobile) for k, m in pezzi("tubo_assale_post").items()}
    lato = {k: m.copy().apply_translation(POST) for k, m in lato.items()}
    return lato | {k + " sx": specchia(m) for k, m in lato.items()}


def bezier(gradi=0.0, passi=200):
    """Linea del flessibile posteriore: due capi rigidi da 30 mm e in mezzo una curva lunga giusta, come TuboFlessibile."""
    from sospensione_post import punto, ruota_assale
    m = ruota_assale(gradi)
    a, da = punto(m, P["tubo_post_assale"]), m[:3, :3] @ unit(P["tubo_post_assale_verso"])
    c, dc = P["tubo_post_scocca"], unit(P["tubo_post_scocca_verso"])
    L = QI["tubo_freno_post"]["lunghezza_totale"]
    p, q = a + da * 30, c - dc * 30
    t = np.linspace(0, 1, passi)[:, None]

    def curva(k):
        return (1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * (p + da * k) + 3 * (1 - t) * t ** 2 * (q - dc * k) + t ** 3 * q
    basso, alto = 0.0, 2 * L
    for _ in range(40):
        k = (basso + alto) / 2
        basso, alto = (basso, k) if np.linalg.norm(np.diff(curva(k), axis=0), axis=1).sum() > L - 60 else (k, alto)
    return np.vstack([a, curva(k), c]), np.linalg.norm(q - p) / (L - 60)


def raggio_minimo(p):
    u, v = p[1:-1] - p[:-2], p[2:] - p[1:-1]
    k = np.linalg.norm(np.cross(u, v), axis=1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) * np.linalg.norm(p[2:] - p[:-2], axis=1)) * 2
    return 1 / k[2:-2].max()
