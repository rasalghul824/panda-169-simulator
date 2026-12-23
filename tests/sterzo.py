"""Posizioni di scatola, tiranti, cuffie, albero e piantone: gli stessi conti di game/script/sterzo.gd, in mm.

Coordinate del gioco: x = basso, y = verso la ruota destra, z = indietro. Il lato sinistro e' lo specchio rispetto alla mezzeria.
`corsa` = mm di cremagliera verso destra: positiva = la ruota destra e' spinta in fuori dal tirante.
"""
import json

import numpy as np
import trimesh
from avantreno import CIMA, PRESA, Q, SFERA, SNODO, TESTINA, sposta
from misure import GAME, scheda, solidi

P = {k: (np.array(v, float) if isinstance(v, list) else v) for k, v in json.loads((GAME / "dati/impianto.json").read_text(encoding="utf-8")).items()}
IDS = ["scatola_sterzo_ant", "cuffia_sterzo_ant", "traversa_ant", "vite_scatola_sterzo", "albero_sterzo", "bullone_snodo_sterzo", "piantone_sterzo", "volante", "vite_volante"]
S = {i: scheda(i) for i in IDS}
QS = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
QC, QF = QS["scatola_sterzo_ant"], QS["cuffia_sterzo_ant"]
MEZZO = P["mezzeria"]
R, T = trimesh.transformations.rotation_matrix, trimesh.transformations.translation_matrix
TIRANTE = Q["testina_sterzo_ant"]["lunghezza"] - PRESA + Q["tirante_sterzo_ant"]["lunghezza"]
BORDO = QC["lunghezza_corpo"] / 2 - 11.0  # dalla mezzeria al bordo largo della cuffia
PERNO_RUOTA = (CIMA - SFERA) / np.linalg.norm(CIMA - SFERA)  # asse di sterzo, dalla sfera al duomo


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


_i, _s = np.radians(P["inclinazione_pignone"]), np.radians(P["sbandamento_pignone"])
PIGNONE = np.array([-np.cos(_i) * np.cos(_s), -np.sin(_s), np.sin(_i) * np.cos(_s)])
NORMALE = -np.array([np.sin(_i), 0, np.cos(_i)])
RAGGIO = QC["corsa"] / QC["giri_volante"] * np.cos(_s) / (2 * np.pi)
CENTRO = np.array([P["cremagliera"][0], P["pignone_y"], P["cremagliera"][2]]) + NORMALE * (8.2 + RAGGIO)
BASSO, ALTO = CENTRO + PIGNONE * 125.0, P["piantone_basso"]
ALBERO, PIANTONE = unit(ALTO - BASSO), unit(P["volante"] - P["piantone_basso"])
PERNO_1 = unit(np.cross(PIGNONE, ALBERO))
PERNO_2 = np.cross(ALBERO, PERNO_1)
PERNO_3 = unit(np.cross(ALBERO, np.cross(ALBERO, PIANTONE)))
PERNO_4 = np.cross(PIANTONE, PERNO_3)


def specchia(m):
    a = m.copy()
    a.apply_transform(np.array([[1, 0, 0, 0], [0, -1, 0, 2 * MEZZO], [0, 0, 1, 0], [0, 0, 0, 1.0]]))
    return a


def base(y, z=(0, 0, 1)):
    y = unit(y)
    x = unit(np.cross(y, z))
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = x, y, np.cross(x, y)
    return m


def snodo(corsa):
    return SNODO + [0, corsa, 0]


def sede_testina(gradi):
    return (R(np.radians(gradi), PERNO_RUOTA, SFERA) @ [*TESTINA, 1])[:3]


def ruota(corsa):
    """Gradi di sterzo della ruota destra: il tirante non cambia lunghezza."""
    basso, alto = -55.0, 55.0
    f = lambda g: np.linalg.norm(sede_testina(g) - snodo(corsa)) - TIRANTE  # noqa: E731
    s = np.sign(f(alto))
    for _ in range(50):
        m = (basso + alto) / 2
        basso, alto = (basso, m) if np.sign(f(m)) == s else (m, alto)
    return m


def giro(vettore, asse, partenza):
    """Angolo attorno ad `asse` che porta `partenza` su `vettore`."""
    return np.arctan2(np.dot(np.cross(partenza, vettore), asse), np.dot(partenza, vettore))


def catena(corsa):
    """Angoli (rad) di pignone, albero e piantone per uno spostamento della cremagliera."""
    a = corsa * np.cos(_s) / RAGGIO * np.sign(np.cross(PIGNONE, -NORMALE)[1])
    p1 = R(a, PIGNONE)[:3, :3] @ PERNO_1
    b = giro(unit(np.cross(ALBERO, p1)), ALBERO, PERNO_2)
    p3 = R(b, ALBERO)[:3, :3] @ PERNO_3
    return a, b, giro(unit(np.cross(PIANTONE, p3)), PIANTONE, PERNO_4)


