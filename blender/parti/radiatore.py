"""Radiatore a flusso orizzontale: tubi piatti tra due vaschette laterali di plastica, alette in mezzo. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from raffreddamento import A, DX, ALTO, BASSO, BICCHIERE, DIETRO_VASCHETTE, ENTRATA, FERRO, FONDA, GIU, IND, LARGA, MASSA, MEZZA_H, MEZZA_L, MEZZO_S, PIOLI, PLASTICA_NERA, PORTA, PRESA_SFIATO, PRESA_VASCHETTA, QR, R_PERNO, R_SPINA, SPURGO, SU, SX, USCITA, VITI_VENTOLA, Y_DX, Y_SX, Z_TELAIO, asta, blocco, bocchettone, dipingi, femmina, fondi, genera, giro, meno, pezzo, posa, quote, somma, b, FASE  # noqa: E402

ID = "radiatore"


def crea(variante="nuovo"):
    q = quote(ID)
    n, st = round(q["altezza_massa"] / q["passo_tubi"]), q["spessore_tubi"]
    passo = q["altezza_massa"] / n
    x0 = MASSA.x - MEZZA_H
    # Tubi piatti e piastre d'estremita'; le alette riempiono gli spazi, un centesimo piu' strette.
    ferri = [blocco((MASSA.x, MASSA.y + v * (MEZZA_L - 1), MASSA.z), (MEZZA_H, 1.0, MEZZO_S), 0) for v in (-1, 1)]
    ferri += [blocco((x0 + passo * (k + 0.5), MASSA.y, MASSA.z), (st / 2, MEZZA_L - 1.5, MEZZO_S - 1), 0) for k in range(n)]
    ferri += [blocco((MASSA.x + v * (MEZZA_H - 0.6), MASSA.y, MASSA.z), (0.6, MEZZA_L - 1.5, MEZZO_S), 0) for v in (-1, 1)]
    tubi = somma(ferri)
    luci = [(x0 + 1.21, x0 + passo / 2 - st / 2 - 0.01)] + [(x0 + passo * (k + 0.5) + st / 2 + 0.01, x0 + passo * (k + 1.5) - st / 2 - 0.01) for k in range(n - 1)] + [(x0 + passo * (n - 0.5) + st / 2 + 0.01, x0 + 2 * MEZZA_H - 1.21)]
    alette = [blocco(((a + c) / 2, MASSA.y, MASSA.z), ((c - a) / 2, MEZZA_L - 2.01, MEZZO_S - 0.6), 0) for a, c in luci]
    # Vaschette: scatole cave coi bocchettoni, i pioli e le borchie del telaio.
    vaschette = []
    for v, y in ((-1, Y_SX), (1, Y_DX)):
        centro, mezzi = ((MASSA.x, y + v * 0.02, MASSA.z), ((ALTO - BASSO) / 2, LARGA / 2 - 0.02, FONDA / 2))
        o = blocco(centro, mezzi, 5.0)
        for k in range(-3, 4):          # nervature
            fondi(o, blocco((MASSA.x + 38.0 * k, y + v * 1.0, MASSA.z), (1.2, LARGA / 2, FONDA / 2 + 1.5), 0.4))
        for p, verso in PIOLI:
            if abs(p.y - y) < LARGA:
                fondi(o, giro([(0, -4), (10, -4), (10, 0), (q["diametro_piolo"] / 2, 0), (q["diametro_piolo"] / 2, 15), (q["diametro_piolo"] / 2 - 2, 18), (0, 18)], p, verso, 40))
        for p in VITI_VENTOLA:
            if abs(p.y - y) < LARGA:
                fondi(o, asta((p.x, p.y, DIETRO_VASCHETTE - 5), (p.x, p.y, Z_TELAIO), 8.5, 40, 0.5))
        porte = [(ENTRATA, IND, q["diametro_bocchettone"], PORTA, 2.8)] if v < 0 else [(USCITA, IND, q["diametro_bocchettone"], PORTA, 2.8)]
        for p, verso, d, lungo_, _ in porte:
            fondi(o, giro([(0, -4), (d / 2 + 4, -4), (d / 2 + 4, 1.5), (0, 1.5)], p, verso, 48))
            fondi(o, giro(bocchettone(d, lungo_), p, verso, 48))
        if v < 0:
            fondi(o, asta(SPURGO + GIU * 12, SPURGO, 9.5, 40, 0.5))
        vuoti = [blocco(centro, (mezzi[0] - 3, mezzi[1] - 3, mezzi[2] - 3), 3.0)]
        vuoti += [asta(p - verso * 12, p + verso * (lungo_ + 5), d / 2 - s, 40, 0.1) for p, verso, d, lungo_, s in porte]
        for p in VITI_VENTOLA:
            if abs(p.y - y) < LARGA:
                vuoti.append(_filetto("vite_ventola", p, IND, 2.0, 15.0))
        if v < 0:
            vuoti.append(_filetto("vite_spurgo_radiatore", SPURGO, SU, 1.0, 24.0))
            vuoti.append(asta(SPURGO + GIU * 2.6, SPURGO + SU * 5, 5.25, 40, 0.1))
        meno(o, vuoti)
        if v > 0:       # bicchiere e foro a scatto per la vaschetta di espansione
            fondi(o, asta(PRESA_VASCHETTA + SX * 12, PRESA_VASCHETTA + DX * BICCHIERE, R_SPINA + 3.0, 48, 0.4))
            fondi(o, asta(PRESA_SFIATO + SX * 12, PRESA_SFIATO + SX * 1, R_PERNO + 3.5, 40, 0.4))
            meno(o, [asta(PRESA_VASCHETTA + SX * 16, PRESA_VASCHETTA + DX * (BICCHIERE + 4), R_SPINA + 0.15, 48, 0.1), asta(PRESA_SFIATO + SX * 16, PRESA_SFIATO + DX * 4, R_PERNO + 0.15, 40, 0.1),
                     asta(PRESA_SFIATO + SX * 9.1, PRESA_SFIATO + SX * 6.7, R_PERNO + 1.15, 40, 0.1)])
        vaschette.append(o)
    perde = variante != "nuovo"
    colata = [("crosta", ((0.52, 0.20, 0.25), 0.0, 0.9), lambda c, n: -45 < c[0] - 60 < 40 and c[1] > Y_DX - LARGA / 2 - 3 and c[1] < Y_DX - LARGA / 2 + 6)] if perde else []
    from comune import materiale
    nero = materiale("vaschette", *PLASTICA_NERA)
    for o in vaschette:
        dipingi(o, "vaschette", nero, *(colata if o is vaschette[1] else []))
    from auto import finito
    ferro = ((0.60, 0.61, 0.62), 1.0, 0.4) if not perde else ((0.42, 0.40, 0.37), 0.8, 0.65)
    massa = finito("massa", [(tubi, "tubi", ferro)] + [(o, "alette", _lamelle(perde)) for o in alette])
    return pezzo(ID, [(massa,)] + [(o,) for o in vaschette])


def _filetto(vite, p, asse, da, a):
    """Foro filettato in fase con la vite che ha il sotto-testa in p; da, a = profondita' sotto la testa."""
    q = quote(vite)
    return posa(femmina(q["diametro_filetto"] / 2, q["passo_filetto"], -a, -da, -q["lunghezza"] + FASE), b(p), b(asse).to_track_quat("Z", "Y"))


_CACHE = {}


def _lamelle(sporche):
    """Materiale delle alette: righe sottili dipinte, una lamella ogni 1,25 mm."""
    import bpy
    import numpy as np
    from comune import materiale
    chiave = ("alette", sporche)
    if chiave in _CACHE and _CACHE[chiave].name in bpy.data.materials:
        return _CACHE[chiave]
    lato = 64
    px = np.ones((lato, lato, 4), np.float32)
    onda = 0.5 + 0.5 * np.cos(np.arange(lato) * 2 * np.pi * 16 / lato)      # 16 lamelle ogni 20 mm
    base = np.array((0.40, 0.33, 0.24) if sporche else (0.50, 0.51, 0.53))
    px[..., :3] = base * (0.10 + 0.9 * onda ** 2)[None, :, None]
    img = bpy.data.images.new("t_alette", lato, lato)
    img.pixels.foreach_set(px.ravel())
    img.pack()
    _CACHE[chiave] = materiale("alette", (1, 1, 1), 0.6, 0.5, immagine=img)
    return _CACHE[chiave]


if __name__ == "__main__":
    genera(ID, crea)
