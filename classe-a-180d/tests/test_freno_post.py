"""Ruota e freno posteriore: solidi chiusi, quote e pesi di catalogo, nessun contatto coi vicini da nuovo e da consumato, strade di uscita, tubo."""
import itertools
import json

import numpy as np
import pytest
import trimesh

import misure as M
from test_freno_ant import al_disco, corpi, lungo, lungo_asse
from tubo_post import TuboPost

P = json.loads((M.GAME / "dati/freno_post.json").read_text(encoding="utf-8"))
NUOVI = ["disco_freno_post", "pastiglia_freno_post", "pinza_freno_post", "pistoncino_freno_post", "madrevite_freno_post", "motorino_freno_post", "supporto_pinza_post",
         "mozzo_post", "parapolvere_post", "attacco_post", "tubo_freno_post", "vite_pinza_post", "vite_supporto_post", "gancio_pinza_post", "vite_motorino_post", "alberino_freno_post", "sensore_giri_post", "vite_mozzo_post"]
IDS = NUOVI + ["perno_guida_ant", "cuffia_perno_ant", "vite_sensore_ant", "vite_disco_ant", "vite_tubo_ant", "rondella_tubo_ant", "raccordo_tubo_ant", "cerchio_ant", "pneumatico_ant", "bullone_ruota", "valvola_ruota"]
S = {i: M.scheda(i) for i in IDS}
Q = {i: {k: v["valore"] for k, v in S[i]["quote"].items()} for i in IDS}
PICCOLI = {"motorino_freno_post": 5, "sensore_giri_post": 1.5, "pinza_freno_post": 5}  # i due contatti della spina; la ruggine sotto la cuffia


def tutto(i, v):
    s = M.solidi(S[i], v)
    return al_disco(M.insieme(s, *s))


def variante(i, usato):
    v = list(S[i]["varianti"])
    return v[1 if usato and len(v) > 1 else 0]


@pytest.fixture(scope="module")
def pezzi():
    return {u: {i: tutto(i, variante(i, u)) for i in IDS} for u in (False, True)}


@pytest.mark.parametrize("i,v", [(i, v) for i in NUOVI for v in S[i]["varianti"]])
def test_chiuso(i, v):
    m = tutto(i, v)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert min(c.volume for c in corpi(m)) > PICCOLI.get(i, 20)


def peso(i, v, densita):
    return tutto(i, v).volume * 1e-9 * densita


def test_disco():
    q, m = Q["disco_freno_post"], tutto("disco_freno_post", "nuovo")
    assert m.extents == pytest.approx([276, 276, 43], abs=0.1)
    kg = peso("disco_freno_post", "nuovo", 7200)
    print("disco", kg)
    assert kg == pytest.approx(S["disco_freno_post"]["massa_catalogo_kg"], rel=0.03)
    sez = m.section([0, 0, 1], [0, 0, q["altezza_totale"] - 3])
    fori = [c[:-1][:, :2] for c in sez.discrete if 45 < np.hypot(*c[:-1][:, :2].mean(0)) < 65]
    assert len(fori) == 6
    v = tutto("disco_freno_post", "usurato")
    r = np.hypot(v.vertices[:, 0], v.vertices[:, 1])
    pista = v.vertices[(r > 92.9) & (r < 136.9)][:, 2]
    assert pista.max() - pista.min() == pytest.approx(S["disco_freno_post"]["varianti"]["usurato"]["spessore"], abs=0.02)


def test_pastiglia():
    q = Q["pastiglia_freno_post"]
    assert tutto("pastiglia_freno_post", "nuova").extents == pytest.approx([q["larghezza"], q["altezza"], q["spessore_totale"]], abs=0.2)
    assert M.solidi(S["pastiglia_freno_post"], "usurata")["attrito"].extents[1] == pytest.approx(2.5, abs=0.02)


