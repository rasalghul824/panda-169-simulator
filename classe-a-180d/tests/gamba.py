"""La gamba molleggiata montata come fa game/script/gamba_molleggiata.gd, nel sistema del disco. Chi cambia uno cambia l'altro."""
import json

import numpy as np

import misure as M

P = json.loads((M.GAME / "dati/sospensione_ant.json").read_text(encoding="utf-8"))
IDS = ["ammortizzatore_ant", "molla_ant", "supporto_ammortizzatore_ant", "cuscinetto_ammortizzatore_ant", "tampone_ant", "cuffia_ammortizzatore_ant", "dado_stelo_ant",
       "vite_duomo_ant", "vite_morsetto_ant", "duomo_ant", "staffa_tubo_ant", "gancio_pinza"]
S = {i: M.scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in S[i]["quote"].items()} for i in IDS}
A, MO, SU, CU = Q["ammortizzatore_ant"], Q["molla_ant"], Q["supporto_ammortizzatore_ant"], Q["cuscinetto_ammortizzatore_ant"]
SPALLA = A["lunghezza_estesa"] - A["lunghezza_filetto"]
APPOGGIO = A["distanza_piattello"] + 0.02          # la molla sul piattello
PIANO_ALTO = -8.05 - CU["altezza"] + CU["altezza_centraggio"]  # dove il cuscinetto spinge la molla, dallo spallamento
LABBRO, FONDO_CUFFIA = -35.3, 17.0  # bordo alto della cuffia; quanto sopra il piattello si ferma quello basso
_x0, _z0, _g = P["gamba"]
_c, _s = np.cos(np.radians(_g)), np.sin(np.radians(_g))
SU_, RUOTA = np.array([-_c, 0, -_s]), np.array([-_s, 0, _c])


def punto(lungo, fuori=0.0, avanti=0.0):
    return np.array([_x0, avanti, _z0]) + SU_ * lungo + RUOTA * fuori


def matrice(lungo=0.0):
    t = np.eye(4)
    t[:3, 0], t[:3, 1], t[:3, 2], t[:3, 3] = RUOTA, [0, 1, 0], SU_, punto(lungo)
    return t


def al_disco(m):
    """Dagli assi di Godot (x, z, -y) a quelli di Blender (x, y, z)."""
    m = m.copy()
    m.vertices = np.column_stack([m.vertices[:, 0], -m.vertices[:, 2], m.vertices[:, 1]])
    return m


def variante(i, usato):
    v = list(S[i]["varianti"])
    return v[1 if usato and len(v) > 1 else 0]


def tutto(i, v):
    s = M.solidi(S[i], v)
    return al_disco(M.insieme(s, *s))


def lunghezza_molla(corsa=0.0):
    return SPALLA - corsa + PIANO_ALTO - 0.02 - APPOGGIO


def molla(lunga, v="nuova"):
    peso = (MO["lunghezza_libera"] - lunga) / (MO["lunghezza_libera"] - MO["lunghezza_minima"])
    return al_disco(M.con_forma(S["molla_ant"], v, peso))


def fori_duomo():
    a, b = SU["interasse_fori_corto"], SU["interasse_fori_lungo"]
    r = b * b / (2 * np.sqrt(b * b - a * a / 4))
    g = np.pi - np.arcsin(a / 2 / r)
    return [(-r * np.cos(t), r * np.sin(t)) for t in (0, g, -g)]


def pezzi(usato=False, corsa=0.0, lunga=None):
    """Nel sistema della gamba: z = stelo. corsa = quanto e' rientrato lo stelo."""
    v = {i: variante(i, usato) for i in IDS}
    am = {n: al_disco(m) for n, m in M.solidi(S["ammortizzatore_ant"], v["ammortizzatore_ant"]).items()}
    spalla = SPALLA - corsa
    out = {"ammortizzatore": M.insieme(am, "vernice", "cappello"), "stelo": am["cromo"].copy().apply_translation([0, 0, -corsa]),
           "molla": molla(lunga or lunghezza_molla(corsa), v["molla_ant"]).apply_translation([0, 0, APPOGGIO])}
    for n, i in (("supporto", "supporto_ammortizzatore_ant"), ("cuscinetto", "cuscinetto_ammortizzatore_ant"), ("tampone", "tampone_ant")):
        out[n] = tutto(i, v[i]).apply_translation([0, 0, spalla])
    cuffia = tutto("cuffia_ammortizzatore_ant", v["cuffia_ammortizzatore_ant"])
    lunga_ = Q["cuffia_ammortizzatore_ant"]["lunghezza"]
    k = min(1.0, (spalla + LABBRO - APPOGGIO - FONDO_CUFFIA) / lunga_)
    cuffia.vertices[:, 2] = (cuffia.vertices[:, 2] - LABBRO) * k + LABBRO
    out["cuffia"] = cuffia.apply_translation([0, 0, spalla])
    out["dado"] = tutto("dado_stelo_ant", v["dado_stelo_ant"]).apply_translation([0, 0, spalla + SU["altezza_bussola"]])
    return out


def montata(usato=False, corsa=0.0):
    """Gamba, viti e scocca al loro posto, nel sistema del disco. La scocca scende di `corsa` lungo lo stelo."""
    out = {"gamba " + n: m.apply_transform(matrice()) for n, m in pezzi(usato, corsa).items()}
    out["duomo"] = tutto("duomo_ant", variante("duomo_ant", usato)).apply_translation(-SU_ * corsa)
    for k, (x, y) in enumerate(fori_duomo()):
        out[f"vite duomo {k}"] = tutto("vite_duomo_ant", variante("vite_duomo_ant", usato)).apply_translation([x, y, SPALLA - corsa + Q["duomo_ant"]["spessore"]]).apply_transform(matrice())
    out["vite morsetto"] = vite_morsetto(usato)
    out["staffa_tubo"] = tutto("staffa_tubo_ant", variante("staffa_tubo_ant", usato))
    return out


def vite_morsetto(usato=False):
    """La testa guarda indietro, il filetto va in avanti."""
    m = tutto("vite_morsetto_ant", variante("vite_morsetto_ant", usato))
    t = np.eye(4)
    t[:3, 0], t[:3, 1], t[:3, 2] = RUOTA, SU_, [0, -1, 0]
    s, f, y = P["vite_morsetto"]
    t[:3, 3] = punto(s, f, y)
    return m.apply_transform(t)
