"""Costruisce la libreria comune dei materiali in game/materiali: scansioni CC0 e texture generate qui.

Uso: python3 strumenti/materiali.py [nome ...]      (serve internet solo per le scansioni)
Ogni materiale ha tre file 2K: _colore, _orm (R occlusione, G ruvidita', B metallo), _normale (verso OpenGL).
Le texture non stanno nei GLB: le assegna game/script/libreria_materiali.gd dal nome del materiale.
"""
import io
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np
import requests

DEST = Path(__file__).resolve().parent.parent / "game" / "materiali"
LATO = 2048
# nome: (sito, codice, saturazione, metallo se la scansione non lo dice)
SCANSIONI = {
    "ruggine": ("polyhaven", "rust_coarse_01", 1.0, 0.0),
    "zincato": ("ambientcg", "Metal041A", 0.35, 1.0),
    "alluminio": ("ambientcg", "Metal032", 0.1, 1.0),
    "tornito": ("ambientcg", "Metal009", 0.15, 1.0),
    "gomma": ("ambientcg", "Rubber004", 0.2, 0.0),
    "attrito": ("ambientcg", "Rubber001", 0.0, 0.0),
    "plastica": ("ambientcg", "Plastic010", 0.0, 0.0),
    "cemento": ("polyhaven", "garage_floor", 0.8, 0.0),
    "legno": ("ambientcg", "Wood095", 0.9, 0.0),
    "tessuto": ("ambientcg", "Fabric061", 0.0, 0.0),
    "feltro": ("ambientcg", "Carpet012", 0.0, 0.0),
}
HDRI = ("autoshop_01", "2k")
IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode={modo}
compress/high_quality=false
compress/normal_map={normale}
mipmaps/generate=true
roughness/mode=1
process/fix_alpha_border=false
detect_3d/compress_to=0
"""


def prendi(url, **k):
    r = requests.get(url, timeout=180, headers={"User-Agent": "panda-169-simulator"}, **k)
    r.raise_for_status()
    return r


def immagine(dati, grigio=False):
    a = cv2.imdecode(np.frombuffer(dati, np.uint8), cv2.IMREAD_GRAYSCALE if grigio else cv2.IMREAD_COLOR)
    return a if a.shape[0] == LATO else cv2.resize(a, (LATO, LATO), interpolation=cv2.INTER_AREA)


def scrivi(nome, tipo, a, qualita=90):
    f = DEST / "texture" / f"{nome}_{tipo}.jpg"
    cv2.imwrite(str(f), a, [cv2.IMWRITE_JPEG_QUALITY, qualita])
    imp = f.with_name(f.name + ".import")
    if not imp.exists():
        imp.write_text(IMPORT.format(modo=2, normale=1 if tipo == "normale" else 2))
    print("creato", f.name, f.stat().st_size // 1024, "KB")


def orm(ao, ruv, met):
    return cv2.merge([met, ruv, ao])  # OpenCV scrive BGR


def scansione(nome):
    sito, codice, sat, metallo = SCANSIONI[nome]
    pieno = lambda v: np.full((LATO, LATO), v, np.uint8)
    if sito == "ambientcg":
        z = zipfile.ZipFile(io.BytesIO(prendi("https://ambientcg.com/get", params={"file": f"{codice}_2K-JPG.zip"}).content))
        voci = {n.rsplit("_", 1)[-1].split(".")[0]: n for n in z.namelist() if n.endswith(".jpg")}
        apri = lambda t, g=False: immagine(z.read(voci[t]), g) if t in voci else None
        col, nor, ruv, ao, met = apri("Color"), apri("NormalGL"), apri("Roughness", 1), apri("AmbientOcclusion", 1), apri("Metalness", 1)
        o = orm(pieno(255) if ao is None else ao, ruv, pieno(int(metallo * 255)) if met is None else met)
    else:
        f = prendi(f"https://api.polyhaven.com/files/{codice}").json()
        col, nor, o = (immagine(prendi(f[k]["2k"]["jpg"]["url"]).content) for k in ("Diffuse", "nor_gl", "arm"))
    hsv = cv2.cvtColor(col, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=sat)
    scrivi(nome, "colore", cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))
    scrivi(nome, "orm", o)
    scrivi(nome, "normale", nor, 93)


def rumore(seme, basso, alto, pendenza=1.0, allunga=1.0, lato=LATO):
    """Rumore ripetibile con frequenze tra basso e alto (cicli per lato), media 0 e varianza 1."""
    f = np.fft.rfft2(np.random.default_rng(seme).standard_normal((lato, lato), np.float32))
    k = np.hypot(np.fft.fftfreq(lato)[:, None] / allunga, np.fft.rfftfreq(lato)[None] * allunga) * lato
    h = np.fft.irfft2(f * np.where((k >= basso) & (k <= alto), np.maximum(k, 1) ** -pendenza, 0)).astype(np.float32)
    return h / h.std()


def uniforma(h):
    """Rende uniforme la distribuzione: una soglia a 0,3 copre il 30% della superficie."""
    n, b = np.histogram(h, 4096)
    return np.interp(h, b[1:], np.cumsum(n) / h.size).astype(np.float32)


def normale(h, forza):
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forza, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forza
    m = np.sqrt(dx * dx + dy * dy + 1)
    return cv2.merge([a.astype(np.uint8) for a in (127.5 + 127.5 / m, 127.5 + 127.5 * dy / m, 127.5 - 127.5 * dx / m)])


def cavita(h, sigma):
    return h - cv2.GaussianBlur(h, (0, 0), sigma, borderType=cv2.BORDER_REFLECT)


def byte(a, lo=0.0, hi=1.0):
    return np.clip((lo + (hi - lo) * a) * 255, 0, 255).astype(np.uint8)


def ghisa():
    """Buccia della fusione in sabbia: granelli, bugne larghe e qualche soffiatura. 2048 px = 60 mm."""
    grana = 0.75 * rumore(1, 60, 260, 0.6) + 0.8 * rumore(7, 26, 90, 0.5)
    h = grana + 0.5 * rumore(2, 6, 22, 1.2) + 0.25 * rumore(3, 260, 700, 0.3)
    fori = np.clip(rumore(4, 20, 90, 0.8) - 2.55, 0, 1.0)
    h -= 5 * fori
    c = uniforma(cavita(h, 9))
    tono = 0.66 + 0.16 * c + 0.015 * rumore(5, 2, 12, 1.0) + 0.03 * rumore(6, 300, 900, 0)
    scrivi("ghisa", "colore", cv2.merge([byte(tono * k) for k in (0.985, 0.99, 1.0)]))
    scrivi("ghisa", "orm", orm(byte(np.clip(0.45 + 0.8 * c, 0, 1)), byte(1 - 0.35 * c, 0.2, 0.85), np.full((LATO, LATO), 255, np.uint8)))
    scrivi("ghisa", "normale", normale(h, 0.42), 93)


def vernice():
    """Vernice a spruzzo su lamiera: buccia d'arancia e pulviscolo. 2048 px = 120 mm."""
    h = 1.0 * rumore(11, 25, 70, 1.0) + 0.12 * rumore(12, 200, 600, 0.5)
    puntini = np.clip(rumore(13, 80, 200, 0.5) - 3.3, 0, 1)
    tono = 0.86 + 0.04 * rumore(14, 2, 20, 1.2) + 0.03 * rumore(15, 200, 900, 0)
    scrivi("vernice", "colore", cv2.merge([byte(tono)] * 3))
    scrivi("vernice", "orm", orm(np.full((LATO, LATO), 255, np.uint8), byte(0.5 + 0.10 * rumore(16, 3, 40, 1.0) + 0.05 * rumore(17, 100, 600, 0.3)), np.zeros((LATO, LATO), np.uint8)))
    scrivi("vernice", "normale", normale(h + 6 * puntini, 0.16), 93)