def test_mozzo():
    s = M.solidi(S["mozzo_post"], "nuovo")
    q = Q["mozzo_post"]
    intero = al_disco(M.insieme(s, *s))
    assert intero.extents == pytest.approx([148.9, 148.9, q["altezza_totale"]], abs=0.1)
    assert intero.bounds[1][2] == pytest.approx(q["altezza_centraggio"], abs=0.01)
    ferro = al_disco(M.insieme(s, "tornito", "lavorato", "forgiato"))
    r = np.hypot(*ferro.vertices[:, :2].T)
    assert 2 * r[ferro.vertices[:, 2] > 3].max() == pytest.approx(66.9, abs=0.1)
    # dalla faccia del disco alla faccia delle orecchie, come nel disegno di FAG
    assert ferro.vertices[r > 60][:, 2].min() == pytest.approx(-q["larghezza"], abs=0.01) and ferro.vertices[(r > 70)][:, 2].max() == pytest.approx(0, abs=0.01)
    nera = al_disco(s["plastica"])
    piatto = nera.vertices[(np.hypot(*nera.vertices[:, :2].T) > 37.5) & (np.arctan2(nera.vertices[:, 1], nera.vertices[:, 0]) > 1)]
    assert piatto[:, 2].min() == pytest.approx(-q["larghezza_coperchio"], abs=0.01)
    sfere = 2 * q["sfere_per_fila"] * np.pi / 6 * q["diametro_sfere"] ** 3  # nel pezzo intero non sono disegnate
    kg = (ferro.volume + sfere) * 7.85e-6
    print("mozzo", kg)
    assert kg == pytest.approx(S["mozzo_post"]["massa_catalogo_kg"], rel=0.05)


def test_cuscinetto():
    """Spaccato: le due file di sfere stanno nelle gole senza entrare ne' nell'anello che gira ne' in quello fermo."""
    s, q = M.solidi(S["mozzo_post"], "spaccato"), Q["mozzo_post"]
    sfere = [al_disco(c) for c in corpi(s["sfere"])]
    assert 18 <= len(sfere) < 2 * q["sfere_per_fila"]
    for c in sfere:
        assert np.hypot(*c.bounds.mean(0)[:2]) == pytest.approx(q["raggio_sfere"], abs=0.05) and c.extents == pytest.approx([q["diametro_sfere"]] * 3, abs=0.12)
    ferro = [al_disco(c) for c in corpi(M.insieme(s, "tornito", "lavorato", "taglio", "forgiato", "gomma", "gabbia", "plastica", "zinco"))]
    for c in sfere:
        assert sum(M.compenetrazione(c, f) for f in ferro if vicini(c, f)) < 0.3


def test_sensore():
    """Lungo 46, entra per 18,5; montato, la punta sta a un millimetro dall'anello magnetico e dentro la sua corona."""
    q, h = Q["sensore_giri_post"], Q["mozzo_post"]
    s = M.solidi(S["sensore_giri_post"], "nuovo")
    m = al_disco(M.insieme(s, *s))
    assert m.extents == pytest.approx([q["larghezza"], q["altezza"], q["lunghezza_totale"]], abs=0.05)
    assert m.bounds[0][2] == pytest.approx(-q["sonda"], abs=0.01)
    assert len(corpi(al_disco(s["contatti"]))) == q["contatti"]
    anello = al_disco(M.solidi(S["mozzo_post"], "nuovo")["gomma"])
    punta = h["altezza_centraggio"] - h["altezza_totale"] + q["sonda"]
    assert anello.bounds[0][2] - punta == pytest.approx(q["aria"], abs=0.05)
    r = np.hypot(*anello.vertices[:, :2].T)
    assert r.min() < h["raggio_sensore"] - 2 and r.max() > h["raggio_sensore"] + 2
    assert q["distanza_vite"] == h["distanza_vite_sensore"] and h["diametro_foro_sensore"] > q["diametro_sonda"]


def test_pinza():
    """Il cilindro e' da 38. Tutto sta dentro un cerchio da 16."""
    s = M.solidi(S["pinza_freno_post"], "nuova")
    ferro = al_disco(M.insieme(s, "fusione", "lavorato"))
    r = [np.hypot(*c[:-1][:, :2].T).max() for c in ferro.section([0, 0, 1], [0, 0, -31]).discrete]
    assert min(abs(x - 19.0) for x in r) < 0.03
    kg = ferro.volume * 7.2e-6
    print("pinza", kg, "supporto", peso("supporto_pinza_post", "nuovo", 7200), "motorino", peso("motorino_freno_post", "nuovo", 1900))
    assert 0.65 * S["pinza_freno_post"]["massa_catalogo_kg"] < kg < S["pinza_freno_post"]["massa_catalogo_kg"]  # NON torna col catalogo: scritto in docs/parti/freno_post.md


