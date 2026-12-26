"""Cellula, porte e interni montati e in moto: posizioni da game/dati/{cellula,porte,interni}.json. Coordinate dell'auto, mm. Stessi conti di game/script/gruppo_auto.gd e dei tre gruppi: cambiarli insieme."""
import json
from functools import lru_cache

import numpy as np
import trimesh
from elettrico import SPECCHIO, manifold
from misure import GAME, scheda, solidi

GRUPPI = ("cellula", "porte", "interni")
DATI = {g: json.loads((GAME / f"dati/{g}.json").read_text(encoding="utf-8")) for g in GRUPPI}
SEDI = {g: {v["nome"]: v for v in d["sedi"]} for g, d in DATI.items()}
IDS = {g: sorted({v["id"] for v in s.values()}) for g, s in SEDI.items()}
TUTTI = sorted({i for g in GRUPPI for i in IDS[g]})
S = {i: scheda(i) for i in TUTTI}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
MP, MI = DATI["porte"]["moti"], DATI["interni"]["moti"]
gira = trimesh.transformations.rotation_matrix


@lru_cache(None)
def mesh(id_, variante=0, sinistra=False):
    """{materiale: Trimesh}. A sinistra si usa modello_sx, quando c'e'."""
    v = list(S[id_]["varianti"].values())
    v = v[min(variante, len(v) - 1)]
    return solidi({"varianti": {"x": {"modello": v.get("modello_sx", v["modello"]) if sinistra else v["modello"]}}}, "x")


@lru_cache(None)
def corpi(id_, variante=0, sinistra=False):
    return {k: manifold(m) for k, m in mesh(id_, variante, sinistra).items()}


def sede(v):
    m = np.eye(4)
    if "base" in v:
        m[:3, :3] = np.array(v["base"]).T
    m[:3, 3] = v["p"]
    return SPECCHIO @ m if v.get("specchio") else m


def porta_di(nome):
    """"ant destra", "post sinistra"... oppure None: a quale porta e' attaccato un pezzo."""
    lato = "sinistr" if "sinistr" in nome else "destr"
    if nome.startswith("vite_cerniera_porta scocca") or (nome.startswith("cerniera_porta") and nome.endswith("fissa")) or nome.startswith(("scontrino_porta", "vite_scontrino", "guarnizione_porta")) or (nome.startswith("tirante_porta") and not nome.endswith("guida")) or (nome.startswith("cablaggio_porta") and nome.endswith("innesto")):
        return None
    if nome.startswith(("specchio_est", "cilindretto_porta")):
        return "ant", lato
    for p in ("ant", "post"):
        if nome.startswith((f"porta_{p}", f"tirante_porta {p}", f"vite_portellone tirante {p}", f"vetro_porta_{p}", f"pannello_porta_{p}", f"maniglia_porta {p}", f"cerniera_porta {p}", f"vite_cerniera_porta porta {p}", f"serratura_porta {p}", f"vite_serratura_porta {p}", f"maniglia_interna {p}", f"alzacristallo_{p}", f"altoparlante {p}", f"vite_altoparlante {p}", f"dado_alzacristallo {p}", f"cablaggio_porta_{p}")):
            return p, lato
    if nome.startswith("manovella_vetro"):
        return "post", lato
    return None


def giro_forchetta(quale, porta):
    """Gradi della forchetta: segue la barra dello scontrino mentre la porta si allontana, poi resta aperta."""
    b, f = MP["barra"], MP["perno_forchetta"]
    d = MP["braccio_serratura"][quale] * np.sin(np.radians(MP["apertura_porta"] * porta))
    return min(MP["giro_forchetta"], np.degrees(np.arctan2(d, b[0] - f[0])))


COL_PORTELLONE = ("portellone", "lunotto", "serratura_portellone", "vite_serratura_portellone", "motorino_tergilunotto", "vite_tergilunotto", "braccio_tergilunotto", "dado_tergilunotto", "cablaggio_portellone", "perno_molla_gas portellone",
                  "pannello_portellone", "vite_pannello_portellone", "bottone_portellone", "maniglia_portellone", "vite_maniglia_portellone", "targa_post", "luce_targa", "lampada_c5w destra", "lampada_c5w sinistra", "terzo_stop", "vite_terzo_stop", "ugello_lavalunotto", "tubo_lavalunotto portellone", "lampada_w5w vetro", "dado_portellone")


def moto_tirante(nome, porte):
    """Il braccio gira sul perno del montante e punta sempre alla bocca nella porta."""
    t, s = MP["tirante"], -1 if "sinistr" in nome else 1
    dz = t["dz"] if " post " in nome else 0.0
    p, b = (np.array([c[0], 2 * MP["mezzeria"] - c[1] if s < 0 else c[1], c[2] + dz]) for c in (t["perno"], t["bocca"]))
    v = (moto(nome.replace("braccio", "guida"), porte=porte) @ [*b, 1])[:3] - p
    return gira(np.arctan2(v[1], v[2]) * -1, [1, 0, 0], p)


def giro_portellone(quanto):
    return gira(np.radians(-MP["apertura_portellone"] * quanto), [0, 1, 0], MP["perno_portellone"])


