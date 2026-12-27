"""Freno anteriore: ogni pezzo e' un solido chiuso, le quote di catalogo tornano, nessuno tocca i vicini, da nuovo e da consumato."""
import itertools
import json
import re

import numpy as np
import pytest
import trimesh

import misure as M

P = json.loads((M.GAME / "dati/freno_ant.json").read_text(encoding="utf-8"))
IDS = ["cavalletto_freno", "montante_ant", "mozzo_ant", "disco_freno_ant", "supporto_pinza_ant", "pastiglia_int_ant", "pastiglia_est_ant", "pinza_freno_ant",
       "pistoncino_freno_ant", "perno_guida_ant", "cuffia_perno_ant", "vite_pinza_ant", "vite_supporto_ant", "vite_mozzo_ant", "vite_disco_ant"]
LAVORATI = {"supporto_pinza_ant": ["fusione", "lavorato"], "pinza_freno_ant": ["fusione", "lavorato"], "montante_ant": ["fusione", "lavorato"]}
S = {i: M.scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in S[i]["quote"].items()} for i in IDS}


def tutto(i, variante):
    s = M.solidi(S[i], variante)
    return M.insieme(s, *s)


def al_disco(m):
    """Dagli assi di Godot (x, z, -y) al sistema del disco (x, y, z)."""
    m = m.copy()
    m.vertices = np.column_stack([m.vertices[:, 0], -m.vertices[:, 2], m.vertices[:, 1]])
    return m


def corpi(m):
    return [c for c in m.split(only_watertight=False)]


@pytest.mark.parametrize("i,v", [(i, v) for i in IDS for v in S[i]["varianti"]])
def test_chiuso(i, v):
    m = tutto(i, v)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    # niente schegge: ogni corpo separato e' un pezzo vero
    assert min(c.volume for c in corpi(m)) > 20


@pytest.mark.parametrize("i", ["pastiglia_int_ant", "pastiglia_est_ant"])
def test_pastiglie(i):
    q = Q[i]
    s = M.solidi(S[i], "nuova")
    e = M.insieme(s, *s).extents
    assert [e[0], e[2], e[1]] == pytest.approx([q["larghezza"], q["altezza"], q["spessore_totale"]], abs=0.15)
    u = M.solidi(S[i], "usurata")["attrito"]
    assert u.extents[1] == pytest.approx(S[i]["varianti"]["usurata"]["spessore"], abs=0.02)


def test_set_pastiglie_pesa_come_il_catalogo():
    """Quattro pastiglie e quattro viti."""
    peso = 0
    for i in ("pastiglia_int_ant", "pastiglia_est_ant"):
        for n, m in M.solidi(S[i], "nuova").items():
            peso += 2 * m.volume * 1e-9 * S[i]["materiale"]["densita_kg_m3"][n]
    peso += 4 * tutto("vite_pinza_ant", "nuova").volume * 1e-9 * 7850
    print("set", peso)
    assert peso == pytest.approx(S["pastiglia_int_ant"]["massa_catalogo_kg"], rel=0.1)


def test_disco_pesa_come_il_catalogo():
    peso = tutto("disco_freno_ant", "nuovo").volume * 1e-9 * 7200
    print("disco", peso)
    assert peso == pytest.approx(8.03, rel=0.03)


def test_mozzo():
    q, m = Q["mozzo_ant"], tutto("mozzo_ant", "nuovo")
    assert m.extents == pytest.approx([148, 74, 148], abs=0.1)
    peso = m.volume * 1e-9 * 7850
    print("mozzo", peso)
    assert peso == pytest.approx(3.53, rel=0.15)
    sez = m.section([0, 1, 0], [0, -6, 0])
    giri = [c[:-1][:, [0, 2]] for c in sez.discrete]
    fori = [p for p in giri if 45 < np.hypot(*p.mean(0)) < 60]
    assert len(fori) == q["numero_fori_ruota"] + 1
    assert [2 * np.hypot(*((p.max(0) + p.min(0)) / 2)) for p in fori] == pytest.approx([112] * 6, abs=0.1)


