"""Per ogni pezzo scrive un piccolo volume che dice quanto e' pieno lo spazio attorno a ogni punto.

Sulla superficie piana vale 0,5; negli angoli interni di piu' (li' si fermano polvere, grasso e ruggine), sugli spigoli
di meno (li' la vernice si consuma e lo spigolo va smussato). Legge i GLB esportati e non li modifica.
R = raggio piccolo (smussi, spigoli), G = raggio grande (cavita').
Uso: python3 strumenti/campi.py [id ...]   ("attrezzi" = tutta la cassetta)   Da rilanciare quando cambia la forma di un pezzo.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter

GAME = Path(__file__).resolve().parent.parent / "game"
DEST = GAME / "materiali" / "campi"
# Tutti i pezzi della libreria hanno un campo. Qui solo quelli con misure scelte a mano; per gli altri vedi misure().
# id: (passo mm, raggio piccolo mm, raggio grande mm)
PEZZI = {
    "disco_freno_ant": (1.4, 1.4, 5.0), "pastiglia_freno_ant": (0.7, 0.6, 3.0), "pinza_freno_ant": (0.9, 1.0, 5.0),
    "supporto_pinza_ant": (0.9, 1.0, 5.0), "pistoncino_freno_ant": (0.6, 0.6, 3.0), "perno_guida_pinza_ant": (0.4, 0.4, 1.8),
    "vite_supporto_ant": (0.35, 0.35, 1.6), "perno_inferiore_pinza_ant": (0.35, 0.35, 1.6), "mozzo_ant": (1.0, 0.8, 4.0),
    "cuscinetto_ruota_ant": (0.7, 0.6, 2.5), "vite_spina_disco_ant": (0.35, 0.35, 1.6), "vite_disco_ant": (0.3, 0.3, 1.4),
    "cerchio_ant": (2.0, 1.8, 7.0), "pneumatico_ant": (2.8, 2.4, 6.0), "bullone_ruota": (0.4, 0.4, 2.0),
    "tubo_acqua": (1.5, 1.5, 6.0), "sportelli_aria": (1.0, 1.0, 4.0), "mezza_scatola_dx": (2.0, 2.0, 7.0), "mezza_scatola_sx": (2.0, 2.0, 7.0), "vaschetta_acqua": (1.2, 1.2, 5.0), "traversa_superiore_ant": (1.8, 1.8, 6.0),
    "faro_ant": (1.8, 1.8, 6.0), "vaschetta_batteria": (0.8, 0.8, 4.0), "pompa_benzina": (0.9, 0.9, 4.0),
    "coppa_olio": (1.0, 1.0, 4.0), "guarnizione_testata": (0.4, 0.4, 1.6),
    "duomo_ant": (1.0, 1.0, 4.0), "traversa_ant": (1.4, 1.4, 5.0), "piatto_post": (1.1, 1.1, 5.0), "servofreno": (1.6, 1.6, 6.0), "assale_post": (2.6, 2.6, 7.0), "scocca_post": (2.6, 2.6, 7.0),
}
# Lamiere sottili e grandi: il volume pieno non le vede. Il campo tiene invece il verso in cui la lamiera si piega. id: (passo mm, raggio mm)
GUSCI = {
    "fiancata": (11.0, 17.0), "tetto": (10.0, 16.0), "pianale": (10.0, 16.0), "paratia": (8.0, 14.0), "pannello_coda": (9.0, 15.0), "sottoporta": (6.0, 11.0), "passaruota_post": (6.0, 11.0), "tunnel_pianale": (4.0, 9.0),
    "longherone_ant": (4.5, 8.0), "traversa_rinforzo_ant": (6.0, 9.0),
    "cofano_ant": (9.0, 14.0), "parafango_ant": (8.0, 13.0), "ossatura_parafango": (8.0, 13.0), "paraurti_ant": (9.0, 14.0), "paraurti_post": (9.0, 14.0), "porta_ant": (9.0, 14.0), "porta_post": (9.0, 14.0), "portellone": (9.0, 14.0),
    "passaruota_ant": (7.0, 11.0), "rivestimento_plancia": (9.0, 14.0), "tappeto_pavimento": (9.0, 14.0), "traversa_plancia": (7.0, 11.0), "montante_plancia": (4.0, 7.0), "paracalore_pianale": (4.0, 8.0), "paracalore_scarico": (2.5, 5.0), "silenziatore_post": (6.0, 10.0), "tubo_scarico_centrale": (6.0, 10.0), "condotto_centrale": (5.0, 8.0), "rivestimento_quarto": (7.0, 11.0), "rivestimento_montante_ant": (6.0, 10.0), "rivestimento_montante_inf": (6.0, 10.0), "rivestimento_montante_sup": (6.0, 10.0),
    "pannello_laterale_post": (6.0, 10.0), "raccordo_soglia": (5.0, 8.0), "soglia": (6.0, 10.0), "rivestimento_bagagliaio": (6.0, 10.0), "tappeto_bagagliaio": (8.0, 12.0), "cassetto_plancia": (5.0, 8.0), "cornice_quadro": (4.0, 7.0), "vano_plancia": (4.0, 7.0), "mobiletto": (5.0, 8.0), "condotto_laterale": (5.0, 8.0), "condotto_parabrezza": (5.0, 8.0), "alzacristallo_post": (2.5, 5.0), "pannello_portellone": (6.0, 10.0),
}
CELLE = 0.45e6    # tetto per volume: oltre, il passo cresce


def libreria():
    testo = (GAME / "script/libreria_materiali.gd").read_text(encoding="utf-8")
    testo = testo[testo.index("const PEZZI"):testo.index("static var")]
    return re.findall(r'^\t"(\w+)": |(?<=ZINCO, )"(\w+)": |(?<=SCOCCA, )"(\w+)": |(?<=INOX, )"(\w+)": ', testo, re.M)


def misure(percorso):
    lati = trimesh.load(percorso, force="mesh").extents * 1000 + 4
    passo = round(max(0.35, min(lati) / 38, (float(np.prod(lati)) / CELLE) ** (1 / 3)), 2)
    return passo, passo, max(1.6, min(4 * passo, 6.0))


# Vetri, nastri e tubi lunghi e sottili: un volume che li contiene sarebbe troppo grosso. Restano senza sporco negli angoli.
SENZA = {"tubo_lavalunotto", "tubo_lavacristallo", "spazzola_tergicristallo_guida", "spazzola_tergicristallo_pass", "tubo_mandata", "tubo_vapori_motore", "tubo_sfiato_serbatoio", "bocchettone_benzina",
         "parabrezza", "lunotto", "mensola_bagagli", "cintura_ant", "cintura_post", "vetro_porta_ant", "vetro_porta_post", "vetro_laterale", "guarnizione_portellone", "cavo_cofano", "targa_ant", "targa_post",
         "tubo_aspirazione_clima", "tubo_liquido_clima", "filtro_abitacolo", "stazione_clima",
         "tubi_freno", "cavo_freno_mano", "cavo_frizione", "cavo_innesto", "cavo_selezione", "cavi_riscaldatore",
         "cablaggio_motore", "cablaggio_anteriore", "cablaggio_plancia", "cablaggio_posteriore", "cablaggio_fendinebbia", "cablaggio_clima", "cablaggio_porte", "cablaggio_frecce", "cavo_antenna", "antenna", "cablaggio_airbag", "cablaggio_porta_ant", "cablaggio_porta_post", "cablaggio_portellone", "cavo_positivo", "cavo_alternatore", "cavo_massa"}

IMPORT = """[remap]

