"""Posizioni dei pezzi di trasmissione, braccio e sterzo: gli stessi conti di game/script/avantreno.gd, in mm.

Sistema della ruota: Y = lato ruota, -X = alto, -Z = avanti. `corsa` = mm di stelo rientrato: 0 = ruota sollevata.
"""
import numpy as np
import trimesh
from misure import scheda, solidi
from test_montante_ant import FUORI, QA, QM, SU, GAMBA
from test_molla_ant import SPALLA

ID = ("semiasse_ant", "dado_semiasse_ant", "braccio_ant", "bullone_sfera_ant", "dado_sfera_ant", "bullone_braccio_ant", "bullone_braccio_ant_post", "testina_sterzo_ant", "dado_testina_ant",
      "tirante_sterzo_ant", "bielletta_ant", "dado_bielletta_ant", "barra_stabilizzatrice_ant", "sensore_abs_ant", "vite_sensore_ant", "culla_ant")
SCHEDE = {i: scheda(i) for i in ID}
Q = {i: {k: v["valore"] for k, v in d["quote"].items()} for i, d in SCHEDE.items()}
QB, QT, QR, QL, QS, QE, QX = (Q[i] for i in ("braccio_ant", "testina_sterzo_ant", "tirante_sterzo_ant", "bielletta_ant", "semiasse_ant", "sensore_abs_ant", "barra_stabilizzatrice_ant"))
PRESA = 20.0  # tirante dentro la testina
CORSA = QA["corsa_a_terra"]


def w(x, y, z):
    """Da coordinate Blender (z = ruota, y = avanti) a quelle del gioco."""
    return np.array([x, z, -y], float)


# Punti fissi sul montante.
SFERA = w(QM["distanza_testa_sferica"] + 40.0, 0, -28.0)
_s = np.radians(7)
TESTINA = w(-QM["braccio_sterzo"] * np.sin(_s) - 10.6 - QT["altezza_sfera"], -QM["braccio_sterzo"] * np.cos(_s), -QM["rientro_testina"])
SPALLAMENTO = 15.0  # dietro la faccia interna del disco: li' finisce l'anello interno del cuscinetto
GIUNTO = w(0, 0, -SPALLAMENTO - QS["centro_giunto_ruota"])
CIMA = (GAMBA @ [0, SPALLA, 0, 1])[:3]  # spallamento dello stelo tutto esteso
LINGUETTA = (GAMBA @ [-36.0, QA["lunghezza_corpo"] - 84.0 - QA["distanza_attacco_barra"], -22.5, 1])[:3]  # faccia davanti
# Punti fissi sulla scocca, a ruota sollevata.
SALITA = 49.0  # di quanto l'attacco del braccio sta sopra la sfera
BOCCOLA = SFERA + [-SALITA, -np.sqrt(QB["lunghezza"] ** 2 - SALITA ** 2), 0]
SNODO = TESTINA + [-46.0, -np.sqrt((QT["lunghezza"] - PRESA + QR["lunghezza"]) ** 2 - 46.0 ** 2), 0]
CAMBIO = GIUNTO + [-32.0, -(QS["lunghezza"] - 61 - QS["centro_giunto_ruota"] - 111.0), 0]
OCCHIO0 = LINGUETTA + [QL["lunghezza"], -30.0, -27.0]  # occhio della barra a ruota sollevata, prima di chiudere la bielletta
ASSE_BARRA = OCCHIO0 + [-20.0, 0, -QX["braccio"]]


def sposta(m, p):
    return m.copy().apply_translation(p)


def ruota_attorno(asse, angolo, punto):
    return trimesh.transformations.rotation_matrix(angolo, asse, punto)


