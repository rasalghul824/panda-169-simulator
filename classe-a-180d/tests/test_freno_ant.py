"""Freno anteriore: ogni pezzo e' un solido chiuso, le quote di catalogo tornano, nessuno tocca i vicini, da nuovo e da consumato."""
import itertools
import json
import re

import numpy as np
import pytest
import trimesh

import gamba as G
import misure as M
from tubo import Tubo

P = json.loads((M.GAME / "dati/freno_ant.json").read_text(encoding="utf-8"))
IDS = ["colonna_montante", "montante_ant", "mozzo_ant", "disco_freno_ant", "supporto_pinza_ant", "pastiglia_int_ant", "pastiglia_est_ant", "pinza_freno_ant",
       "pistoncino_freno_ant", "perno_guida_ant", "cuffia_perno_ant", "vite_pinza_ant", "vite_supporto_ant", "vite_mozzo_ant", "vite_disco_ant",
       "tubo_freno_ant", "vite_tubo_ant", "rondella_tubo_ant", "raccordo_tubo_ant", "sensore_giri_ant", "vite_sensore_ant", "parapolvere_ant", "vite_parapolvere_ant", "spia_pastiglie_ant"]
PICCOLI = {"sensore_giri_ant": 0.5, "spia_pastiglie_ant": 0.2}  # contatti e rame: corpi veri sotto i 20 mm3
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
    assert min(c.volume for c in corpi(m)) > PICCOLI.get(i, 20)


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


def occhiello(pinza=(0.0, 0.0, 0.0), scorre=0.0):
    """Centro dell'occhiello del tubo. pinza = spostamento della pinza dalla sede."""
    x, y, z = P["tubo"]["attacco"]
    return np.array([x, y + P["pistone"][0], z + P["pistone"][1] + scorre - Q["rondella_tubo_ant"]["spessore"] - Q["tubo_freno_ant"]["spessore_occhiello"] / 2]) + pinza


def lungo_asse(m, dove, verso):
    """Porta l'asse Z del pezzo su `verso`."""
    m = m.copy().apply_transform(trimesh.geometry.align_vectors([0, 0, 1], verso))
    return m.apply_translation(dove)


def asse_sensore():
    r, g, z = P["sensore"]
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g))
    t = np.eye(4)
    t[:3, :3] = np.array([[s, -c, 0], [0, 0, -1], [c, s, 0]]).T
    t[:3, 3] = [r * c, r * s, z]
    return t


def montato(usato):
    """Tutti i pezzi al loro posto, come in freno_anteriore.gd. Lato destro: c'e' anche la spia."""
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

    for i in ("colonna_montante", "montante_ant", "supporto_pinza_ant", "disco_freno_ant"):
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
    # tubo, sensore giri, parapolvere, spia
    oc, ro, so = occhiello(scorre=scorre), Q["rondella_tubo_ant"]["spessore"], Q["tubo_freno_ant"]["spessore_occhiello"]
    metti("rondella 0", "rondella_tubo_ant", oc + [0, 0, so / 2])
    metti("rondella 1", "rondella_tubo_ant", oc - [0, 0, so / 2 + ro])
    metti("vite tubo", "vite_tubo_ant", oc - [0, 0, so / 2 + ro], "x")
    out["tubo"] = Tubo(Q["tubo_freno_ant"], P, oc).piega(g["tubo_freno_ant"])
    db = np.array(P["tubo"]["verso_capo"])
    out["raccordo"] = lungo_asse(g["raccordo_tubo_ant"], np.array(P["tubo"]["capo"]) - db * Q["tubo_freno_ant"]["lunghezza_filetto_femmina"], db)
    out["sensore"] = g["sensore_giri_ant"].copy().apply_transform(asse_sensore())
    out["vite sensore"] = g["vite_sensore_ant"].copy().apply_translation([Q["sensore_giri_ant"]["distanza_vite"], 0, Q["sensore_giri_ant"]["spessore_flangia"]]).apply_transform(asse_sensore())
    metti("parapolvere", "parapolvere_ant", (0, 0, 0))
    for k, (x, y) in enumerate(P["viti_parapolvere"]):
        metti(f"vite parapolvere {k}", "vite_parapolvere_ant", (x, y, P["parapolvere_z"] + Q["parapolvere_ant"]["spessore"]))
    metti("spia", "spia_pastiglie_ant", (0, rp, dentro))
    out |= G.montata(usato)  # ruota sollevata: stelo tutto fuori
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
        if n.startswith(("supporto", "pinza", "montante", "colonna", "vite", "perno", "parapolvere", "sensore", "tubo", "gamba", "staffa", "duomo")) and not n.startswith("vite disco"):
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
    tubo = [m.pop(n) for n in ("tubo", "vite tubo", "rondella 0", "rondella 1")]  # segue la pinza: test_tubo
    assert len(tubo) == 4
    ordine = [(["spia"], "spia_finita" if usato else "spia"), (["pinza", "pistoncino"], "pinza"), (["interna"], "interna"), (["esterna"], "esterna"), (["perno -1", "cuffia -1"], "perno"), (["perno 1", "cuffia 1"], "perno"),
              (["supporto_pinza_ant"], "supporto"), (["disco_freno_ant"], "disco"), (["parapolvere"], "parapolvere"), (["sensore"], "sensore")]
    for mossi, strada in ordine:
        gruppo = [m.pop(n) for n in mossi]
        fermi = {n: x for n, x in m.items() if not (strada == "pinza" and n.startswith("vite pinza"))}
        if strada in ("parapolvere", "sensore"):
            fermi = {n: x for n, x in m.items() if not n.startswith("vite " + strada)}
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
            for n in [n for n in m if n.startswith("vite pinza")]:
                m.pop(n)