def giro_forchetta_portellone(quanto):
    """Gradi: segue la barra dello scontrino finche' il portellone si allontana di poco, poi resta aperta."""
    f = MP["forchetta_portellone"]
    via = (giro_portellone(quanto) @ [*f["barra"], 1])[2] - f["barra"][2]
    return min(f["giro"], np.degrees(np.arctan2(via, f["perno"][1] - f["barra"][1])))


def assi_molla(p, s):
    """Assi della molla a gas tesa tra le due sfere, come base_molla in blender/portellone_comune.py."""
    z = (p - s) / np.linalg.norm(p - s)
    x = np.array([0, 1, 0]) - z * z[1]
    x /= np.linalg.norm(x)
    return np.column_stack([x, np.cross(z, x), z])


def capi_molla(quanto, sinistra=False):
    """Centri delle due sfere: portellone, scocca."""
    p, s = (np.array(MP["molla_gas"][k], float) for k in ("portellone", "scocca"))
    if sinistra:
        p[1], s[1] = (2 * MP["mezzeria"] - c[1] for c in (p, s))
    return (giro_portellone(quanto) @ [*p, 1])[:3], s


def moto_molla(nome, quanto):
    """Il cilindro segue la sfera sul portellone, lo stelo quella sulla scocca; tutti e due restano allineati."""
    sinistra = "sinistr" in nome
    (p0, s), (p1, _) = capi_molla(0, sinistra), capi_molla(quanto, sinistra)
    r = assi_molla(p1, s) @ assi_molla(p0, s).T
    da, a = (p0, p1) if nome.endswith("cilindro") else (s, s)
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = r, a - r @ da
    return m


def spazzolata(nome, quanto):
    """Il braccio gira attorno all'albero e intanto si alza sulla cerniera quanto basta a seguire il vetro."""
    t = MP["tergilunotto"]
    k = quanto * (len(t["alzate"]) - 1)
    i = min(int(k), len(t["alzate"]) - 2)
    m = gira(np.radians(t["giro"] * quanto), t["asse"], t["perno"])
    if nome.endswith("attacco"):
        return m
    return m @ gira(np.radians(-(t["alzate"][i] + (t["alzate"][i + 1] - t["alzate"][i]) * (k - i))), t["su"], t["cerniera"])


def moto(nome, porte=0.0, portellone=0.0, vetri=0.0, sedili=0.0, ribaltato=0.0, tergilunotto=0.0):
    """Matrice dalla sede alla posizione. porte, portellone e tergilunotto 0-1; vetri 0-1; sedili da -1 (avanti) a 1 (indietro)."""
    if nome.startswith("tirante_porta") and nome.endswith("braccio"):
        return moto_tirante(nome, porte)
    p = porta_di(nome)
    if p:
        s = -1 if p[1] == "sinistr" else 1
        m = np.eye(4)
        specchiato = lambda c: [c[0], 2 * MP["mezzeria"] - c[1] if s < 0 else c[1], c[2]]  # noqa: E731
        if nome.startswith("serratura_porta") and nome.endswith("forchetta"):
            m = gira(np.radians(-s * giro_forchetta(p[0], porte)), [0, 0, 1], specchiato(MP["perno_forchetta"]))
        if nome.startswith("manovella_vetro"):
            m = gira(np.radians(s * 360 * MP["giri_manovella"] * vetri), [0, 1, 0], specchiato(MP["perno_manovella"]))
        if nome.startswith("vetro_porta") or (nome.startswith("alzacristallo") and nome.endswith("corsoio")):
            c = np.array(MP["perno_vetro"], float)
            c[1] = 2 * MP["mezzeria"] - c[1] if s < 0 else c[1]
            m = gira(np.radians(-s * MP["corsa_vetro"] * vetri), [0, 0, 1], c)
        c = np.array(MP["cerniera_" + p[0]], float)
        c[1] = 2 * MP["mezzeria"] - c[1] if s < 0 else c[1]
        return gira(np.radians(-s * MP["apertura_porta"] * porte), [1, 0, 0], c) @ m
    if nome.startswith("molla_gas_portellone"):
        return moto_molla(nome, portellone)
    if (nome.startswith(COL_PORTELLONE) and not nome.endswith("innesto")) or (nome.startswith("cerniera_portellone") and nome.endswith("mobile")):
        m = giro_portellone(portellone)
        if nome == "serratura_portellone forchetta":
            f = MP["forchetta_portellone"]
            m = m @ gira(np.radians(giro_forchetta_portellone(portellone)), [1, 0, 0], f["perno"])
        if nome.startswith("braccio_tergilunotto"):
            m = m @ spazzolata(nome, tergilunotto)
        return m
    if nome.startswith(("sedile_ant", "poggiatesta davanti")):
        return trimesh.transformations.translation_matrix([0, 0, sedili * MI["corsa_sedile"][int(sedili > 0)]])
    if nome.startswith(("schienale_post", "poggiatesta dietro")):
        return gira(np.radians(-MI["ribalta"] * ribaltato), [0, 1, 0], MI["perno_schienale"])
    return np.eye(4)


def montati(gruppi=GRUPPI, variante=0, **stato):
    """{nome materiale: Manifold}"""
    out = {}
    for g in gruppi:
        for n, v in SEDI[g].items():
            for k, m in corpi(v["id"], variante, v.get("specchio", False)).items():
                out[f"{n} {k}"] = m.transform((moto(f"{n} {k}", **stato) @ sede(v))[:3])
    return out
