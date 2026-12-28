"""Braccio, sfera, barra, bielletta e telaietto montati come fa game/script/avantreno.gd, nel sistema del disco. Chi cambia uno cambia l'altro.

Il montante sta fermo e si muove l'auto. La sfera e' un punto fermo; il telaietto scende con la scocca e si inclina di quel poco che serve
perche' il braccio resti lungo uguale. Tutti gli angoli sono nel piano detto accanto, in radianti.
"""
import numpy as np
import trimesh

import gamba as G
import misure as M

IDS = ["braccio_ant", "bussola_sfera_ant", "dado_sfera_ant", "vite_braccio_ant", "vite_staffa_braccio_ant", "telaietto_ant", "longherone_ant", "barra_ant", "vite_barra_ant", "bielletta_ant", "dado_bielletta_ant"]
S = {i: M.scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in S[i]["quote"].items()} for i in IDS}
P = G.P
MEZZERIA = -776.5
SFERA = np.array([P["sfera"][0], 0.0, P["sfera"][1]])
_p = np.radians(P["perno_sfera"])
PERNO = np.array([-np.cos(_p), 0.0, np.sin(_p)])
SILENT = np.array(P["braccio"]["anteriore"])
RAGGIO = np.hypot(SILENT[0] - SFERA[0], SILENT[2] - SFERA[2])
DUOMO = G.punto(G.SPALLA)            # attorno a qui si inclina l'auto
XA, YA = P["barra"]["asse"]
FINE = np.array(P["barra"]["fine"])
SPORGE = P["bielletta"]["sporge"]
BASSO = FINE + [0, 0, P["barra"]["mezza_fine"] + SPORGE]
ALTO = G.punto(G.A["quota_attacco_barra"], -2.0 - SPORGE, -G.A["distanza_attacco_barra"])
LUNGA = np.linalg.norm(ALTO - BASSO)


def attorno(asse, angolo, punto):
    """Rotazione attorno a un asse per un punto. asse "y": da x verso z; asse "z": da x verso y."""
    c, s = np.cos(angolo), np.sin(angolo)
    r = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) if asse == "y" else np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    t = np.eye(4)
    t[:3, :3], t[:3, 3] = r, np.array(punto) - r @ np.array(punto)
    return t


def sposta(v):
    t = np.eye(4)
    t[:3, 3] = v
    return t


def gira_a(centro, punto, meta, distanza):
    """Di quanto girare `punto` attorno a `centro` (2D) perche' stia a `distanza` da `meta`: la soluzione piu' vicina a dov'e' adesso."""
    v, w = np.subtract(punto, centro), np.subtract(meta, centro)
    ora = np.arctan2(v[0] * w[1] - v[1] * w[0], v @ w)
    serve = np.arccos(np.clip((v @ v + w @ w - distanza ** 2) / (2 * np.linalg.norm(v) * np.linalg.norm(w)), -1, 1))
    return ora - np.copysign(serve, ora)


def porta(t, p):
    return (t @ np.append(p, 1.0))[:3]


class Posa:
    """Dove sta ogni gruppo. corsa = stelo rientrato, giu = montante abbassato, staccata = perno della sfera sfilato (0-1), fuori = montante tirato in fuori (0-1), mm."""

    def __init__(self, corsa=0.0, giu=0.0, staccata=0.0, scostata=0.0, sfilata=0.0, fuori=0.0):
        via = sposta(G.SU_ * (giu - corsa))
        presto = P["semiasse"]["presto"]  # legata la semiasse, scendendo il montante torna diritto
        fuori *= 1 - np.clip((giu / P["abbassa"] - presto) / (1 - presto), 0, 1)
        t, b = porta(via, DUOMO), porta(via, SILENT)
        self.inclina = -np.radians(P["montante_fuori"]) * fuori if staccata else gira_a(t[[0, 2]], b[[0, 2]], SFERA[[0, 2]], RAGGIO)
        self.auto = attorno("y", self.inclina, t) @ via
        self.attacco = self.auto if staccata else via  # il tubo rigido del freno
        b = porta(self.auto, SILENT)
        if staccata:
            gradi = P["sfera_staccata"] * staccata + P["braccio_giu"] * giu / P["abbassa"]
            self.braccio = attorno("y", -np.radians(gradi), b) @ self.auto
            self.perno = sposta(porta(self.braccio, SFERA) - SFERA)  # la sferetta e' libera: il perno resta parallelo a se stesso
        else:
            d0, d1 = SILENT - SFERA, b - SFERA
            self.braccio = attorno("y", np.arctan2(d1[2], d1[0]) - np.arctan2(d0[2], d0[0]), SFERA)
            self.braccio[1, 3] = 0.0
            self.perno = np.eye(4)
        gira = np.arctan2(self.braccio[2, 0], self.braccio[0, 0]) - np.arctan2(self.perno[2, 0], self.perno[0, 0])
        self.cuffia = self.perno @ attorno("y", gira / 2, SFERA)
        # barra: gira nei gommini finche' la bielletta torna lunga uguale. Vale con le due ruote alla stessa altezza.
        fuori = min(1.0, 4 * sfilata) if sfilata else min(1.0, 2 * scostata)
        su = porta(np.linalg.inv(self.auto), ALTO) if not (sfilata or scostata) else ALTO - G.RUOTA * P["bielletta_sfila"][0] * fuori
        giu_ = BASSO + [0, 0, P["bielletta_sfila"][1] * min(1.0, 4 * sfilata)]
        self.barra_gira = gira_a((XA, YA), giu_[:2], su[:2], np.sqrt(LUNGA ** 2 - (su[2] - giu_[2]) ** 2))
        gira = attorno("z", self.barra_gira, (XA, YA, 0))
        self.barra = self.auto @ gira
        b = porta(gira, giu_)
        asta = sposta(b) @ trimesh.geometry.align_vectors(ALTO - BASSO, su - b) @ sposta(-BASSO)
        if sfilata:
            asta = sposta(percorso("bielletta", max(0.0, 4 * sfilata - 1) / 3)) @ asta
        elif scostata:
            asta = attorno("z", np.radians(P["bielletta_indietro"] * max(0.0, 2 * scostata - 1)), b) @ asta
        self.bielletta = self.auto @ asta
        # i perni non girano con l'asta: ognuno resta dritto nel suo foro
        self.alto = sposta(porta(self.bielletta, ALTO) - ALTO)
        self.basso = sposta(porta(self.bielletta, BASSO) - BASSO) if sfilata else self.barra


