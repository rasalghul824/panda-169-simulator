"""Posizioni del freno posteriore, le stesse di game/script/freno_posteriore.gd. Quasi tutti i pezzi nascono gia' in sede.

Sistema: Y = lato ruota, -X = alto, -Z = avanti. Origine: asse ruota, faccia del mozzo su cui appoggia il tamburo.
"""
import numpy as np
import trimesh
from misure import insieme, scheda, solidi

IDS = ["tamburo_post", "ganascia_post", "leva_freno_mano_post", "cilindretto_post", "vite_cilindretto_post", "registro_post", "molla_superiore_post", "molla_inferiore_post", "fermo_ganascia_post",
       "cavo_freno_mano_post", "piatto_post", "mozzo_post", "dado_mozzo_post", "coperchietto_post", "fuso_post"]
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
MEZZO = -28.0
FACCIA_RUOTA = Q["tamburo_post"]["spessore_flangia"]
SEDE_DADO, TESTA_VITI, PUNTA_RACCORDO, TUBO = -6.0, -51.5, -46.0, 60.0
GIRATA = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0], [0, MEZZO, 0])  # ganascia posteriore


def var(id_, n=0):
    v = list(S[id_]["varianti"])
    return v[min(n, len(v) - 1)]


def pezzi(id_, n=0):
    return solidi(S[id_], var(id_, n))


def uno(id_, n=0):
    return trimesh.util.concatenate(list(pezzi(id_, n).values()))


def sp(m, x=0, y=0, z=0):
    return m.copy().apply_translation([x, y, z])


def monta(n=0):
    """{nome: solido}, ogni materiale a parte."""
    out = {}

    def metti(nome, id_, t=None):
        for k, m in pezzi(id_, n).items():
            m = m.copy()
            if t is not None:
                m.apply_transform(t)
            out[f"{nome} {k}"] = m
    for nome, id_ in (("tamburo", "tamburo_post"), ("leva", "leva_freno_mano_post"), ("cilindretto", "cilindretto_post"), ("registro", "registro_post"), ("molla alta", "molla_superiore_post"),
                      ("molla bassa", "molla_inferiore_post"), ("cavo", "cavo_freno_mano_post"), ("piatto", "piatto_post"), ("mozzo", "mozzo_post"), ("coperchietto", "coperchietto_post"), ("fuso", "fuso_post")):
        metti(nome, id_)
    t = lambda *d: trimesh.transformations.translation_matrix(d)  # noqa: E731
    metti("ganascia davanti", "ganascia_post")
    metti("ganascia dietro", "ganascia_post", GIRATA)
    metti("fermo davanti", "fermo_ganascia_post")
    metti("fermo dietro", "fermo_ganascia_post", t(0, 0, 144))
    metti("dado", "dado_mozzo_post", t(0, SEDE_DADO, 0))
    giu = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])
    u, i = Q["cilindretto_post"]["altezza_asse"], Q["cilindretto_post"]["interasse_viti"] / 2
    metti("vite cil 0", "vite_cilindretto_post", t(-u, TESTA_VITI, i) @ giu)
    metti("vite cil 1", "vite_cilindretto_post", t(-u, TESTA_VITI, -i) @ giu)
    if "tamburo ghisa" in out:
        out["tamburo"] = insieme({"a": out.pop("tamburo ghisa"), "b": out.pop("tamburo pista")}, "a", "b")
    return out


def ruota_e_viti():
    from test_mozzo_ant import CORTA, FORI, SPINA
    from test_ruota_ant import BUL, CER, CONO, GOM, POSTI
    from test_supporto_pinza_ant import tutto
    d = scheda("raccordo_tubo_freno_ant")
    out = {f"cerchio {n}": sp(m, y=FACCIA_RUOTA) for n, m in solidi(CER, "nuovo").items()}
    out["gomma"] = sp(tutto(GOM, "nuovo"), y=FACCIA_RUOTA)
    for i, (x, z) in enumerate(POSTI):
        out[f"bullone {i}"] = sp(tutto(BUL, "nuovo"), x, FACCIA_RUOTA + CONO, z)
    for v, (x, z) in zip((SPINA, CORTA), FORI):
        out["vite " + v["id"]] = sp(tutto(v, "nuova"), x, FACCIA_RUOTA, z)
    giu = trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])
    for n, m in solidi(d, "nuovo").items():
        out["raccordo " + n] = sp(m.copy().apply_transform(giu), -TUBO, PUNTA_RACCORDO, 0)
    return out