def occhiello(pinza=(0.0, 0.0, 0.0), scorre=0.0):
    x, y, z = P["tubo"]["attacco"]
    return np.array([x, y + P["pistone"][0] + Q["rondella_tubo_ant"]["spessore"] + Q["tubo_freno_post"]["spessore_occhiello"] / 2, z + P["pistone"][1] + scorre]) + pinza


def consumo(usato):
    """[z del dorso interno, z del dorso esterno, quanto e' scivolata la pinza]"""
    v = [S[i]["varianti"][variante(i, usato)]["spessore"] for i in ("disco_freno_post", "pastiglia_freno_post")]
    t, q = Q["disco_freno_post"]["spessore_nuovo"], Q["pastiglia_freno_post"]
    logoro, alta = (t - v[0]) / 2, q["spessore_lamierino"] + q["spessore_piastra"] + v[1] + 0.05
    fuori = t - logoro + alta
    return logoro - alta, fuori, fuori + 0.02 - (P["pistone"][1] + Q["pinza_freno_post"]["apertura_gola"])


PINZA = ("pinza", "motorino", "vite motorino 0", "vite motorino 1", "pistoncino", "madrevite", "alberino", "rondella 0", "rondella 1", "vite tubo")


TESTA = Q["pinza_freno_post"]["lunghezza_corpo"] + Q["motorino_freno_post"]["gioco_appoggio"] + Q["motorino_freno_post"]["spessore_orecchie"]  # quanto sta dietro la bocca il sotto-testa delle viti del motorino