def test_posizioni_uguali_nel_gioco():
    """Il gioco legge gli stessi numeri: niente copie a mano."""
    t = (M.GAME / "script/avantreno.gd").read_text(encoding="utf-8")
    assert "freno_ant.json" in t and not re.search(r"139[.]4|\b122[.]0", t)


def test_misure_tubo_e_sensore():
    q = Q["tubo_freno_ant"]
    m = tutto("tubo_freno_ant", "nuovo")
    assert m.bounds[1][1] == pytest.approx(q["lunghezza_totale"], abs=0.1)
    assert -m.bounds[0][1] == pytest.approx(q["diametro_occhiello"] / 2, abs=0.1)
    s = tutto("sensore_giri_ant", "nuovo")
    q = Q["sensore_giri_ant"]
    assert [s.extents[0], s.extents[1], s.extents[2]] == pytest.approx([q["larghezza"], q["lunghezza_totale"], q["altezza"]], abs=0.15)
    p = tutto("parapolvere_ant", "nuovo")
    r = np.hypot(p.vertices[:, 0], p.vertices[:, 2])
    assert r.min() == pytest.approx(Q["parapolvere_ant"]["raggio_interno"], abs=0.3) and r.max() == pytest.approx(Q["parapolvere_ant"]["raggio_esterno"], abs=0.7)
    print("tubo", m.volume * 1.6e-6, "parapolvere", p.volume * 7.85e-6)


def tragitto(usato):
    """La pinza dalla sede al gancio: spostamenti in mm."""
    scorre = -11.7 if usato else 0.0
    return [(k, d + [0, 0, scorre * (1 - max(0.0, k * 5 - 4))]) for k, d in zip(np.linspace(0, 1, 41), lungo(P["percorsi"]["pinza"], 41))]


@pytest.mark.parametrize("usato", [False, True])
def test_tubo(usato):
    """Il tubo segue la pinza fino al gancio: non tira mai, non si strozza, non tocca niente e resta fuori dalla ruota."""
    m = montato(usato)
    disteso = al_disco(tutto("tubo_freno_ant", ["nuovo", "screpolato"][usato]))
    teso, stretto = 0.0, 1e9
    fermi = {n: x for n, x in m.items() if n not in ("tubo", "pinza", "pistoncino", "spia", "vite tubo", "rondella 0", "rondella 1") and not n.startswith("vite pinza")}
    for k, d in tragitto(usato):
        t = Tubo(Q["tubo_freno_ant"], P, occhiello(d))
        teso, stretto = max(teso, t.tensione), min(stretto, t.raggio_minimo())
        g = t.piega(disteso)
        for n, x in fermi.items():
            if (g.bounds[0] < x.bounds[1]).all() and (x.bounds[0] < g.bounds[1]).all():
                assert M.compenetrazione(g, x) < 1.0, (n, k)
        pinza = m["pinza"].copy().apply_translation(d - tragitto(usato)[0][1])
        assert M.compenetrazione(g, pinza) < 1.0, ("pinza", k)
        if k == 0:
            dentro = g.vertices[g.vertices[:, 2] > -115]  # piu' in la' non c'e' ne' cerchio ne' gomma
            r = np.hypot(dentro[:, 0], dentro[:, 1]).max()
            print(f"usato={usato}: il tubo arriva a raggio {r:.0f} (cerchio 188)")
            assert r < 181
    print(f"usato={usato}: tensione massima {teso:.2f}, raggio piu' stretto {stretto:.0f} mm")
    assert teso < 0.96 and stretto > 4 * Q["tubo_freno_ant"]["diametro_esterno"]