def macchie():
    """Rumore di servizio per le maschere d'usura. R chiazze larghe, G macchie medie, B grana, gia' uniformi."""
    r, g, b = uniforma(rumore(21, 2, 60, 1.5)), uniforma(rumore(22, 10, 300, 1.2)), uniforma(rumore(23, 60, 900, 0.6))
    scrivi("macchie", "dati", cv2.merge([byte(b), byte(g), byte(r)]), 94)


def righe():
    """Solchi circolari lasciati dalle pastiglie, letti lungo il raggio. R pendenza, G tono delle fasce, B profondita'."""
    n, rng = 2048, np.random.default_rng(31)
    h = np.zeros(n, np.float32)
    x = np.arange(n)
    for _ in range(420):  # tanti segni fini, pochi solchi larghi
        largo, dove = rng.gamma(1.3, 1.6) + 0.7, rng.integers(n)
        d = np.minimum(np.abs(x - dove), n - np.abs(x - dove))
        h -= rng.gamma(1.2, 0.35) * np.exp(-(d / largo) ** 2)
    for _ in range(14):
        largo, dove = rng.uniform(5, 16), rng.integers(n)
        d = np.minimum(np.abs(x - dove), n - np.abs(x - dove))
        h -= rng.uniform(1.0, 3.0) * np.exp(-(d / largo) ** 2)
    pend = (np.roll(h, -1) - np.roll(h, 1)) / 2
    f = np.fft.rfft(rng.standard_normal(n))
    k = np.arange(f.size)
    fasce = np.fft.irfft(f * np.where((k > 2) & (k < 200), np.maximum(k, 1.0) ** -0.7, 0))
    fasce = np.argsort(np.argsort(fasce)) / n
    prof = np.clip(-h / 4, 0, 1)
    riga = np.stack([prof, fasce, np.clip(0.5 + pend * 0.35, 0, 1)], -1)
    f = DEST / "texture" / "righe_dati.png"
    cv2.imwrite(str(f), np.repeat((riga * 255).astype(np.uint8)[None], 4, 0))
    imp = f.with_name(f.name + ".import")
    if not imp.exists():
        imp.write_text(IMPORT.format(modo=0, normale=2))
    print("creato", f.name)