def montato(g, usato, ruota=True):
    """Tutti i pezzi al loro posto, come in game/script/retrotreno.gd."""
    dentro, fuori, scorre = consumo(usato)
    rp, zp = P["pistone"]
    out = {}

    def metti(nome, i, dove, gira=None, scala=1.0):
        m = g[i].copy()
        m.vertices[:, 2] *= scala
        if gira:
            m.vertices[:, [0, 2] if gira == "y" else [1, 2]] *= -1
        out[nome] = m.apply_translation(dove)

    for i in ("attacco_post", "parapolvere_post", "supporto_pinza_post", "disco_freno_post"):
        metti(i, i, (0, 0, 0))
    metti("mozzo", "mozzo_post", (0, 0, P["mozzo"]))
    metti("interna", "pastiglia_freno_post", (0, rp, dentro))
    metti("esterna", "pastiglia_freno_post", (0, rp, fuori), "y")
    metti("pinza", "pinza_freno_post", (0, rp, zp + scorre))
    metti("motorino", "motorino_freno_post", (0, rp, zp + scorre))
    metti("pistoncino", "pistoncino_freno_post", (0, rp, dentro - 0.02))
    metti("madrevite", "madrevite_freno_post", (0, rp, dentro - 0.04 - Q["pistoncino_freno_post"]["spessore_fronte"]))
    metti("alberino", "alberino_freno_post", (0, rp, zp + scorre))
    for k, (x, y) in enumerate(P["viti_motorino"]):
        metti(f"vite motorino {k}", "vite_motorino_post", (x, rp + y, zp + scorre - TESTA), "x")
    a = np.radians(Q["mozzo_post"]["angolo_vite_disco"])
    metti("vite disco", "vite_disco_ant", (56 * np.cos(a), 56 * np.sin(a), Q["disco_freno_post"]["altezza_totale"] - P["incasso_vite_disco"]))
    for s in (-1, 1):
        x, y = P["perni"]
        z = P["perno_z"] + scorre
        metti(f"perno {s}", "perno_guida_ant", (s * x, y, z))
        metti(f"cuffia {s}", "cuffia_perno_ant", (s * x, y, P["torre_z"] - 0.02), scala=(P["torre_z"] - z - P["collare_perno"]) / Q["cuffia_perno_ant"]["lunghezza"])
        metti(f"vite pinza {s}", "vite_pinza_post", (s * x, y, z - Q["pinza_freno_post"]["spessore_orecchie"]), "x")
        metti(f"vite supporto {s}", "vite_supporto_post", (s * P["viti_supporto"][0], P["viti_supporto"][1], P["vite_supporto_z"]), "x")
    for k in range(4):
        a = np.radians(45 + 90 * k)
        r = Q["mozzo_post"]["raggio_viti"]
        metti(f"vite mozzo {k}", "vite_mozzo_post", (r * np.cos(a), r * np.sin(a), P["vite_mozzo_z"]), "x")
    h = Q["mozzo_post"]
    zs = P["mozzo"] + h["altezza_centraggio"] - h["altezza_totale"]
    giro = trimesh.transformations.rotation_matrix(np.radians(P["sensore_angolo"]), [0, 0, 1]) @ trimesh.transformations.rotation_matrix(np.pi, [0, 1, 0])
    for nome, i, r, z in (("sensore", "sensore_giri_post", h["raggio_sensore"], zs), ("vite sensore", "vite_sensore_ant", h["raggio_sensore"] - h["distanza_vite_sensore"], zs - Q["sensore_giri_post"]["spessore_flangia"])):
        a = np.radians(P["sensore_angolo"])
        out[nome] = g[i].copy().apply_transform(giro).apply_translation((r * np.cos(a), r * np.sin(a), z))
    oc, ro, so = occhiello(scorre=scorre), Q["rondella_tubo_ant"]["spessore"], Q["tubo_freno_post"]["spessore_occhiello"]
    y = [0, 1, 0]
    out["rondella 0"] = lungo_asse(g["rondella_tubo_ant"], oc - [0, so / 2 + ro, 0], y)
    out["rondella 1"] = lungo_asse(g["rondella_tubo_ant"], oc + [0, so / 2, 0], y)
    out["vite tubo"] = lungo_asse(g["vite_tubo_ant"], oc + [0, so / 2 + ro, 0], y)
    out["tubo"] = TuboPost(Q["tubo_freno_post"], P, oc).piega(g["tubo_freno_post"])
    db = np.array(P["tubo"]["verso_capo"])
    out["raccordo"] = lungo_asse(g["raccordo_tubo_ant"], np.array(P["tubo"]["capo"]) - db * Q["tubo_freno_post"]["lunghezza_filetto_femmina"], db)
    if ruota:
        metti("cerchio", "cerchio_ant", (0, 0, P["ruota"]))
        metti("gomma", "pneumatico_ant", (0, 0, P["ruota"]))
        r, z, gr = P["valvola"]
        m = g["valvola_ruota"].copy().apply_transform(trimesh.transformations.rotation_matrix(-np.radians(gr), [0, 1, 0]))
        out["valvola"] = m.apply_translation([r, 0, z + P["ruota"]])
        for k in range(5):
            a = np.radians(72 * k)
            metti(f"bullone {k}", "bullone_ruota", (56 * np.cos(a), 56 * np.sin(a), P["ruota"] + P["sede_bullone"]))
    return out


def vicini(a, b):
    return (a.bounds[0] < b.bounds[1]).all() and (b.bounds[0] < a.bounds[1]).all()


RUOTA = ("cerchio", "gomma", "valvola")


@pytest.mark.parametrize("usato", [False, True])
def test_nessun_contatto(pezzi, usato):
    m = montato(pezzi[usato], usato)
    guai = []
    for a, b in itertools.combinations(m, 2):
        if a in RUOTA and b in RUOTA:
            continue  # tra loro li prova test_ruota_ant
        if vicini(m[a], m[b]):
            v = M.compenetrazione(m[a], m[b])
            if v > 0.5:
                r = trimesh.boolean.intersection([m[a], m[b]], engine="manifold").bounds.round(1).tolist()
                guai.append((a, b, round(v, 1), r))
    assert not guai, "\n".join(map(str, guai))