def test_pinza():
    m = al_disco(tutto("pinza_freno_ant", "nuova"))
    ferro = al_disco(M.insieme(M.solidi(S["pinza_freno_ant"], "nuova"), "fusione", "lavorato"))
    sez = ferro.section([0, 0, 1], [0, 0, -25])
    r = [np.hypot(*c[:-1][:, :2].T) for c in sez.discrete]
    assert min(x.max() for x in r) == pytest.approx(30.0, abs=0.03)
    peso = ferro.volume * 1e-9 * 7200
    altro = al_disco(tutto("supporto_pinza_ant", "nuovo")).volume * 1e-9 * 7200
    print("pinza", peso, "supporto", altro)
    assert m.bounds[1][1] + P["pistone"][0] < 180  # sta dentro un cerchio da 16


def montato(usato):
    """Tutti i pezzi al loro posto, come in freno_anteriore.gd."""
    v = {i: list(S[i]["varianti"])[1 if usato and len(S[i]["varianti"]) > 1 else 0] for i in IDS}
    g = {i: al_disco(tutto(i, v[i])) for i in IDS}
    t = Q["disco_freno_ant"]["spessore_nuovo"]
    logoro = (t - S["disco_freno_ant"]["varianti"][v["disco_freno_ant"]]["spessore"]) / 2
    q = Q["pastiglia_int_ant"]
    alta = q["spessore_lamierino"] + q["spessore_piastra"] + S["pastiglia_int_ant"]["varianti"][v["pastiglia_int_ant"]]["spessore"] + 0.05
    fuori, dentro = t - logoro + alta, logoro - alta
    rp, zp = P["pistone"]
    scorre = fuori + 0.02 - (zp + Q["pinza_freno_ant"]["apertura_gola"])
    out = {}

    def metti(nome, i, dove, gira=False, scala=1.0):
        m = g[i].copy()
        if scala != 1.0:
            m.vertices[:, 2] *= scala
        if gira:  # mezzo giro attorno a y (pastiglia) o a x (viti)
            m.vertices[:, [0, 2] if gira == "y" else [1, 2]] *= -1
        m.apply_translation(dove)
        out[nome] = m

    for i in ("cavalletto_freno", "montante_ant", "supporto_pinza_ant", "disco_freno_ant"):
        metti(i, i, (0, 0, 0))
    metti("mozzo", "mozzo_ant", (0, 0, P["mozzo"]))
    metti("interna", "pastiglia_int_ant", (0, rp, dentro))
    metti("esterna", "pastiglia_est_ant", (0, rp, fuori), "y")
    metti("pinza", "pinza_freno_ant", (0, rp, zp + scorre))
    metti("pistoncino", "pistoncino_freno_ant", (0, rp, dentro - 0.02))
    a = np.radians(Q["mozzo_ant"]["angolo_vite_disco"])
    metti("vite disco", "vite_disco_ant", (56 * np.cos(a), 56 * np.sin(a), Q["disco_freno_ant"]["altezza_totale"] - P["incasso_vite_disco"]))
    for s in (-1, 1):
        x, y = P["perni"]
        z = P["perno_z"] + scorre
        metti(f"perno {s}", "perno_guida_ant", (s * x, y, z))
        metti(f"cuffia {s}", "cuffia_perno_ant", (s * x, y, P["torre_z"] - 0.02), scala=(P["torre_z"] - z - P["collare_perno"]) / Q["cuffia_perno_ant"]["lunghezza"])
        metti(f"vite pinza {s}", "vite_pinza_ant", (s * x, y, z - 12.0), "x")
        x, y = P["viti_supporto"]
        metti(f"vite supporto {s}", "vite_supporto_ant", (s * x, y, P["vite_supporto_z"]), "x")
    for g0 in (25, 155, 205, 335):
        a = np.radians(g0)
        metti(f"vite mozzo {g0}", "vite_mozzo_ant", (60 * np.cos(a), 60 * np.sin(a), P["vite_mozzo_z"]), "x")
    return out


