"""Posizioni della sospensione posteriore, le stesse di game/script/sospensione_posteriore.gd.

Sistema: Y = lato ruota, -X = alto, -Z = avanti. Origine: asse ruota, faccia del mozzo; auto sollevata.
La scocca resta ferma: assale, freno e ruota girano attorno alle boccole.
"""
import numpy as np
import trimesh
from misure import con_forma, scheda, solidi

IDS = ["assale_post", "boccola_assale_post", "staffa_assale_post", "molla_post", "piattello_molla_post", "tampone_post", "ammortizzatore_post", "vite_ammortizzatore_post", "bullone_ammortizzatore_post",
       "bullone_boccola_post", "vite_staffa_assale_post", "dado_assale_post", "scocca_post"]
S = {i: scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in S.items()}
QA, QM, QD, QC = Q["assale_post"], Q["molla_post"], Q["ammortizzatore_post"], Q["scocca_post"]
BOCCOLA = np.array([-QA["alto_boccola"], -QA["dentro_boccola"], -QA["avanti_boccola"]])
MOLLA = np.array([QA["basso_piatto"], -QA["dentro_piatto"], 5.0])
CIMA_MOLLA = np.array([-QC["alto_appoggio_molla"], -QA["dentro_piatto"], 5.0])
Y_AMMO = -148.0 - QA["luce_ammortizzatore"] / 2
BASSO = np.array([QA["basso_ammortizzatore"], Y_AMMO, QA["indietro_ammortizzatore"]])
FIANCO = -195.5
_a = np.radians(QC["inclinazione_ammortizzatore"])
ALTO = np.array([BASSO[0] - QD["lunghezza_estesa"] * np.cos(_a), FIANCO + 0.05 + QD["lunghezza_canotto_alto"] / 2, BASSO[2] - QD["lunghezza_estesa"] * np.sin(_a)])
ASSE = np.radians(QA["inclinazione_boccola"])  # l'esterno della boccola guarda indietro
FORI = ((-52.0, -30.0), (52.0, -30.0), (0.0, 62.0))
R = trimesh.transformations.rotation_matrix
T = trimesh.transformations.translation_matrix


def var(id_, n=0):
    v = list(S[id_]["varianti"])
    return v[min(n, len(v) - 1)]


def ruota_assale(gradi):
    """Positivo = la ruota sale verso la scocca."""
    return R(-np.radians(gradi), [0, 1, 0], BOCCOLA)


def punto(m, p):
    return (m @ np.append(p, 1))[:3]


def lunghezza_molla(gradi):
    s = Q["piattello_molla_post"]["spessore"]
    return np.linalg.norm(punto(ruota_assale(gradi), MOLLA) - (CIMA_MOLLA + [s, 0, 0]))


def a_terra():
    """Gradi di salita dell'assale con l'auto sulle ruote."""
    giu, su = 0.0, 20.0
    for _ in range(50):
        m = (giu + su) / 2
        giu, su = (m, su) if lunghezza_molla(m) > QM["lunghezza_a_terra"] else (giu, m)
    return giu


def base(y, z=(0, 0, 1)):
    """Rotazione che porta l'asse Y del pezzo su y e, il piu' possibile, il suo Z su z."""
    y = np.array(y, float) / np.linalg.norm(y)
    x = np.cross(y, z)
    x /= np.linalg.norm(x)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = x, y, np.cross(x, y)
    return m


def nella_scocca(u, v):
    """Foro della staffa -> (y, z) Godot."""
    return BOCCOLA[1] + v * np.sin(ASSE) + u * np.cos(ASSE), BOCCOLA[2] - v * np.cos(ASSE) + u * np.sin(ASSE)


def monta(n=0, gradi=0.0):
    """{nome: solido} della sospensione, senza freno."""
    giu = R(np.pi, [1, 0, 0])
    mobile = ruota_assale(gradi)
    out = {}

    def metti(nome, id_, t=np.eye(4), con_assale=False, solo=None):
        for k, m in solidi(S[id_], var(id_, n)).items():
            if solo is None or solo(k):
                out[f"{nome} {k}"] = m.copy().apply_transform(mobile @ t if con_assale else t)
    metti("scocca", "scocca_post")
    metti("staffa", "staffa_assale_post")
    metti("assale", "assale_post", con_assale=True)
    asse = T(BOCCOLA) @ R(ASSE, [1, 0, 0])
    metti("boccola", "boccola_assale_post", asse, solo=lambda k: k != "anello")
    metti("boccola", "boccola_assale_post", asse, True, lambda k: k == "anello")  # piantato nell'assale: gira con lui, la gomma si torce
    metti("bullone boccola", "bullone_boccola_post", asse @ T([0, 30.08, 0]))
    metti("dado boccola", "dado_assale_post", asse @ T([0, -30.08, 0]))
    for i, (u, v) in enumerate(FORI):
        y, z = nella_scocca(u, v)
        metti(f"vite staffa {i}", "vite_staffa_assale_post", T([BOCCOLA[0] - 41, y, z]) @ R(-np.pi / 2, [0, 0, 1]))
    metti("piattello", "piattello_molla_post", T(CIMA_MOLLA) @ R(np.pi / 2, [0, 0, 1]))
    metti("tampone", "tampone_post", T(CIMA_MOLLA + [QC["lunghezza_perno_tampone"], 0, 0]) @ R(np.pi / 2, [0, 0, 1]))
    p0, p1 = punto(mobile, MOLLA), CIMA_MOLLA + [Q["piattello_molla_post"]["spessore"], 0, 0]
    lunga = np.linalg.norm(p1 - p0)
    peso = (QM["lunghezza_libera"] - lunga) / (QM["lunghezza_libera"] - QM["lunghezza_banco"])
    out["molla vernice"] = con_forma(S["molla_post"], var("molla_post", n), peso).apply_transform(T(p0) @ base(p1 - p0))
    b = punto(mobile, BASSO)
    d = ALTO - b
    d[1] = 0
    # Il gioco tiene l'ammortizzatore dritto: i due canotti hanno lunghezze diverse e centri sfalsati di pochi mm.
    giro = base(ALTO - b, (0, 1, 0))
    alte = ("parapolvere", "cromo", "gomma_alto", "canotto_alto")
    metti("ammo", "ammortizzatore_post", T(b) @ giro, solo=lambda k: k not in alte)
    metti("ammo", "ammortizzatore_post", T(ALTO) @ giro @ T([0, -QD["lunghezza_estesa"], 0]), solo=lambda k: k in alte)
    metti("vite alta", "vite_ammortizzatore_post", T([ALTO[0], FIANCO + 0.05 + QD["lunghezza_canotto_alto"], ALTO[2]]))
    ling = -148.0 - QA["luce_ammortizzatore"] - 5
    metti("bullone basso", "bullone_ammortizzatore_post", T([BASSO[0], ling - 0.08, BASSO[2]]) @ giu, True)
    metti("dado basso", "dado_assale_post", T([BASSO[0], -87.92, BASSO[2]]) @ giu, True)
    return out