@pytest.mark.parametrize("usato", [False, True])
def test_ruota_e_disco_girano_liberi(pezzi, usato):
    """Mezzo giro tra due razze basta: il cerchio si ripete ogni 72 gradi."""
    m = montato(pezzi[usato], usato)
    disco = m["disco_freno_post"].bounds
    giro = trimesh.creation.annulus(r_min=89, r_max=disco[1][0] + 0.8, height=10.6, sections=128).apply_translation([0, 0, 5.5])
    fermi = [n for n in m if n.startswith(("supporto", "pinza", "motorino", "attacco", "parapolvere", "perno", "cuffia", "vite pinza", "vite supporto", "vite mozzo", "vite tubo", "tubo", "sensore", "vite sensore"))]
    for n in fermi:
        assert M.compenetrazione(m[n], giro) < 0.5, n
    aria = 1e9
    ruota = trimesh.util.concatenate([m["cerchio"], m["valvola"]])
    for g in range(0, 72, 9):
        t = trimesh.transformations.rotation_matrix(np.radians(g), [0, 0, 1])
        for k in RUOTA:
            x = m[k].copy().apply_transform(t)
            for n in fermi:
                if vicini(x, m[n]):
                    assert M.compenetrazione(x, m[n]) < 0.5, (k, n, g)
    from scipy.spatial import cKDTree
    albero = cKDTree(trimesh.sample.sample_surface(ruota, 200000, seed=1)[0])
    for n in fermi:
        d, i = albero.query(m[n].vertices[::3])
        if d.min() < aria:
            aria, chi = d.min(), (n, m[n].vertices[::3][d.argmin()].round())
    print(f"usato={usato}: aria piu' piccola tra ruota ferma e freno {aria:.1f} mm, {chi}")


@pytest.mark.parametrize("usato", [False, True])
def test_strade_di_uscita(pezzi, usato):
    """Si smonta nell'ordine del gioco: nessun pezzo ne attraversa un altro."""
    m = montato(pezzi[usato], usato)
    scorre = consumo(usato)[2]
    m.pop("tubo")  # segue la pinza: test_tubo
    ordine = [(["cerchio", "gomma", "valvola"], "ruota", ("bullone",)), (list(PINZA), "pinza", ("vite pinza",)), (["interna"], "interna", ()), (["esterna"], "esterna", ()),
              (["perno -1", "cuffia -1"], "perno", ()), (["perno 1", "cuffia 1"], "perno", ()), (["supporto_pinza_post"], "supporto", ("vite supporto",)), (["disco_freno_post"], "disco", ("vite disco",)),
              (["sensore"], "sensore", ("vite sensore",)), (["mozzo"], "mozzo", ("vite mozzo",)), (["parapolvere_post"], "parapolvere", ())]
    guai = []
    for mossi, strada, via in ordine:
        for n in [n for n in m if n.startswith(via or "-")]:
            m.pop(n)
        gruppo = {n: m.pop(n) for n in mossi}
        for k, d in enumerate(lungo(P["percorsi"][strada], 41)):
            if strada == "pinza":
                d = d - [0, 0, scorre * max(0.0, k / 40 * 5 - 4)]
            for nome, g in gruppo.items():
                h = g.copy().apply_translation(d)
                for n, x in m.items():
                    if vicini(h, x):
                        v = M.compenetrazione(h, x)
                        if v > 1.0:
                            guai.append(f"{strada} ({nome}) contro {n} a {d.round(1)}: {v:.0f} mm3")
        if strada == "pinza":  # resta appesa al gancio: chi esce dopo non la deve toccare
            for n, g in gruppo.items():
                m[n] = g.apply_translation(d)
            gancio = pezzi[usato]["gancio_pinza_post"]
            for n, x in m.items():
                if vicini(gancio, x) and M.compenetrazione(gancio, x) > 0.5:
                    guai.append(f"gancio contro {n}")
            m["gancio"] = gancio
    assert not guai, "\n".join(guai[:25])


