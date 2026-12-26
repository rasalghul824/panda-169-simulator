"""Frizione e cambio montati e in moto: posizioni da game/dati/cambio.json (scritto da blender/cambio.py), gli stessi conti di game/script/cambio.gd.

Sistema del motore, mm: x = basso, y = distribuzione, z = indietro. Angoli in gradi, orari visti dalla distribuzione.
marcia: "" = folle, "1".."5", "R". innesto 0-1. primario = gradi del primario. pedale 0 = su, 1 = premuto.
"""
import json
from functools import lru_cache

import manifold3d
import numpy as np
import trimesh
from misure import GAME, insieme, scheda, solidi
from motore import orario, sede, urti  # noqa: F401

DATI = json.loads((GAME / "dati/cambio.json").read_text(encoding="utf-8"))
MOTI, SEDI = DATI["moti"], {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
R, T = trimesh.transformations.rotation_matrix, trimesh.transformations.translation_matrix
SEC, DIFF, RINVIO = MOTI["secondario"], MOTI["differenziale"], MOTI["rinvio"]
CUSCINETTI = ("cuscinetto_primario", "cuscinetto_secondario", "cuscinetto_differenziale")
MOBILI = {"cursore_sincronizzatore": ("sfera",), "rinvio_selezione": ("leva",), "reggispinta": ("anello",), "spingidisco": ("piatto", "diaframma"), **{c: ("anello_interno", "rulli") for c in CUSCINETTI}}
CON_PRIMARIO = ("albero_primario", "conduttore_quinta", "disco_frizione", "dado_quinta primario")
CON_SECONDARIO = ("rullo_sincronizzatore", "molla_sincronizzatore", "cursore_sincronizzatore", "albero_secondario", "mozzo_", "manicotto_", "anello_sincronizzatore", "dado_quinta secondario")
CON_CORONA = ("corona_differenziale", "scatola_differenziale", "perno_satelliti", "vite_corona")
CON_VOLANO = ("spingidisco", "vite_spingidisco")
FOLLI = {"prima": "1", "seconda": "2", "terza": "3", "quarta": "4", "quinta": "5"}
VERSO = {"1": 1, "3": 1, "5": 1, "2": -1, "4": -1, "R": -1}   # +1 = asta verso il motore
ASTA = {"1": "12", "2": "12", "3": "34", "4": "34", "5": "5r", "R": "5r"}


def giro_folle(marcia, primario):
    """Angolo dell'ingranaggio folle: sempre in presa col primario."""
    a, b = MOTI["marce"][marcia]
    return -primario * a / b


def secondario(marcia, primario, da=0.0):
    """Angolo del secondario in marcia. Innestando, il sincronizzatore lo porta sul dente piu' vicino a `da`."""
    if marcia == "R":
        giusto, n = primario * MOTI["retro"][0] / MOTI["retro"][2], MOTI["retro"][2]
    else:
        giusto, n = giro_folle(marcia, primario), MOTI["denti_innesto"]
    passo = 360.0 / n
    return giusto + passo * round((da - giusto) / passo)


def finale(sec):
    a, b = MOTI["finale"]
    return -sec * a / b


def corsa_frizione(pedale):
    f = MOTI["frizione"]
    a = np.radians(f["angolo"]) * pedale
    return f["braccio"] * np.sin(a) + f["pattino"] * (1 - np.cos(a))


def flessione(r, corsa):
    f = MOTI["frizione"]
    return corsa * (f["fulcro"] - r) / (f["fulcro"] - f["punte"])


def alzata_sfera(corsa):
    """Quanto sale la sfera di scatto con l'asta spostata di `corsa`: rotola sul bordo della gola, poi sul tondo, poi ricade nella gola accanto."""
    r, h, passo = MOTI["scatto"]["sfera"], MOTI["scatto"]["gola"], MOTI["corsa"]
    x = abs(corsa - passo * round(corsa / passo))
    bordo = np.sqrt(r * r - (r - h) ** 2)
    return h - r + np.sqrt(r * r - (bordo - x) ** 2) if x < bordo else h


def rientro(corsa, k):
    """Quanto rientra il rullo (o la pallina) col manicotto spostato di `corsa`: esce dalla tacca, scorre sotto i denti, e in fondo si affaccia dal bordo."""
    s = MOTI["sincro"]
    r, h, x, meta = s["raggio"], s["scende"], abs(corsa), s["meta"][k]
    bordo = np.sqrt(r * r - (r - h) ** 2)
    if x < bordo:
        return h - r + np.sqrt(r * r - (bordo - x) ** 2)
    return h if x <= meta else h - r + np.sqrt(r * r - min(x - meta, r) ** 2)


class Stato:
    def __init__(self, marcia="", innesto=1.0, primario=0.0, sec=0.0, pedale=0.0, volano=None, ruote=None):
        self.marcia, self.innesto, self.primario, self.pedale = marcia, innesto if marcia else 0.0, primario, pedale
        self.sec = secondario(marcia, primario, sec) if marcia else sec
        self.volano = primario if volano is None else volano
        self.diff = finale(self.sec)
        self.ruote = (self.diff, self.diff) if ruote is None else ruote   # destra, sinistra
        self.asta = {k: 0.0 for k in ("12", "34", "5r")}
        if marcia:
            self.asta[ASTA[marcia]] = VERSO[marcia] * MOTI["corsa"] * self.innesto

    def piano(self):
        """Altezza a cui sta il dito del comando: prima si sceglie il piano, poi si innesta."""
        if not self.marcia:
            return MOTI["piano_folle"]
        return MOTI["piano_folle"] + (MOTI["piani"][self.marcia] - MOTI["piano_folle"]) * min(self.innesto * 5, 1.0)

    def rinvio(self):
        """Il rinvio va al contrario dell'asta, e solo verso la retro."""
        return max(0.0, -self.asta["5r"]) * MOTI["corsa_rinvio"] / MOTI["corsa"]


def dove(nome, st, materiale=None):
    v = SEDI[nome]
    i, m = v["id"], sede(v)
    comincia = lambda voci: any(nome.startswith(x) for x in voci)  # noqa: E731
    if i in CUSCINETTI:
        asse, g = {"cuscinetto_primario": ((0, 0), st.primario), "cuscinetto_secondario": (SEC, st.sec), "cuscinetto_differenziale": (DIFF, st.diff)}[i]
        return orario(g * {None: 0, "anello_interno": 1, "rulli": 0.5}[materiale], *asse) @ m
    if i == "reggispinta":
        return T([0, corsa_frizione(st.pedale), 0]) @ orario(st.volano if materiale else 0) @ m
    if i == "forcella_frizione":
        z, s = MOTI["frizione"]["albero"]
        return R(np.radians(MOTI["frizione"]["angolo"]) * st.pedale, [-1, 0, 0], [0, -s, z]) @ m
    if comincia(CON_VOLANO):
        su = flessione(MOTI["frizione"]["piatto"], corsa_frizione(st.pedale)) if materiale == "piatto" else 0
        return T([0, su, 0]) @ orario(st.volano) @ m
    if comincia(CON_PRIMARIO):
        return orario(st.primario) @ m
    for n, k in FOLLI.items():
        if nome == "ingranaggio_" + n:
            return orario(giro_folle(k, st.primario), *SEC) @ m
    if nome.startswith("manicotto_"):
        k = {"manicotto_12": "12", "manicotto_sincronizzatore 34": "34", "manicotto_sincronizzatore 5": "5r"}[nome]
        return T([0, st.asta[k], 0]) @ orario(st.sec, *SEC) @ m
    if nome.startswith(("rullo_sincronizzatore", "molla_sincronizzatore", "cursore_sincronizzatore")):
        k = nome.split()[1]
        giu = rientro(st.asta["5r" if k == "5" else k], k)
        dentro = np.eye(4)
        if i == "molla_sincronizzatore":
            dentro[1, 1] = 1 - giu / MOTI["sincro"]["molla"]
        elif i == "rullo_sincronizzatore" or materiale == "sfera":
            dentro[1, 3] = -giu
        return orario(st.sec, *SEC) @ m @ dentro
    if comincia(CON_SECONDARIO):
        return orario(st.sec, *SEC) @ m
    if nome.startswith(("forcella_", "asta_")):
        return T([0, st.asta["5r" if "5" in i else i.split("_")[1]], 0]) @ m
    if i == "ingranaggio_retro":
        g = -st.primario * MOTI["retro"][0] / MOTI["retro"][1] if st.marcia == "R" else 0.0
        return T([0, st.rinvio(), 0]) @ orario(g, *RINVIO) @ m
    if i in ("sfera_scatto", "molla_scatto"):   # la molla si accorcia tra sfera e grano
        su = alzata_sfera(st.asta[nome.split()[1]])
        k = np.eye(4)
        k[1, 1] = 1 - su / MOTI["scatto"]["molla"]
        return T([0, 0, su]) @ m if i == "sfera_scatto" else m @ k
    if i == "anello_semiasse":
        return orario(st.ruote[int(nome[-1])], *DIFF) @ m
    if i == "leva_retro":
        z, s = MOTI["fulcro"]
        a = MOTI["braccio_asta"]
        d = max(0.0, -st.asta["5r"])
        g = np.arcsin((d - 4) / a) - np.arcsin(-4 / a)
        return R(g, [1, 0, 0], [0, -s, z]) @ m
    if i == "rinvio_selezione" and materiale:   # la forca segue il collare
        u, z = MOTI["rinvio_selezione"]["perno"]
        s = MOTI["comando"][1]
        return R(np.arcsin((st.piano() - MOTI["piano_folle"]) / MOTI["rinvio_selezione"]["braccio"]), [0, 1, 0], [-u, -s, z]) @ m
    if i == "albero_comando":
        z, s = MOTI["comando"]
        piano = st.piano()
        y = st.asta[ASTA[st.marcia]] if st.marcia else 0.0
        return T([-(piano - MOTI["piano_folle"]), 0, 0]) @ R(np.arcsin(y / MOTI["raggio_dito"]), [1, 0, 0], [0, -s, z]) @ m
    if comincia(CON_CORONA):
        return orario(st.diff, *DIFF) @ m
    if i == "planetario":
        return orario(st.ruote[int(nome[-1])], *DIFF) @ m
    if i == "satellite":
        a, b = MOTI["bevel"]
        g = np.radians((st.ruote[0] - st.diff) * a / b)
        c = [-DIFF[0], -MOTI["centro_differenziale"], DIFF[1]]
        # Gira sul perno mentre il perno gira con la scatola: i due satelliti in versi opposti.
        return orario(st.diff, *DIFF) @ R(g * (1 if nome.endswith("0") else -1), [-1, 0, 0], c) @ m
    return m


@lru_cache(None)
def corpi(id_, variante=0):
    s = solidi(S[id_], list(S[id_]["varianti"])[variante])
    mobili = MOBILI.get(id_, ())
    fermo = [k for k in s if k not in mobili]
    return {**({None: insieme(s, *fermo)} if fermo else {}), **{k: s[k] for k in mobili}}


def solido(m):
    return manifold3d.Manifold(manifold3d.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))


@lru_cache(None)
def _manifold(id_, materiale):
    return solido(corpi(id_)[materiale])


def diaframma(corsa):
    """Il diaframma flesso: ogni punto si sposta in proporzione alla distanza dal fulcro."""
    m = corpi("spingidisco")["diaframma"].copy()
    m.vertices = m.vertices + np.outer(flessione(np.hypot(m.vertices[:, 0], m.vertices[:, 2]), corsa), [0, 1, 0])
    return solido(m)


def montati(st, solo=None):
    out = {}
    for n, v in SEDI.items():
        if solo and not any(n.startswith(x) for x in solo):
            continue
        for k in corpi(v["id"]):
            m = diaframma(corsa_frizione(st.pedale)) if k == "diaframma" else _manifold(v["id"], k)
            out[n + (f" {k}" if k else "")] = m.transform(dove(n, st, k)[:3])
    return out