@pytest.mark.parametrize("usato", [False, True])
def test_nessun_contatto(usato):
    m = montato(usato)
    guai = []
    for a, b in itertools.combinations(m, 2):
        if (m[a].bounds[0] < m[b].bounds[1]).all() and (m[b].bounds[0] < m[a].bounds[1]).all():
            v = M.compenetrazione(m[a], m[b])
            if v > 0.5:
                r = trimesh.boolean.intersection([m[a], m[b]], engine="manifold").bounds.round(1).tolist()
                guai.append((a, b, round(v, 1), r))
    assert not guai, "\n".join(map(str, guai))


@pytest.mark.parametrize("usato", [False, True])
def test_il_disco_gira_libero(usato):
    """Nessuno entra nello spazio spazzato dal disco che gira, tranne chi gira con lui e le pastiglie."""
    m = montato(usato)
    disco = m["disco_freno_ant"].bounds
    giro = trimesh.creation.annulus(r_min=88, r_max=disco[1][0] + 0.8, height=26, sections=128)
    giro.apply_translation([0, 0, 14])
    for n in m:
        if n.startswith(("supporto", "pinza", "montante", "cavalletto", "vite", "perno")) and not n.startswith("vite disco"):
            assert M.compenetrazione(m[n], giro) < 0.5, n


def lungo(strada, quante):
    """Punti lungo la strada di uscita, a distanza costante."""
    p = np.array(strada, float)
    tratti = np.linalg.norm(np.diff(p, axis=0), axis=1)
    dove = np.linspace(0, tratti.sum(), quante)
    s = np.concatenate([[0], np.cumsum(tratti)])
    return [np.array([np.interp(d, s, p[:, k]) for k in range(3)]) for d in dove]


@pytest.mark.parametrize("usato", [False, True])
def test_strade_di_uscita(usato):
    """Si smonta nell'ordine del gioco: nessun pezzo ne attraversa un altro."""
    m = montato(usato)
    r = P["percorsi"]
    scorre = m["pinza"].bounds[0][2] - al_disco(tutto("pinza_freno_ant", list(S["pinza_freno_ant"]["varianti"])[usato])).bounds[0][2] - P["pistone"][1]
    for n in [n for n in m if n.startswith("vite pinza")]:
        m.pop(n)
    ordine = [(["pinza", "pistoncino"], "pinza"), (["interna"], "interna"), (["esterna"], "esterna"), (["perno -1", "cuffia -1"], "perno"), (["perno 1", "cuffia 1"], "perno"),
              (["supporto_pinza_ant"], "supporto"), (["disco_freno_ant"], "disco")]
    for mossi, strada in ordine:
        gruppo = [m.pop(n) for n in mossi]
        fermi = dict(m)
        if strada == "supporto":
            fermi = {n: x for n, x in m.items() if not n.startswith("vite supporto")}
        if strada == "disco":
            fermi = {n: x for n, x in m.items() if n != "vite disco"}
        for k, d in enumerate(lungo(r[strada], 25)):
            if strada == "pinza":
                d = d - [0, 0, scorre * max(0.0, k / 24 * 5 - 4)]
            for g in gruppo:
                h = g.copy()
                h.apply_translation(d)
                for n, x in fermi.items():
                    if (h.bounds[0] < x.bounds[1]).all() and (x.bounds[0] < h.bounds[1]).all():
                        v = M.compenetrazione(h, x)
                        assert v < 1.0, f"{strada} contro {n} a {d.round(1)}: {v:.0f} mm3"
        if strada == "pinza":  # resta appesa: chi esce dopo non la deve toccare
            for n, g in zip(mossi, gruppo):
                g.apply_translation(d)
                m[n] = g


def test_posizioni_uguali_nel_gioco():
    """Il gioco legge gli stessi numeri: niente copie a mano."""
    t = (M.GAME / "script/freno_anteriore.gd").read_text(encoding="utf-8")
    assert "freno_ant.json" in t and not re.search(r"139[.]4|\b122[.]0", t)