def test_tubo_esce():
    """Tolte la vite forata e il raccordo, il tubo si sfila dalle due staffe e dalla pinza."""
    m = montato(False)
    m.pop("tubo")
    disteso = al_disco(tutto("tubo_freno_ant", "nuovo"))
    fermi = {n: x for n, x in m.items() if n not in ("vite tubo", "raccordo", "rondella 0", "rondella 1")}
    strada = lungo(P["percorsi"]["tubo"], 40)
    for k in np.linspace(0, 1, 6):  # prima l'occhiello si scosta dalla pinza, poi tutto il tubo si sfila
        tubo = Tubo(Q["tubo_freno_ant"], P, occhiello(np.array(P["tubo_stacco"]) * k)).piega(disteso)
        for n, x in fermi.items():
            assert M.compenetrazione(tubo, x) < 1.5, (n, k)
    for d in strada:
        h = tubo.copy().apply_translation(d)
        for n, x in fermi.items():
            assert M.compenetrazione(h, x) < 1.5, (n, d.round(1))


def test_sensore_legge_l_anello():
    """La punta sta davanti all'anello magnetico, all'aria scritta nella scheda."""
    q = Q["sensore_giri_ant"]
    s = al_disco(tutto("sensore_giri_ant", "nuovo")).apply_transform(asse_sensore())
    anello = al_disco(M.solidi(S["mozzo_ant"], "nuovo")["gomma"]).apply_translation([0, 0, P["mozzo"]])
    r = np.hypot(anello.vertices[:, 0], anello.vertices[:, 1])
    punta = s.vertices[np.hypot(s.vertices[:, 0], s.vertices[:, 1]) < r.max()]
    assert anello.bounds[0][2] - punta[:, 2].max() == pytest.approx(q["aria"], abs=0.25)
    assert np.hypot(punta[:, 0], punta[:, 1]).min() < r.min() + 5, "copre l'anello"


def test_spia():
    """Da nuova l'attrito la copre; quando le pastiglie sono finite il disco la tocca."""
    ferro = Q["pastiglia_int_ant"]["spessore_lamierino"] + Q["pastiglia_int_ant"]["spessore_piastra"]
    nuova, finita = (al_disco(M.solidi(S["spia_pastiglie_ant"], v)["sonda"]).bounds[1][2] - ferro for v in ("nuova", "consumata"))
    assert nuova == pytest.approx(Q["spia_pastiglie_ant"]["attrito_avviso"], abs=0.02)
    assert S["pastiglia_int_ant"]["varianti"]["usurata"]["spessore"] < nuova < S["pastiglia_int_ant"]["varianti"]["nuova"]["spessore"]
    assert finita == pytest.approx(S["pastiglia_int_ant"]["varianti"]["usurata"]["spessore"], abs=0.1)


def test_parapolvere_piegato_sfiora():
    q = P["asse_disco"]
    assert q < 0
    alto = {v: tutto("parapolvere_ant", v) for v in ("nuovo", "piegato")}
    dentro = {v: m.vertices[np.hypot(m.vertices[:, 0], m.vertices[:, 2]) < 150][:, 1].max() for v, m in alto.items()}
    assert dentro["nuovo"] < -4.5 and -0.6 < dentro["piegato"] < 0.0


def test_spaccato():
    """Sfere tutte uguali, nessuna tocca gli anelli; il taglio fa vedere le due file."""
    s = {n: al_disco(m) for n, m in M.solidi(S["mozzo_ant"], "spaccato").items()}
    q = Q["mozzo_ant"]
    sfere = corpi(s["sfere"])
    assert len(sfere) > 1.7 * q["sfere_per_fila"]
    assert all(c.extents == pytest.approx([q["diametro_sfere"]] * 3, abs=0.15) for c in sfere)
    resto = [c for c in corpi(M.insieme(s, *[n for n in s if n != "sfere"]))]
    assert max(M.compenetrazione(a, b) for a in sfere[::5] for b in resto) < 0.05
