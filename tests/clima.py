"""Climatizzatore montato: posizioni da game/dati/clima.json (scritto da blender/clima.py), gli stessi conti di game/script/clima.gd. Coordinate dell'auto, mm: x = basso, y = verso la ruota destra, z = indietro."""
import json
from functools import lru_cache

from cambio import solido
from misure import GAME, insieme, scheda, solidi
from motore import sede

DATI = json.loads((GAME / "dati/clima.json").read_text(encoding="utf-8"))
MOTI, LINEE = DATI["moti"], DATI["linee"]
SEDI = {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
AL_POSTO_DI = ("cinghia_servizi", "puleggia_albero_motore", "alternatore", "supporto_motore", "vite_accessori alternatore")     # pezzi del motore senza clima che qui sono diversi


@lru_cache(None)
def pezzi(id_, variante=0):
    v = list(S[id_]["varianti"])
    s = solidi(S[id_], v[min(variante, len(v) - 1)])
    if "olio" in s:             # macchia dipinta sulle alette: insieme sono un solido solo
        s["alette"] = insieme(s, "alette", "olio")
        del s["olio"]
    return s


@lru_cache(None)
def _solido(id_, variante, materiale):
    return solido(pezzi(id_, variante)[materiale])


def montati(variante=0, senza=("stazione_clima",)):
    """{"nome materiale": Manifold}"""
    return {f"{n} {m}": _solido(v["id"], variante, m).transform(sede(v)[:3]) for n, v in SEDI.items() if v["id"] not in senza for m in pezzi(v["id"], variante)}