@pytest.mark.parametrize("usato", [False, True])
def test_tubo(pezzi, usato):
    """Il tubo segue la pinza fino al gancio: non tira, non si strozza, non tocca niente. Montato, resta lontano dalla ruota."""
    m = montato(pezzi[usato], usato)
    disteso, scorre = pezzi[usato]["tubo_freno_post"], consumo(usato)[2]
    teso, stretto, guai = 0.0, 1e9, []
    fermi = {n: x for n, x in m.items() if n not in ("tubo", "raccordo", *PINZA) and not n.startswith(("vite pinza", "bullone"))}
    for k, d in zip(np.linspace(0, 1, 31), lungo(P["percorsi"]["pinza"], 31)):
        d = d + [0, 0, scorre * (1 - max(0.0, k * 5 - 4))]
        t = TuboPost(Q["tubo_freno_post"], P, occhiello(d))
        teso, stretto = max(teso, t.tensione), min(stretto, t.raggio_minimo())
        g = t.piega(disteso)
        for n, x in fermi.items():
            if (k == 0 or n not in RUOTA) and vicini(g, x) and M.compenetrazione(g, x) > 1.0:
                guai.append((n, round(k, 2)))
        for n in ("pinza", "motorino"):
            x = m[n].copy().apply_translation(d - [0, 0, scorre])
            if M.compenetrazione(g, x) > 1.0:
                guai.append((n, round(k, 2)))
    print(f"usato={usato}: tensione massima {teso:.2f}, raggio piu' stretto {stretto:.0f} mm")
    assert not guai, guai
    assert teso < 0.96 and stretto > 3.3 * Q["tubo_freno_post"]["diametro_esterno"]


def urti(gruppo, fermi, strada, passi=41):
    """Che cosa toccano i pezzi di un gruppo mentre percorrono una strada."""
    guai = set()
    for d in lungo(strada, passi):
        for nome, g in gruppo.items():
            h = g.copy().apply_translation(d)
            for n, x in fermi.items():
                if vicini(h, x) and M.compenetrazione(h, x) > 1.0:
                    guai.add(f"{nome} contro {n} a {d.round(1)}")
    return sorted(guai)


@pytest.mark.parametrize("usato", [False, True])
def test_motorino_esce(pezzi, usato):
    """Con la pinza e il tubo al loro posto: le due viti escono, il motorino si sfila dal codolo e se ne va."""
    m = montato(pezzi[usato], usato, ruota=False)
    viti = {n: m.pop(n) for n in list(m) if n.startswith("vite motorino")}
    guai = urti(viti, {n: x for n, x in m.items()}, [[0, 0, 0], [0, 0, -40]], 11)
    guai += urti({"motorino": m.pop("motorino")}, m, P["percorsi"]["motorino"])
    assert not guai, guai[:20]


@pytest.mark.parametrize("usato", [False, True])
def test_pinza_e_tubo_escono(pezzi, usato):
    """L'occhiello si scosta, la pinza se ne va senza toccarlo, poi esce il tubo. Le pastiglie restano nel supporto."""
    m = montato(pezzi[usato], usato, ruota=False)
    disteso, scorre = pezzi[usato]["tubo_freno_post"], consumo(usato)[2]
    m.pop("tubo")
    for n in ("vite tubo", "rondella 0", "rondella 1"):
        m.pop(n)
    fermi = {n: x for n, x in m.items() if n != "raccordo"}
    teso, stretto, guai = 0.0, 1e9, []
    for k, d in zip(np.linspace(0, 1, 31), lungo(P["tubo_scostato"], 31)):
        t = TuboPost(Q["tubo_freno_post"], P, occhiello(d, scorre * (1 - k)))
        teso, stretto = max(teso, t.tensione), min(stretto, t.raggio_minimo())
        g = t.piega(disteso)
        guai += [(n, round(k, 2)) for n, x in fermi.items() if vicini(g, x) and M.compenetrazione(g, x) > 1.0]
    print(f"usato={usato}: tubo scostato, tensione {teso:.2f}, raggio {stretto:.0f} mm")
    assert not guai, guai[:20]
    assert teso < 0.96 and stretto > 3.3 * Q["tubo_freno_post"]["diametro_esterno"]
    for n in [n for n in m if n.startswith("vite pinza")]:
        m.pop(n)
    gruppo = {n: m.pop(n) for n in PINZA if n in m}
    guai = urti(gruppo, {**m, "tubo": g}, P["percorsi"]["pinza_via"])
    m.pop("raccordo")
    guai += urti({"tubo": g}, m, P["percorsi"]["tubo"])  # senza pinza
    guai += urti({"tubo": g}, {**m, **gruppo}, P["percorsi"]["tubo"])  # con la pinza: il lavoro del solo tubo
    assert not guai, guai[:20]