def fianco():
    """Fianco del pneumatico in coordinate polari: 8192 px = un giro, 1024 px = raggio da 165 a 290 mm.

    Altezza vera delle scritte (0,5-0,8 mm): colore uniforme, le lettere si leggono solo con la luce. Nessun marchio.
    """
    from PIL import Image, ImageDraw, ImageFont
    largo, alto = 8192, 1024
    mm_px = 125.0 / alto  # radiale; lungo il giro un pixel vale 2 pi r / 8192
    car = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
    h = np.zeros((alto, largo), np.float32)

    def scritta(testo, gradi, r, corpo_mm, rilievo, vuota=False):
        """Lettere larghe quanto serve per non deformarsi a quel raggio."""
        corpo = corpo_mm / mm_px
        f = ImageFont.truetype(car, round(corpo * 1.37))
        s = 3
        x0, y0, x1, y1 = f.getbbox(testo, stroke_width=s if vuota else 0)
        im = Image.new("L", (x1 - x0 + 8, y1 - y0 + 8))
        d = ImageDraw.Draw(im)
        if vuota:
            d.text((4 - x0, 4 - y0), testo, font=f, fill=0, stroke_width=s, stroke_fill=255)
        else:
            d.text((4 - x0, 4 - y0), testo, font=f, fill=255)
        k = mm_px / (2 * np.pi * r / largo)
        a = np.asarray(im.resize((round(im.width * k), im.height), Image.LANCZOS), np.float32) / 255
        riga = round((290 - r) / mm_px - a.shape[0] / 2)
        col = (round(gradi / 360 * largo) + np.arange(a.shape[1]) - a.shape[1] // 2) % largo
        zona = h[riga:riga + a.shape[0]]
        zona[:, col] = np.maximum(zona[:, col], a * rilievo)

    r = 290 - (np.arange(alto) + 0.5) * mm_px
    anello = lambda r0, largo_mm, rilievo: rilievo * np.exp(-(((r - r0) / largo_mm) ** 4))[:, None]
    for r0, l, e in ((272, 0.7, 0.6), (269.5, 0.45, 0.4), (207, 0.6, 0.5), (194, 0.5, 0.45), (184.5, 0.9, 0.7)):
        h += anello(r0, l, e)
    # Fascia a righine radiali verso la spalla, come su quasi tutte le gomme.
    ang = np.arange(largo) / largo
    h += 0.35 * (np.sin(2 * np.pi * 480 * ang) > 0.1)[None] * ((r > 258.5) & (r < 267.5))[:, None]
    for g in (45, 225):
        scritta("155/80 R13", g, 238, 15, 0.8)
        scritta("79T", g + 47, 238, 15, 0.8)
        scritta("TUBELESS", g + 98, 241, 8, 0.6, True)
        scritta("RADIAL", g + 128, 241, 8, 0.6, True)
        scritta("MAX LOAD 437 kg", g + 20, 220, 4.2, 0.45)
        scritta("STEEL BELTED", g + 60, 220, 4.2, 0.45)
        scritta("TREAD 4 PLIES   SIDEWALL 1 PLY", g + 108, 220, 3.4, 0.4)
        scritta("OUTSIDE", g + 150, 220, 4.2, 0.45)
    for i in range(6):  # triangolini degli indicatori d'usura
        scritta("\u25B2", 60 * i + 2, 275.5, 3.2, 0.6)
    h = cv2.GaussianBlur(h, (0, 0), 1.3, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
    h += 0.012 * cv2.resize(rumore(41, 40, 500, 0.4), (largo, alto), interpolation=cv2.INTER_AREA)
    # Pendenze in mm su mm: x lungo il giro, y verso il basso dell'immagine (cioe' verso l'asse).
    passo_x = (2 * np.pi * r / largo)[:, None]
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / passo_x
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / mm_px
    m = np.sqrt(dx * dx + dy * dy + 1)
    rilievo = np.clip(h / 0.9, 0, 1)
    # R e G normale, B rilievo: serve a sporcare il fondo e a lucidare le lettere.
    a = cv2.merge([byte(rilievo), (127.5 + 127.5 * dy / m).astype(np.uint8), (127.5 - 127.5 * dx / m).astype(np.uint8)])
    scrivi("fianco", "dati", a, 92)


def ambiente():
    n, ris = HDRI
    f = DEST / "ambiente" / "officina.hdr"
    f.write_bytes(prendi(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/{ris}/{n}_{ris}.hdr").content)
    imp = f.with_name(f.name + ".import")
    if not imp.exists():
        imp.write_text(IMPORT.format(modo=0, normale=2))
    print("creato", f.name, f.stat().st_size // 1024, "KB")


def fonti():
    righe_ = ["# Fonti dei materiali", "",
              "Generato da `strumenti/materiali.py`. Tutto e' CC0 (pubblico dominio): si puo' usare e distribuire senza obblighi.", "",
              "| Materiale | Origine | Pagina |", "|---|---|---|"]
    for n, (sito, codice, *_) in SCANSIONI.items():
        pagina = f"https://ambientcg.com/a/{codice}" if sito == "ambientcg" else f"https://polyhaven.com/a/{codice}"
        righe_.append(f"| `{n}` | {'ambientCG' if sito == 'ambientcg' else 'Poly Haven'}, {codice}, 2K | {pagina} |")
    righe_.append(f"| `ambiente/officina.hdr` | Poly Haven, {HDRI[0]}, {HDRI[1].upper()} | https://polyhaven.com/a/{HDRI[0]} |")
    for n, c in (("ghisa", "buccia di fusione"), ("vernice", "buccia d'arancia"), ("macchie", "maschere d'usura"), ("righe", "solchi della pista"), ("fianco", "scritte del pneumatico, senza marchi")):
        righe_.append(f"| `{n}` | generato da `strumenti/materiali.py` ({c}) | - |")
    righe_ += ["", "Modifiche alle scansioni: saturazione ridotta sui metalli, mappe di occlusione, ruvidita' e metallo riunite in un file solo.",
               "Licenze: https://docs.ambientcg.com/license/ e https://polyhaven.com/license"]
    (DEST / "FONTI.md").write_text("\n".join(righe_) + "\n", encoding="utf-8")


PROPRI = {"ghisa": ghisa, "vernice": vernice, "macchie": macchie, "righe": righe, "fianco": fianco, "ambiente": ambiente}

if __name__ == "__main__":
    for d in ("texture", "ambiente"):
        (DEST / d).mkdir(parents=True, exist_ok=True)
    for n in sys.argv[1:] or [*SCANSIONI, *PROPRI]:
        PROPRI[n]() if n in PROPRI else scansione(n)
    fonti()
