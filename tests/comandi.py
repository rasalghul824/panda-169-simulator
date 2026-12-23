"""Comandi di frizione e cambio in moto: attacchi da game/dati/comandi.json (scritto da blender/comandi.py), gli stessi conti di game/script/comandi.gd.

Coordinate dell'auto, mm: x = basso, y = verso la ruota destra, z = indietro. Ogni cavo ha lunghezza fissa: quanto esce da un lato rientra dall'altro.
"""
import json
from functools import lru_cache

import numpy as np
import trimesh
import cambio as C
from misure import GAME, insieme, scheda, solidi
from motore import sede
from sterzo import P

DATI = json.loads((GAME / "dati/comandi.json").read_text(encoding="utf-8"))
MOTI = {k: ({n: np.array(p, float) for n, p in v.items()} if isinstance(v, dict) else np.array(v, float) if isinstance(v, list) else v) for k, v in DATI["moti"].items()}
SEDI = {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
R, T = trimesh.transformations.rotation_matrix, trimesh.transformations.translation_matrix
MOTORE = P["motore"]
SNODO, USCITA, ATTACCO, ENTRATA = (MOTI[k] for k in ("snodo", "uscita", "attacco", "entrata"))
CON_LEVA, CON_SQUADRETTA = ("leva", "pomello"), ("squadretta",)


def bisezione(f, a, b):
    """Zero di una funzione monotona."""
    fa = f(a)
    for _ in range(50):
        m = (a + b) / 2
        a, b = (m, b) if (f(m) > 0) == (fa > 0) else (a, m)
    return (a + b) / 2


def punto(m, p):
    return m[:3, :3] @ p + m[:3, 3]


def nell_auto(m):
    """Trasformazione del sistema del motore riportata nelle coordinate dell'auto."""
    return T(MOTORE) @ m @ T(-MOTORE)


def lato_cambio(st):
    """Spostamento rigido di cio' che porta lo snodo di ogni cavo."""
    return {"frizione": nell_auto(C.dove("forcella_frizione", st) @ np.linalg.inv(C.sede(C.SEDI["forcella_frizione"]))),
            "innesto": nell_auto(C.dove("albero_comando", st)), "selezione": nell_auto(C.dove("rinvio_selezione", st, "leva"))}


class Comandi:
    """Tutto si ricava da marcia e pedale. lento = giri di registro persi, in mm di cavo."""

    def __init__(self, st, lento=0.0):
        self.st, self.lento = st, lento
        self.base = lato_cambio(st)
        self.snodo = {k: punto(m, SNODO[k]) for k, m in self.base.items()}
        scoperto = lambda k: np.linalg.norm(self.snodo[k] - USCITA[k]) - np.linalg.norm(SNODO[k] - USCITA[k])  # noqa: E731
        # Quanto cavo esce dal lato abitacolo.
        self.esce = {k: -scoperto(k) + (lento if k == "frizione" else 0.0) for k in SNODO}
        voluto = {k: np.linalg.norm(ATTACCO[k] - ENTRATA[k]) + self.esce[k] for k in SNODO}
        manca = lambda k, m: np.linalg.norm(punto(m, ATTACCO[k]) - ENTRATA[k]) - voluto[k]  # noqa: E731
        self.pedale = bisezione(lambda g: manca("frizione", self.m_pedale(g)), -5.0, MOTI["angolo_pedale"] + 5.0)
        self.squadretta = bisezione(lambda g: manca("selezione", self.m_squadretta(g)), -40.0, 40.0)
        braccio = MOTI["perno_squadretta"][2] - MOTI["sfera_lato"][2]
        self.lato = np.degrees(np.arcsin(-np.tan(np.radians(self.squadretta)) * braccio / Q["leva_cambio"]["braccio_laterale"]))
        self.avanti = bisezione(lambda g: manca("innesto", self.m_leva(g, self.lato)), -40.0, 40.0)
        self.attacco = {"frizione": punto(self.m_pedale(self.pedale), ATTACCO["frizione"]), "selezione": punto(self.m_squadretta(self.squadretta), ATTACCO["selezione"]), "innesto": punto(self.m_leva(self.avanti, self.lato), ATTACCO["innesto"])}

    @staticmethod
    def m_pedale(g):
        """Positivo = premuto: il piede va avanti."""
        return R(np.radians(g), [0, 1, 0], MOTI["perno_pedale"])

    @staticmethod
    def m_squadretta(g):
        return R(np.radians(g), [0, 1, 0], MOTI["perno_squadretta"])

    @staticmethod
    def m_leva(avanti, lato):
        """avanti = attorno al braccio laterale, lato = attorno all'asse dell'auto; positivo = pomello avanti e a sinistra."""
        return R(np.radians(lato), [0, 0, 1], MOTI["perno_leva"]) @ R(np.radians(-avanti), [0, 1, 0], MOTI["perno_leva"])

    def pomello(self):
        return punto(self.m_leva(self.avanti, self.lato), MOTI["pomello"]) - MOTI["pomello"]

    def corsa_piede(self):
        return float(np.linalg.norm(punto(self.m_pedale(self.pedale), MOTI["piede"]) - MOTI["piede"]))

    def mira(self, k, abitacolo):
        """Un capo del cavo: segue il suo snodo e punta verso la fine della guaina."""
        a0, a, g = (ATTACCO[k], self.attacco[k], ENTRATA[k]) if abitacolo else (SNODO[k], self.snodo[k], USCITA[k])
        if k == "frizione" and not abitacolo:   # il dado sta piu' indietro sul tirante: il cavo avanza
            v = (g - a) / np.linalg.norm(g - a)
            a = a + v * self.lento
        u, v = (g - a0) / np.linalg.norm(g - a0), (g - a) / np.linalg.norm(g - a)
        return T(a) @ trimesh.geometry.align_vectors(u, v) @ T(-a0)

    def dove(self, nome, materiale):
        v = SEDI[nome]
        i = v["id"]
        if i == "pedale_frizione" and materiale in ("braccio", "gomma"):
            return self.m_pedale(self.pedale)
        if i == "leva_cambio":
            return self.m_leva(self.avanti, self.lato) if materiale in CON_LEVA else self.m_squadretta(self.squadretta) if materiale in CON_SQUADRETTA else np.eye(4)
        if i == "registro_frizione":
            m = self.mira("frizione", False)
            return m if not self.lento else T(self.snodo["frizione"] - punto(m, SNODO["frizione"])) @ m
        if i == "cavo_frizione":
            return {"fune_pedale": lambda: self.mira("frizione", True), "tirante": lambda: self.mira("frizione", False)}.get(materiale, lambda: np.eye(4))()
        if i.startswith("cavo_"):
            k = i.split("_")[1]
            for capo in ("cambio", "leva"):
                if materiale in ("terminale_" + capo, "stelo_" + capo):
                    return self.mira(k, capo == "leva")
        return sede(v)


@lru_cache(None)
def _manifold(id_, variante, materiale):
    return C.solido(solidi(S[id_], list(S[id_]["varianti"])[variante])[materiale])


def montati(c, variante=0):
    out = {}
    for n, v in SEDI.items():
        i = v["id"]
        k = min(variante, len(S[i]["varianti"]) - 1)
        for mat in solidi(S[i], list(S[i]["varianti"])[k]):
            out[f"{n} {mat}"] = _manifold(i, k, mat).transform(c.dove(n, mat)[:3])
    return out


def cambio_nell_auto(st):
    return {k: m.translate(list(MOTORE)) for k, m in C.montati(st).items()}


assert insieme  # usato dai test