def scocca(corsa):
    """Matrice che porta la scocca dalla ruota sollevata a stelo rientrato di `corsa`.

    La cima scorre lungo lo stelo e il braccio non cambia lunghezza: la scocca deve inclinarsi un poco.
    """
    basso, alto = -0.2, 0.2

    def scarto(a):
        m = trimesh.transformations.translation_matrix(-SU * corsa) @ ruota_attorno([0, 0, 1], a, CIMA)
        return np.linalg.norm((m @ [*BOCCOLA, 1])[:3] - SFERA) - QB["lunghezza"], m

    segno = np.sign(scarto(alto)[0])
    for _ in range(50):
        mezzo = (basso + alto) / 2
        if np.sign(scarto(mezzo)[0]) == segno:
            alto = mezzo
        else:
            basso = mezzo
    return scarto(mezzo)[1], mezzo


def piega_cuffia(m, angolo, centro):
    """Come Semiasse nel gioco: ogni punto della cuffia segue la campana o l'albero in proporzione alla sua posizione."""
    m, alto, basso = m.copy(), -62.0, -62.0 - QS["lunghezza_cuffia_ruota"]
    peso = np.clip((alto - m.vertices[:, 1]) / (alto - basso), 0, 1)[:, None]
    girato = trimesh.transform_points(m.vertices, ruota_attorno([0, 0, 1], angolo, centro))
    m.vertices = m.vertices * (1 - peso) + girato * peso
    return m


def verso(da, a):
    """Rotazione nel piano verticale trasversale che porta l'asse -Y del pezzo nella direzione da -> a."""
    d = np.subtract(a, da)
    return np.arctan2(d[0], -d[1])


def tutto_di(id_, variante=None, sx=False):
    d = SCHEDE[id_]
    v = variante or next(iter(d["varianti"]))
    if sx:
        d = {"varianti": {v: {"modello": d["varianti"][v]["modello_sx"]}}}
    return solidi(d, v)


def monta(corsa=0.0, variante=0):
    """{nome: solido} di tutto cio' che sta attorno al montante."""
    sc, _ = scocca(corsa)
    f = lambda p: (sc @ [*p, 1])[:3]  # noqa: E731
    scegli = lambda i: list(SCHEDE[i]["varianti"])[min(variante, len(SCHEDE[i]["varianti"]) - 1)]  # noqa: E731
    out = {}
    z = np.array([0, 0, 1.0])
    # Braccio: ruota attorno alla sfera; perno e cuffia restano dritti nel montante.
    ab = verso(SFERA, f(BOCCOLA))
    for n, m in tutto_di("braccio_ant", scegli("braccio_ant")).items():
        m = m.copy()
        if n not in ("perno", "cuffia"):
            m.apply_transform(ruota_attorno(z, ab, [0, 0, 0]))
        out["braccio " + n] = sposta(m, SFERA)
    at = verso(TESTINA, f(SNODO))
    for n, m in tutto_di("testina_sterzo_ant", scegli("testina_sterzo_ant")).items():
        m = m.copy()
        if n not in ("perno", "cuffia"):
            m.apply_transform(ruota_attorno(z, at, [0, 0, 0]))
        out["testina " + n] = sposta(m, TESTINA)
    tir = tutto_di("tirante_sterzo_ant")
    for n in ("asta", "zinco"):
        out["tirante " + n] = sposta(sposta(tir[n], [0, -(QT["lunghezza"] - PRESA), 0]).apply_transform(ruota_attorno(z, at, [0, 0, 0])), TESTINA)
    fine = TESTINA + (ruota_attorno(z, at, [0, 0, 0]) @ [0, -(QT["lunghezza"] - PRESA + QR["lunghezza"]), 0, 1])[:3]
    out["tirante snodo"] = sposta(sposta(tir["snodo"], [0, QR["lunghezza"], 0]), fine)  # scorre di pochi decimi
    s = tutto_di("semiasse_ant", scegli("semiasse_ant"))
    centro = [0, -QS["centro_giunto_ruota"], 0]
    a = verso(GIUNTO, f(CAMBIO))
    base = [0, -SPALLAMENTO, 0]
    out["semiasse giunto"] = sposta(s["giunto"], base)
    out["semiasse gomma"] = sposta(piega_cuffia(s["gomma"], a, centro), base)
    out["semiasse albero"] = sposta(s["albero"].copy().apply_transform(ruota_attorno(z, a, centro)), base)
    out["dado semiasse"] = sposta(sum(tutto_di("dado_semiasse_ant").values()), [0, 26.0, 0])
    # Bielletta e barra: la barra gira sui gommini finche' la bielletta torna lunga giusta.
    alto = LINGUETTA + [0, 0, -(QL["ingombro_perno"] - 12 - QL["lunghezza_filetto"])]
    asse = f(ASSE_BARRA)
    d = QL["ingombro_perno"] - 12 - QL["lunghezza_filetto"] + QX["spessore_occhio"] / 2

    def occhio(g):
        return asse + [QX["braccio"] * np.sin(g), 0, QX["braccio"] * np.cos(g)]
    b, c = -0.9, 0.9
    for _ in range(50):
        g = (b + c) / 2
        b, c = (g, c) if np.linalg.norm(occhio(g) + [0, d, 0] - alto) < QL["lunghezza"] else (b, g)
    basso = occhio(g) + [0, d, 0]
    for n, m in tutto_di("barra_stabilizzatrice_ant").items():
        out["barra " + n] = sposta(m.copy() if n != "vernice" else m.copy().apply_transform(ruota_attorno([0, 1, 0], g, [0, 0, 0])), asse)
    giu = (basso - alto) / QL["lunghezza"]
    ass = np.eye(4)
    ass[:3, 1] = -giu
    ass[:3, 2] = z - giu * (z @ giu)
    ass[:3, 2] /= np.linalg.norm(ass[:3, 2])
    ass[:3, 0] = np.cross(ass[:3, 1], ass[:3, 2])
    dritto = np.eye(4)
    dritto[:3, :3] = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])  # X -> ruota, Y -> alto
    for n, m in tutto_di("bielletta_ant", scegli("bielletta_ant")).items():
        if n == "perno_basso":
            q = sposta(sposta(m, [0, QL["lunghezza"], 0]).apply_transform(dritto), basso)
        elif n == "perno_alto":
            q = sposta(m.copy().apply_transform(dritto), alto)
        else:
            q = sposta(m.copy().apply_transform(ass), alto)
        out["bielletta " + n] = q
    cu = sum(tutto_di("culla_ant").values())
    out["culla"] = sposta(cu, BOCCOLA).apply_transform(sc)
    return out


