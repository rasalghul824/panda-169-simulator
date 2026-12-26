"""Impianto elettrico montato: posizioni da game/dati/elettrico.json (scritto da blender/elettrico.py). Coordinate dell'auto, mm."""
import json
from functools import lru_cache

import manifold3d
import numpy as np
import trimesh
from misure import GAME, scheda, solidi
from sterzo import MEZZO, P

DATI = json.loads((GAME / "dati/elettrico.json").read_text(encoding="utf-8"))
SEDI = {v["nome"]: v for v in DATI["sedi"]}
IDS = sorted({v["id"] for v in DATI["sedi"]})
PORTE, MASSE = DATI["porte"], DATI["masse"]
SPECCHIO = trimesh.transformations.reflection_matrix([0, MEZZO, 0], [0, 1, 0])
CABLAGGI = ("cablaggio_motore", "cablaggio_anteriore", "cablaggio_plancia", "cablaggio_posteriore", "cablaggio_fendinebbia", "cablaggio_porte", "cablaggio_frecce", "cablaggio_airbag", "cavo_antenna", "cavo_positivo", "cavo_alternatore", "cavo_massa")


def sede(v):
    m = np.eye(4)
    if "base" in v:
        m[:3, :3] = np.array(v["base"]).T
    m[:3, 3] = v["p"]
    return SPECCHIO @ m if v.get("specchio") else m


def manifold(m):
    return manifold3d.Manifold(manifold3d.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))


@lru_cache(None)
def corpi(id_, variante=0):
    """{materiale: solido}. I pezzi con piu' solidi (viti, spine) restano un solido solo a parti staccate."""
    d = scheda(id_)
    v = list(d["varianti"])
    return {k: manifold(m) for k, m in solidi(d, v[min(variante, len(v) - 1)]).items()}


def montati(variante=0, senza=()):
    out = {}
    for n, v in SEDI.items():
        if v["id"] not in senza:
            for k, m in corpi(v["id"], variante).items():
                out[f"{n} {k}"] = m.transform(sede(v)[:3])
    return out


@lru_cache(None)
def in_moto():
    """Pedali a fondo, freno a mano tirato e leve del cambio in ogni marcia: anche qui i cavi non devono toccare."""
    import cambio as C
    from comandi import Comandi, cambio_nell_auto
    from comandi import montati as comandi
    from freni import QI, freno_a_mano, pezzi
    out = {}
    for marcia in ("", *"12345R"):
        c = Comandi(C.Stato(marcia, 1.0, pedale=1.0))
        out |= {f"in {marcia or 'folle'} {k}": m for k, m in comandi(c).items()}
        out |= {f"in {marcia or 'folle'} {k}": m for k, m in cambio_nell_auto(c.st).items() if k.startswith(("rinvio", "albero_comando", "forcella_frizione"))}
    gira = trimesh.transformations.rotation_matrix
    f = QI["pedale_freno"]
    preme = gira(np.arcsin(QI["pompa_freni"]["corsa"] / f["braccio_corto"]), [0, 1, 0], P["pedale_perno"])
    out |= {"freno " + n: manifold(pezzi("pedale_freno")[n].copy().apply_transform(preme)) for n in ("braccio", "gomma")}
    tira = gira(np.radians(QI["leva_freno_mano"]["angolo_tirata"]), [0, 1, 0], P["leva_perno"])
    return out | {"leva " + n: manifold(freno_a_mano()["leva " + n].copy().apply_transform(tira)) for n in ("leva", "manico")}


@lru_cache(None)
def vicini():
    """Tutto il resto dell'auto: motore, cambio, comandi, raffreddamento, scarico, benzina, scocca, carrozzeria a cofano chiuso, filtro aria e riscaldamento, plancia, sterzo, freni, sospensioni, quattro ruote."""
    import freni as F
    from alimentazione import montati as alimentazione
    from aria import montati as aria
    from carrozzeria import montati as carrozzeria
    from comandi import Comandi, cambio_nell_auto
    from comandi import montati as comandi
    import cambio as C
    from motore import montati as motore
    from plancia import montati as plancia
    from raffreddamento import montati as raffreddamento
    from scarico import montati as scarico
    from scocca import montati as scocca
    from test_cambio import tutto_attorno
    c = Comandi(C.Stato())
    m = dict(tutto_attorno())
    m |= {"motore " + k: x.translate(list(P["motore"])) for k, x in motore(0.0).items()}
    m |= {"acqua " + k: x for k, x in raffreddamento().items()} | {"scarico " + k: x for k, x in scarico().items()} | {"benzina " + k: x for k, x in alimentazione().items()} | {"scocca " + k: x for k, x in scocca().items()}
    m |= {"cambio " + k: x for k, x in cambio_nell_auto(c.st).items()} | {"comandi " + k: x for k, x in comandi(c).items()}
    m |= {"carrozzeria " + k: x for k, x in carrozzeria().items()} | {"aria " + k: x for k, x in aria().items()} | {"plancia " + k: x for k, x in plancia().items()}
    return m | {"dietro " + k: manifold(x) for k, x in (F.dietro(0.0) | F.freno_a_mano()).items()}
