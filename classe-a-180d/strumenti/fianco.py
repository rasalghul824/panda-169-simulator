"""Scritte in rilievo sul fianco del pneumatico, senza marchi: game/materiali/texture/fianco_dati.jpg.

Coordinate polari: 8192 px = un giro, 1024 px = raggio da 201 a 326 mm (gli stessi numeri di superficie.gdshaderinc).
R e G = pendenze, B = rilievo. Colore uniforme: le lettere si leggono con la luce. Rifarlo se cambia la misura della gomma.
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

GAME = Path(__file__).resolve().parent.parent / "game"
CARATTERE = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
FUORI, ALTO_MM = 326.0, 125.0
LARGO, ALTO = 8192, 1024


def main():
    q = json.loads((GAME / "dati/parti/pneumatico_ant.json").read_text(encoding="utf-8"))["quote"]
    sigla = f"{q['larghezza_nominale']['valore']:.0f}/{q['rapporto_h_s']['valore']:.0f} R{q['calettamento_pollici']['valore']:.0f}"
    carico = f"{q['indice_carico']['valore']:.0f}V"
    mm_px = ALTO_MM / ALTO  # radiale; lungo il giro un pixel vale 2 pi r / 8192
    h = np.zeros((ALTO, LARGO), np.float32)

    def scritta(testo, gradi, raggio, corpo_mm, rilievo, vuota=False):
        """Lettere larghe quanto serve per non deformarsi a quel raggio."""
        f = ImageFont.truetype(CARATTERE, round(corpo_mm / mm_px * 1.37))
        s = 3 if vuota else 0
        x0, y0, x1, y1 = f.getbbox(testo, stroke_width=s)
        im = Image.new("L", (int(x1 - x0) + 8, int(y1 - y0) + 8))
        d = ImageDraw.Draw(im)
        d.text((4 - x0, 4 - y0), testo, font=f, fill=0 if vuota else 255, stroke_width=s, stroke_fill=255)
        k = mm_px / (2 * np.pi * raggio / LARGO)
        a = np.asarray(im.resize((round(im.width * k), im.height), Image.LANCZOS), np.float32) / 255
        riga = round((FUORI - raggio) / mm_px - a.shape[0] / 2)
        col = (round(gradi / 360 * LARGO) + np.arange(a.shape[1]) - a.shape[1] // 2) % LARGO
        zona = h[riga:riga + a.shape[0]]
        zona[:, col] = np.maximum(zona[:, col], a * rilievo)

    r = FUORI - (np.arange(ALTO) + 0.5) * mm_px
    for r0, l, e in ((307, 0.7, 0.6), (304.5, 0.45, 0.4), (243, 0.6, 0.5), (232, 0.5, 0.45), (223.5, 0.9, 0.7)):
        h += (e * np.exp(-(((r - r0) / l) ** 4)))[:, None]
    # Fascia a righine radiali verso la spalla.
    ang = np.arange(LARGO) / LARGO
    h += 0.35 * (np.sin(2 * np.pi * 540 * ang) > 0.1)[None] * ((r > 293.5) & (r < 302.5))[:, None]
    for g in (45, 225):
        scritta(sigla, g, 273, 15, 0.8)
        scritta(carico, g + 42, 273, 15, 0.8)
        scritta("TUBELESS", g + 98, 276, 8, 0.6, True)
        scritta("RADIAL", g + 128, 276, 8, 0.6, True)
        scritta("MAX LOAD 630 kg", g + 20, 255, 4.2, 0.45)
        scritta("STEEL BELTED", g + 60, 255, 4.2, 0.45)
        scritta("OUTSIDE", g + 150, 255, 4.2, 0.45)
    for i in range(6):  # triangolini degli indicatori d'usura
        scritta("\u25B2", 60 * i + 2, 310.5, 3.2, 0.6)
    h = cv2.GaussianBlur(h, (0, 0), 1.3)
    h += 0.012 * cv2.GaussianBlur(np.random.default_rng(41).normal(0, 1, h.shape).astype(np.float32), (0, 0), 2.0) * 7
    passo_x = (2 * np.pi * r / LARGO)[:, None]
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / passo_x
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 / mm_px
    m = np.sqrt(dx * dx + dy * dy + 1)
    a = cv2.merge([(np.clip(h / 0.9, 0, 1) * 255).astype(np.uint8), (127.5 + 127.5 * dy / m).astype(np.uint8), (127.5 - 127.5 * dx / m).astype(np.uint8)])
    cv2.imwrite(str(GAME / "materiali/texture/fianco_dati.jpg"), a, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("creato fianco_dati.jpg")


if __name__ == "__main__":
    main()