def gamba_a(corsa=0.0):
    """Ammortizzatore, molla e testa con lo stelo rientrato di `corsa`, nel sistema della ruota. La cuffia si schiaccia sul piattello."""
    from test_molla_ant import completa, molla
    from test_montante_ant import AMM, gamba
    from test_molla_ant import QM as QMO
    out = {}
    fermo = solidi(AMM, "nuovo")
    out["corpo"] = gamba(sum([fermo["vernice"], fermo["zinco"]]))
    out["stelo"] = gamba(fermo["cromo"], y=-corsa)
    pezzi = completa()
    out["molla"] = gamba(molla(QMO["lunghezza_montata"] - corsa))
    for n in ("supporto", "cuscinetto", "piattello", "tampone", "dado"):
        out[n] = gamba(pezzi[n], y=-corsa)
    c = pezzi["cuffia"].copy()
    alto, basso = c.bounds[1][1], c.bounds[0][1]
    k = min(1.0, (alto - corsa - FONDO_CUFFIA) / (alto - basso))
    c.apply_translation([0, -alto, 0])
    c.vertices[:, 1] *= k
    out["cuffia"] = gamba(c.apply_translation([0, alto - corsa, 0]))
    return out


FONDO_CUFFIA = 157.0  # sopra il piattello basso