importer="3d_texture"
type="CompressedTexture3D"

[params]

compress/mode=0
compress/channel_pack=1
mipmaps/generate=false
slices/horizontal={0}
slices/vertical={1}
"""


def pieno(m, passo, bordo):
    """Griglia (z, y, x) dello spazio pieno. Si contano le facce attraversate salendo lungo y, col loro verso."""
    lo = m.bounds[0] - bordo
    n = np.ceil((m.bounds[1] + bordo - lo) / passo).astype(int)
    dif = np.zeros((n[2], n[1] + 1, n[0]), np.int32)
    t = (m.triangles - lo) / passo - 0.5 + np.array([0.00137, 0, 0.00211])  # mai una linea di griglia esattamente su uno spigolo
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2])
    for i in np.flatnonzero(np.abs(area) > 1e-12):
        q = t[i]
        x = np.arange(max(int(np.ceil(q[:, 0].min())), 0), min(int(np.floor(q[:, 0].max())), n[0] - 1) + 1)
        z = np.arange(max(int(np.ceil(q[:, 2].min())), 0), min(int(np.floor(q[:, 2].max())), n[2] - 1) + 1)
        if not len(x) or not len(z):
            continue
        gx, gz = np.meshgrid(x, z)
        u = ((gx - q[0, 0]) * (q[2, 2] - q[0, 2]) - (q[2, 0] - q[0, 0]) * (gz - q[0, 2])) / area[i]
        v = ((q[1, 0] - q[0, 0]) * (gz - q[0, 2]) - (gx - q[0, 0]) * (q[1, 2] - q[0, 2])) / area[i]
        s = (u >= 0) & (v >= 0) & (u + v <= 1)
        y = q[0, 1] + u[s] * (q[1, 1] - q[0, 1]) + v[s] * (q[2, 1] - q[0, 1])
        k = np.clip(np.ceil(y).astype(int), 0, n[1])
        np.add.at(dif, (gz[s], k, gx[s]), 1 if area[i] > 0 else -1)
    somma = np.cumsum(dif, 1)[:, :-1]
    if abs(somma.min()) > somma.max():
        somma = -somma
    return (somma > 0).astype(np.float32), lo, n


def campo(percorso, passo, piccolo, grande):
    """percorso: il GLB del pezzo, oppure una mesh gia' in mm."""
    s = percorso
    if isinstance(percorso, Path):
        s = trimesh.load(percorso, force="mesh")
        s.apply_scale(1000)
    v, lo, n = pieno(s, passo, 2.2 * passo)
    f = [np.clip(gaussian_filter(v, r / passo) * 255, 0, 255).astype(np.uint8) for r in (piccolo, grande)]
    volume = v.sum() * passo ** 3
    if abs(volume / abs(s.volume) - 1) > 0.12:
        print(f"  attenzione {getattr(percorso, 'name', 'attrezzo')}: volume {volume:.0f} contro {abs(s.volume):.0f}")
    return f, lo, n