def percorso(nome, v):
    """Punto della strada di uscita, a velocita' costante."""
    p = np.array(P["percorsi"][nome], float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return np.array([np.interp(v * s[-1], s, p[:, k]) for k in range(3)])


def _tra(punti, v):
    p = np.array(punti, float)
    n = v * (len(p) - 1)
    i = min(int(n), len(p) - 2)
    return (p[i] + (p[i + 1] - p[i]) * (n - i))[:2]


def variante(i, usato):
    v = list(S[i]["varianti"])
    return v[1 if usato and len(v) > 1 else 0]


def lungo(verso, dove):
    """Come _asse in avantreno.gd: porta Z su `verso`."""
    return sposta(dove) @ trimesh.geometry.align_vectors([0, 0, 1], verso)


def sedi(usato=False):
    """Tutti i pezzi a ruota sollevata: {nome: (gruppo, mesh)}."""
    v = {i: variante(i, usato) for i in IDS}
    uno = {i: G.al_disco(M.insieme(s, *s)) for i in IDS if i not in ("braccio_ant", "bielletta_ant", "barra_ant") for s in [M.solidi(S[i], v[i])]}
    b = {n: G.al_disco(m).apply_translation(SFERA) for n, m in M.solidi(S["braccio_ant"], v["braccio_ant"]).items()}
    t = {n: G.al_disco(m) for n, m in M.solidi(S["barra_ant"], v["barra_ant"]).items()}
    l = {n: G.al_disco(m).apply_translation(BASSO) for n, m in M.solidi(S["bielletta_ant"], v["bielletta_ant"]).items()}
    out = {"braccio": ("braccio", M.insieme(b, "fusione", "lavorato")), "braccio gomma": ("braccio", b["gomma"]), "braccio acciaio": ("braccio", b["acciaio"]), "braccio staffa": ("auto", b["staffa"]), "braccio perno": ("perno", b["perno"]), "braccio cuffia": ("cuffia", b["cuffia"]),
           "telaietto": ("auto", uno["telaietto_ant"]), "longherone": ("auto", uno["longherone_ant"]), "barra": ("barra", t["vernice"]), "barra gommini": ("auto", t["gomma"]), "barra staffe": ("auto", t["zinco"]),
           "bielletta": ("bielletta", l["vernice"]), "bielletta alto": ("alto", l["perno_alto"]), "bielletta basso": ("basso", l["perno_basso"]), "bielletta cuffia alta": ("bielletta", l["cuffia_alta"]), "bielletta cuffia bassa": ("bielletta", l["cuffia_bassa"]),
           "bussola sfera": ("fermo", uno["bussola_sfera_ant"].copy().apply_transform(lungo(PERNO, SFERA))),
           "dado sfera": ("fermo", uno["dado_sfera_ant"].copy().apply_transform(lungo(PERNO, SFERA + PERNO * P["cono_sfera"][2]))),
           "vite braccio": ("auto", uno["vite_braccio_ant"].copy().apply_transform(lungo([0, 1, 0], SILENT + [0, Q["braccio_ant"]["lunghezza_silent_ant"] / 2 + 5.0, 0]))),
           "dado bielletta alto": ("fermo", uno["dado_bielletta_ant"].copy().apply_transform(lungo(G.RUOTA, ALTO + G.RUOTA * (SPORGE + 4.0)))),
           "dado bielletta basso": ("barra", uno["dado_bielletta_ant"].copy().apply_transform(lungo([0, 0, -1], FINE - [0, 0, P["barra"]["mezza_fine"]])))}
    for k, (y, z) in enumerate(P["viti_staffa_braccio"]):
        out[f"vite staffa {k}"] = ("auto", uno["vite_staffa_braccio_ant"].copy().apply_transform(lungo([1, 0, 0], (P["piano_telaietto"][1] + 5.2, y, z))))
    for k in range(4):
        y = YA + (k % 2 - 0.5) * Q["barra_ant"]["interasse_viti"]
        z = MEZZERIA + (1 if k < 2 else -1) * P["barra"]["gommini"]
        out[f"vite barra {k}"] = ("auto", uno["vite_barra_ant"].copy().apply_transform(lungo([-1, 0, 0], (P["piano_telaietto"][0] - 2.6, y, z))))
    return out


_pronte = {}


def montata(usato=False, corsa=0.0, giu=0.0, staccata=0.0, scostata=0.0, sfilata=0.0, fuori=0.0):
    if usato not in _pronte:
        _pronte[usato] = sedi(usato)
    p = Posa(corsa, giu, staccata, scostata, sfilata, fuori)
    return {n: m.copy() if g == "fermo" else m.copy().apply_transform(getattr(p, g)) for n, (g, m) in _pronte[usato].items()}


def stesso(a, b):
    """Parti dello stesso pezzo: si toccano per come sono fatte."""
    return a.split()[0] == b.split()[0] and a.split()[0] in ("braccio", "bielletta", "barra")