def tutto(id_, n=0):
    v = list(S[id_]["varianti"])
    return solidi(S[id_], v[min(n, len(v) - 1)])


def cuffia(corsa, n=0):
    """Cuffia destra con i due capi al loro posto: gli stessi pesi del gioco."""
    capo = T([P["cremagliera"][0], MEZZO + BORDO, P["cremagliera"][2]])
    c, t = snodo(corsa), sede_testina(ruota(corsa))
    giu = base(t - c)
    coda = T(c + unit(t - c) * (Q["tirante_sterzo_ant"]["posizione_gola"] + 5.9)) @ giu @ T([0, -QF["lunghezza"], 0])
    out = {}
    for k, m in tutto("cuffia_sterzo_ant", n).items():
        m = m.copy()
        w = np.clip((m.vertices[:, 1] - 13) / (QF["lunghezza"] - 13 - 17), 0, 1)[:, None]
        m.vertices = trimesh.transform_points(m.vertices, capo) * (1 - w) + trimesh.transform_points(m.vertices, coda) * w
        out["cuffia " + k] = m
    return out


def lato(corsa, n=0):
    """Tirante, testina e cuffia del lato destro."""
    from avantreno import SCHEDE
    c, t = snodo(corsa), sede_testina(ruota(corsa))
    g = base(t - c)
    out = {}
    for k, m in solidi(SCHEDE["tirante_sterzo_ant"], "nuovo").items():
        lungo = Q["tirante_sterzo_ant"]["lunghezza"]
        out["tirante " + k] = m.copy().apply_transform(T(c) @ (np.eye(4) if k == "snodo" else g) @ T([0, lungo, 0]))
    return out | cuffia(corsa, n)


def centrali(corsa=0.0, n=0):
    """Tutto cio' che sta al centro: scatola, traversa, albero, piantone, volante."""
    a, b, d = catena(corsa)
    out = {}
    for k, m in tutto("scatola_sterzo_ant", n).items():
        out["scatola " + k] = sposta(m, [0, corsa, 0]) if k == "cremagliera" else m.copy().apply_transform(R(a, PIGNONE, CENTRO)) if k == "pignone" else m
    for k, m in tutto("traversa_ant").items():
        out["traversa " + k] = m
    giri = {"forcella_pignone": R(a, PIGNONE, BASSO), "asta": R(b, ALBERO, BASSO), "forcella_piantone": R(d, PIANTONE, ALTO)}
    giri["crociera_bassa"], giri["crociera_alta"] = croce(BASSO, PIGNONE, PERNO_1, PERNO_2, a, b), croce(ALTO, PIANTONE, PERNO_4, PERNO_3, d, b)
    for k, m in tutto("albero_sterzo").items():
        out["albero " + k] = m.copy().apply_transform(giri[k])
    for k, m in tutto("piantone_sterzo", n).items():
        out["piantone " + k] = m.copy().apply_transform(giri["forcella_piantone"]) if k == "albero" else m
    for k, m in tutto("volante").items():
        out["volante " + k] = m.copy().apply_transform(giri["forcella_piantone"])
    asse = unit(np.cross(PIGNONE, PERNO_1))
    testa = BASSO - PIGNONE * QS["albero_sterzo"]["distanza_bullone"] + PERNO_1 * 10 + asse * 13.05
    out["bullone snodo"] = sum(tutto("bullone_snodo_sterzo").values()).apply_transform(giri["forcella_pignone"] @ T(testa) @ base(asse))
    out["vite volante"] = sum(tutto("vite_volante").values()).apply_transform(giri["forcella_piantone"] @ T(P["volante"] + PIANTONE * -31.95) @ base(PIANTONE))
    for i, s in enumerate((1, -1)):
        t = [P["cremagliera"][0] + 14 - QC["altezza_orecchie"] / 2 - 0.05, MEZZO + s * QC["distanza_fori"] / 2, P["cremagliera"][2] + QC["indietro_fori"]]
        out[f"vite scatola {i}"] = sum(tutto("vite_scatola_sterzo").values()).apply_transform(T(t) @ R(np.pi / 2, [0, 0, 1]))
    return out


def croce(centro, asse, p, q, a, b):
    """Porta la crociera: il perno p segue la sua forcella, q quella dell'albero di mezzo."""
    p2 = R(a, asse)[:3, :3] @ p
    q2 = R(b, ALBERO)[:3, :3] @ q
    prima, dopo = np.column_stack([p, q, np.cross(p, q)]), np.column_stack([p2, q2, np.cross(p2, q2)])
    m = np.eye(4)
    m[:3, :3] = dopo @ np.linalg.inv(prima)
    return T(centro) @ m @ T(-np.asarray(centro))