@pytest.mark.parametrize("usato", [False, True])
def test_sensore_esce(pezzi, usato):
    """Col freno e la ruota ancora al loro posto: la vite esce, poi il sensore, verso il centro dell'auto."""
    m = montato(pezzi[usato], usato)
    guai = urti({"vite": m.pop("vite sensore")}, m, [[0, 0, 0], [0, 0, -30]], 11)
    guai += urti({"sensore": m.pop("sensore")}, m, P["percorsi"]["sensore"])
    assert not guai, guai[:20]


@pytest.mark.parametrize("usato", [False, True])
def test_viti_del_mozzo(pezzi, usato):
    """Escono dritte da dietro, col supporto della pinza gia' tolto, e dietro c'e' posto per bussola E14 e cricchetto."""
    m = montato(pezzi[usato], usato, ruota=False)
    fermi = {n: x for n, x in m.items() if n in ("attacco_post", "parapolvere_post", "raccordo")}
    viti = {n: x for n, x in m.items() if n.startswith("vite mozzo")}
    guai = urti(viti, fermi, [[0, 0, 0], [0, 0, -60]], 13)
    b = json.loads((M.GAME / "dati/attrezzi.json").read_text(encoding="utf-8"))["attrezzi"]["bussola_12_e14"]["quote"]
    for n, v in viti.items():
        x, y = v.bounds.mean(0)[:2]
        c = trimesh.creation.cylinder(radius=b["coda"]["valore"] / 2, height=b["lunghezza"]["valore"] + 30).apply_translation([x, y, P["vite_mozzo_z"] - 4 - (b["lunghezza"]["valore"] + 30) / 2])
        guai += [f"bussola su {n} contro {k}" for k, f in fermi.items() if M.compenetrazione(c, f) > 0.5]
    assert not guai, guai[:20]


def test_alberino():
    """La vite resta in presa anche con le pastiglie finite, non tocca il fondo del pistoncino, e il motorino prende il codolo."""
    a, prof = Q["alberino_freno_post"], Q["pinza_freno_post"]["profondita_cilindro"]
    n, fronte = Q["madrevite_freno_post"]["lunghezza"], Q["pistoncino_freno_post"]["spessore_fronte"]
    for u in (False, True):
        dentro, _, scorre = consumo(u)
        sporge = dentro - (P["pistone"][1] + scorre)
        presa = -a["punta"] - (sporge - fronte - n)
        print(f"usato={u}: la vite e' in presa per {presa:.1f} mm")
        assert presa > 3 * a["passo_vite"]
    assert a["punta"] > fronte + 1, "col pistoncino tutto indietro la punta non lo tocca"
    assert a["spessore_collare"] < 1.5 and n + 1.5 < prof, "tutta indietro, la madrevite non tocca il collare"  # 1,5 = DORSO in retrotreno.gd
    s = tutto("alberino_freno_post", "nuovo")
    assert s.bounds[0][2] == pytest.approx(-Q["pinza_freno_post"]["lunghezza_corpo"] - a["lunghezza_codolo"], abs=0.05)
    assert s.bounds[1][2] == pytest.approx(-a["punta"], abs=0.05)


def test_modo_officina():
    """La madrevite arretra abbastanza da lasciar rientrare tutto il pistoncino, e nel cilindro c'e' posto."""
    f, n, prof = Q["pistoncino_freno_post"]["spessore_fronte"], Q["madrevite_freno_post"]["lunghezza"], Q["pinza_freno_post"]["profondita_cilindro"]
    assert Q["pistoncino_freno_post"]["lunghezza"] < prof
    assert f + n < prof - 1.5
    for u in (False, True):
        dentro, _, scorre = consumo(u)
        sporge = dentro - (P["pistone"][1] + scorre)
        assert 0 < sporge < 26 and Q["pistoncino_freno_post"]["lunghezza"] - sporge > 13.5 + 1, "la guarnizione resta sul pistoncino"