def campo_guscio(percorso, passo, raggio):
    """In ogni cella dove stanno, in media, i punti vicini della lamiera: (media - cella) / raggio, da -1 a 1 scritto 0-255."""
    s = trimesh.load(percorso, force="mesh")
    s.apply_scale(1000)
    lo = s.bounds[0] - 2.2 * passo
    n = np.ceil((s.bounds[1] + 2.2 * passo - lo) / passo).astype(int)
    p, _ = trimesh.sample.sample_surface(s, int(min(s.area / passo ** 2 * 60, 6e6)), seed=1)
    q = (p - lo) / passo - 0.5
    base = np.floor(q).astype(int)
    griglie = np.zeros((4, n[2], n[1], n[0]))
    for d in np.ndindex(2, 2, 2):  # ogni punto si divide fra le otto celle attorno
        c = base + d
        peso = np.prod(1 - np.abs(q - c), axis=1)
        dove = np.ravel_multi_index((c[:, 2], c[:, 1], c[:, 0]), tuple(n[::-1]))
        for k, v in enumerate((peso, *(peso * p[:, j] for j in range(3)))):
            griglie[k] += np.bincount(dove, v, minlength=int(np.prod(n))).reshape(tuple(n[::-1]))
    griglie = [gaussian_filter(g, raggio / passo, mode="constant") for g in griglie]
    centri = np.meshgrid(*(lo[j] + (np.arange(n[j]) + 0.5) * passo for j in (2, 1, 0)), indexing="ij")[::-1]
    m = np.maximum(griglie[0], 1e-3)
    pieno_ = griglie[0] > 1e-3
    return [np.clip(np.where(pieno_, (griglie[j + 1] / m - centri[j]) / raggio, 0) * 127.5 + 127.5, 0, 255).astype(np.uint8) for j in range(3)], lo, n


