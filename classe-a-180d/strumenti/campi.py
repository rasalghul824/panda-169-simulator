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
    "cerchio_ant": (2.0, 1.8, 7.0), "pneumatico_ant": (2.8, 2.4, 6.0), "bullone_ruota": (0.4, 0.4, 2.0),
    "disco_freno_ant": (1.6, 1.4, 5.0),
    # piu' fitti del solito: col passo automatico gli spigoli dei getti sembrano ondulati
    "pinza_freno_ant": (1.1, 1.2, 4.5),
    "supporto_pinza_ant": (1.1, 1.2, 4.5),
    "pinza_freno_post": (1.1, 1.2, 4.5),
    "supporto_pinza_post": (1.1, 1.2, 4.5),
    "disco_freno_post": (1.6, 1.4, 5.0),
    "mozzo_post": (1.1, 1.2, 4.5),
    "mozzo_ant": (1.1, 1.2, 4.5),
    "braccio_ant": (2.2, 2.0, 6.5),
    "semiasse_ant": (1.6, 1.5, 5.0),
}
# Lamiere sottili e grandi: il volume pieno non le vede. Il campo tiene invece il verso in cui la lamiera si piega. id: (passo mm, raggio mm)
GUSCI = {"parapolvere_ant": (2.5, 5.0), "parapolvere_post": (2.5, 5.0), "duomo_ant": (4.0, 8.0)}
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
SENZA = set()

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
