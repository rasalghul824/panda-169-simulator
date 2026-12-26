"""Tergicristallo e lavavetri montati e in moto: posizioni e tabella dei moti da game/dati/tergi.json (blender/tergi.py). Stessi conti di game/script/tergi.gd: cambiarli insieme."""
import json
from functools import lru_cache

import numpy as np
import trimesh
from elettrico import manifold, sede
from misure import GAME, scheda, solidi

DATI = json.loads((GAME / "dati/tergi.json").read_text(encoding="utf-8"))
SEDI = {v["nome"]: v for v in DATI["sedi"]}
MOTI = DATI["moti"]
IDS = sorted({v["id"] for v in SEDI.values()})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
gira = trimesh.transformations.rotation_matrix
FASI = np.array(MOTI["fasi"])


@lru_cache(None)
def mesh(id_, variante=0):
    v = list(S[id_]["varianti"])
    return solidi(S[id_], v[min(variante, len(v) - 1)])


@lru_cache(None)
def corpi(id_, variante=0):
    return {k: manifold(m) for k, m in mesh(id_, variante).items()}


def fase(giro):
    """Riga della tabella a `giro` (0-1): manovella, leva e asta di guida, leva e asta del passeggero, alzate dei bracci. Gradi."""
    k = giro % 1.0 * (len(FASI) - 1)
    i = min(int(k), len(FASI) - 2)
    return FASI[i] + (FASI[i + 1] - FASI[i]) * (k - i)


ALZATO = -35.0   # gradi: per cambiare le spazzole il braccio si alza dal vetro


def moto(nome, giro=0.0, cofano=0.0, alzato=0.0):
    """Matrice dalla sede alla posizione. giro: 0-1 della manovella; cofano: 0-1 dell'apertura; alzato: 0-1 dei bracci."""
    asse = MOTI["asse"]
    f = fase(giro)
    r = lambda gradi, a, p: gira(np.radians(gradi), a, p)  # noqa: E731
    if nome in ("motorino_tergicristallo manovella", "motorino_tergicristallo perno"):
        return r(f[0], asse, MOTI["manovella"])
    for k, i, j in (("guida", 1, 5), ("pass", 3, 6)):
        d = MOTI[k]
        if nome.endswith(f"leva_{k}") or nome in (f"braccio_tergicristallo_{k} attacco", f"dado_tergicristallo {k} zinco"):
            return r(f[i], asse, d["perno"])
        if nome.startswith((f"braccio_tergicristallo_{k}", f"spazzola_tergicristallo_{k}")):
            return r(f[i], asse, d["perno"]) @ r(f[j] + ALZATO * alzato, d["asse_cerniera"], d["cerniera"])
        if nome.endswith(f"asta_{k}"):
            p = np.array([*d["perno_asta"], 1.0])
            q = r(f[0], asse, MOTI["manovella"]) @ p
            t = np.eye(4)
            t[:3, 3] = (q - p)[:3]
            return t @ r(f[i + 1], asse, d["perno_asta"])
    if nome.startswith("ugello_lavacristallo") or nome == "tubo_lavacristallo cofano":
        from carrozzeria import MOTI as C
        return r(C["apertura"] * cofano, [0, 1, 0], C["perno_cofano"])
    return np.eye(4)


def montati(variante=0, senza=(), **stato):
    """{nome materiale: Manifold}"""
    out = {}
    for n, v in SEDI.items():
        if v["id"] in senza:
            continue
        for k, m in corpi(v["id"], variante).items():
            nome = f"{n} {k}"
            out[nome] = m.transform((moto(nome, **stato) @ sede(v))[:3])
    return out


def motorino(giro=0.0):
    """Il motorino N15 e' del gruppo elettrico: qui con la manovella che gira."""
    import elettrico as E
    return {f"motorino_tergicristallo {k}": m.transform(moto(f"motorino_tergicristallo {k}", giro)[:3]) for k, m in E.corpi("motorino_tergicristallo").items()}