def attrezzi(indice, visti):
    """Un volume piccolo per ogni oggetto di attrezzi.glb, nel sistema della sua mesh."""
    scena = trimesh.load(GAME / "modelli/attrezzi.glb")
    parti = {}
    for nodo in scena.graph.nodes_geometry:  # chi ha piu' materiali e' diviso in figli: nome_1, nome_2...
        padre = scena.graph.transforms.parents.get(nodo)
        parti.setdefault(nodo if padre in (None, scena.graph.base_frame) else padre, []).append(scena.geometry[scena.graph[nodo][1]])
    for nome, pezzi in sorted(parti.items()):
        m = trimesh.util.concatenate([trimesh.Trimesh(p.vertices * 1000, p.faces, process=False) for p in pezzi])
        lati = m.extents + 4
        passo = round(max(0.4, min(lati) / 26, (float(np.prod(lati)) / 1.2e5) ** (1 / 3)), 2)
        volumi, lo, n = campo(m, passo, passo, max(1.6, min(4 * passo, 6.0)))
        salva(f"attrezzo_{nome}", volumi, lo, n, passo, passo, indice, visti)


def salva(stelo, volumi, lo, n, passo, piccolo, indice, visti, guscio=False):
    """Le fette del volume in un foglio solo. Se cambiano solo i materiali il volume e' lo stesso: ne basta uno."""
    firma = hashlib.md5(b"".join(x.tobytes() for x in volumi)).hexdigest()
    if firma not in visti:
        col = int(np.ceil(np.sqrt(n[2] * n[1] / n[0])))
        rig = int(np.ceil(n[2] / col))
        foglio = np.zeros((rig * n[1], col * n[0], 3), np.uint8)
        for k in range(n[2]):
            y, x = k // col * n[1], k % col * n[0]
            for canale, v in zip((2, 1, 0), volumi):
                foglio[y:y + n[1], x:x + n[0], canale] = v[k]
        cv2.imwrite(str(DEST / f"{stelo}.png"), foglio)
        (DEST / f"{stelo}.png.import").write_text(IMPORT.format(col, rig))
        visti[firma] = (stelo, col * rig)
    indice[stelo] = {"file": visti[firma][0], "min_mm": [round(float(c), 4) for c in lo], "lati_mm": [round(float(c) * passo, 4) for c in (n[0], n[1], visti[firma][1])], "passo_mm": passo, "raggio_mm": piccolo, **({"guscio": True} if guscio else {})}
    print("creato", stelo, "->", visti[firma][0], n)


def main(scelti):
    DEST.mkdir(parents=True, exist_ok=True)
    indice = json.loads((DEST / "indice.json").read_text()) if (DEST / "indice.json").exists() else {}
    visti = {}
    for pezzo in scelti or ["".join(x) for x in libreria()]:
        if pezzo in SENZA or pezzo == "attrezzi":
            continue
        varianti = json.loads((GAME / "dati/parti" / f"{pezzo}.json").read_text(encoding="utf-8"))["varianti"]
        modelli = sorted({v[k] for v in varianti.values() for k in ("modello", "modello_sx") if k in v})
        guscio = pezzo in GUSCI
        passo, piccolo, grande = (*GUSCI[pezzo], 0.0) if guscio else PEZZI.get(pezzo) or misure(GAME / modelli[0].removeprefix("res://"))
        for modello in modelli:
            volumi, lo, n = campo_guscio(GAME / modello.removeprefix("res://"), passo, piccolo) if guscio else campo(GAME / modello.removeprefix("res://"), passo, piccolo, grande)
            salva(Path(modello).stem, volumi, lo, n, passo, piccolo, indice, visti, guscio)
    if not scelti or "attrezzi" in scelti:
        attrezzi(indice, visti)
    (DEST / "indice.json").write_text(json.dumps(indice, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
