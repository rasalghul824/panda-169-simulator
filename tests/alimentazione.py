"""Alimentazione montata: posizioni, contorni del serbatoio e litri da game/dati/alimentazione.json (scritto da blender/alimentazione.py), gli stessi conti di game/script/alimentazione.gd.

Coordinate dell'auto, mm: x = basso, y = verso la ruota destra, z = indietro.
"""
import json
from functools import lru_cache

import numpy as np
from cambio import solido
from misure import GAME, insieme, scheda, solidi
from motore import sede

DATI = json.loads((GAME / "dati/alimentazione.json").read_text(encoding="utf-8"))
MOTI = DATI["moti"]
LINEE = {k: np.array(v, float) for k, v in DATI["linee"].items()}
ASSI = {k: np.array(v, float) for k, v in DATI["tubi"].items()}
LITRI = np.array(DATI["litri"])
CONTORNI = [(su, np.array(c)) for su, c in DATI["contorni"]]
SEDI = {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}


def livello(litri):
    """Quota del pelo della benzina, mm sopra il centro ruota."""
    return float(np.interp(litri, LITRI[:, 1], LITRI[:, 0]))


def litri(su):
    return float(np.interp(su, LITRI[:, 0], LITRI[:, 1]))


def sezione(su):
    """Contorno (y, z) dell'interno alla quota su."""
    for (a, p), (c, q) in zip(CONTORNI, CONTORNI[1:]):
        if a <= su <= c:
            return p + (q - p) * (su - a) / (c - a)
    return CONTORNI[0][1] if su < CONTORNI[0][0] else CONTORNI[-1][1]


def galleggiante(litri_):
    """Gradi del braccio sopra l'orizzontale."""
    su = np.clip(livello(litri_), *MOTI["corsa_galleggiante"])
    return float(np.degrees(np.arcsin(np.clip((su + MOTI["perno_galleggiante"][0]) / MOTI["braccio"], -1, 1))))


def indicati(litri_):
    """Litri che legge lo strumento: il galleggiante si ferma ai suoi estremi."""
    p = MOTI["perno_galleggiante"][0]
    return litri(-p + MOTI["braccio"] * np.sin(np.radians(galleggiante(litri_))))


def pezzi(id_, variante):
    """{materiale: solido}. Le macchie dipinte non sono solidi a parte."""
    s = solidi(S[id_], variante)
    for macchia, sotto in (("alone", "plastica"), ("morchia", "plastica")):
        if macchia in s:
            s[sotto] = insieme(s, sotto, macchia)
            del s[macchia]
    return s


@lru_cache(None)
def _manifold(id_, variante, materiale):
    return solido(pezzi(id_, list(S[id_]["varianti"])[variante])[materiale])


def montati(variante=0):
    """{nome materiale: Manifold}. La benzina bagna serbatoio e pompa: resta fuori."""
    out = {}
    for n, v in SEDI.items():
        k = min(variante, len(S[v["id"]]["varianti"]) - 1)
        for m in pezzi(v["id"], list(S[v["id"]]["varianti"])[k]):
            if m != "benzina":
                out[f"{n} {m}"] = _manifold(v["id"], k, m).transform(sede(v)[:3])
    return out