def ruota_e_freno():
    from test_montante_ant import anello_montato, fissaggio, BUL, DADO, MEZZA, MONT
    from test_mozzo_ant import CENTRO, CUSC, FACCIA, MOZZO
    from test_pinza_freno_ant import DISCO
    from test_ruota_ant import CER, GOM, Y
    from test_supporto_pinza_ant import SUPP, VITE, PUNTA_VITE, QS as QSU, pinza_montata, tutto
    from test_pinza_freno_ant import sposta as sp
    out = {"montante": tutto(MONT, "nuovo"), "anello": anello_montato(), "mozzo": sp(tutto(MOZZO, "nuovo"), y=FACCIA), "disco": tutto(DISCO, "nuovo"), "supporto pinza": tutto(SUPP, "nuovo"),
           "pinza": pinza_montata("nuovo", "nuova"), "gomma": sp(tutto(GOM, "nuovo"), y=Y)}
    out |= {f"cerchio {n}": sp(m, y=Y) for n, m in solidi(CER, "nuovo").items()} | {f"cuscinetto {n}": sp(m, y=FACCIA + CENTRO) for n, m in solidi(CUSC, "nuovo").items()}
    for i in (0, 1):
        out[f"bullone montante {i}"] = fissaggio(tutto(BUL, "nuovo"), i, -MEZZA)
        out[f"dado montante {i}"] = fissaggio(tutto(DADO, "nuovo"), i, MEZZA)
        out[f"vite supporto {i}"] = sp(tutto(VITE, "nuova"), x=(-50, 50)[i], y=PUNTA_VITE, z=-QSU["raggio_viti_y"])
    return out


def minuteria(corsa=0.0):
    """Bulloni, dadi, sensore: ognuno nella sua sede."""
    sc, _ = scocca(corsa)
    f = lambda p: (sc @ [*p, 1])[:3]  # noqa: E731
    u = lambda i: sum(tutto_di(i).values())  # noqa: E731
    out = {}
    # Il bullone entra da davanti (-Z del gioco): gambo verso +Z.
    avanti = trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0])  # +Y del pezzo -> -Z
    morsetto = np.array([QM["distanza_testa_sferica"], -42.0, 0])
    out["bullone sfera"] = sposta(u("bullone_sfera_ant").apply_transform(avanti), morsetto + [0, 0, -14.2])
    out["dado sfera"] = sposta(u("dado_sfera_ant").apply_transform(avanti), morsetto + [0, 0, 14.2])
    giu = np.eye(4)
    giu[:3, :3] = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])  # +Y del pezzo -> -X (alto)
    out["dado testina"] = sposta(u("dado_testina_ant").apply_transform(giu), TESTINA + [QT["altezza_sfera"] + 21.2, 0, 0])
    alto = LINGUETTA + [0, 0, 3.5]
    out["dado bielletta alto"] = sposta(u("dado_bielletta_ant").apply_transform(avanti), alto)
    for id_, z, segno in (("bullone_braccio_ant", 0, -1), ("bullone_braccio_ant_post", QB["interasse_boccole"], 1)):
        g = avanti if segno < 0 else trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])
        m = sposta(u(id_).apply_transform(g), [0, 0, z + segno * (Q["culla_ant"]["luce"] / 2 + Q["culla_ant"]["spessore"])])
        out[id_] = sposta(m, BOCCOLA).apply_transform(sc)
    a = np.radians(60)
    uu = np.array([-np.sin(a), 0, np.cos(a)])          # verso del foro, dal centro all'esterno
    s = np.eye(4)
    s[:3, 0], s[:3, 1] = -uu, [0, -1, 0]
    s[:3, 2] = np.cross(s[:3, 0], s[:3, 1])
    d = tutto_di("sensore_abs_ant")
    out["sensore"] = d["plastica"].copy().apply_transform(s).apply_translation(uu * 70.0 + [0, -20.5, 0])
    lato = s[:3, 2] * -QE["distanza_vite"]
    vite = np.eye(4)
    vite[:3, 1] = uu
    vite[:3, 0] = [0, -1, 0]
    vite[:3, 2] = np.cross(vite[:3, 0], vite[:3, 1])
    out["vite sensore"] = u("vite_sensore_ant").apply_transform(vite).apply_translation(uu * 63.0 + [0, -20.5, 0] + lato)
    return out
