"""Impianto di scarico dal catalizzatore in poi. Coordinate dell'auto, come blender/auto.py: x = basso, y = verso la ruota destra, z = indietro.

Gli ingombri di tubo e silenziatore sono di catalogo; il percorso e' un'ipotesi: sotto coppa e barra, sotto l'arco della traversa, sopra l'assale.
`python3 blender/scarico.py` scrive game/dati/scarico.json: posizioni e moti, letti da tests/scarico.py e game/script/scarico.gd.
"""
import json
import math

from motore import BORCHIE, CATALIZZATORE, DADO_FLANGIA, FACCIA_BORCHIE, FACCIA_STAFFA, FIANCO_STAFFA, FLANGIA_X, P, PRIGIONIERI, USCITA_SCARICO, U_BORCHIE, VERSO_SCARICO, VITE_STAFFA_TUBO, VITI_STAFFA_BLOCCO, flangia, prigioniero, sagoma_flangia, verso_y  # noqa: F401
from auto import GOMMA, asta, b, blocco, finito, giro, lunghezza, meno, morbida, piastra, punto, somma, tubo  # noqa: F401
from comune import DATI, estruso, fondi, materiale, posa, ruggine, sottrai, uv_cubica  # noqa: F401
from minuteria import FASE, filetto, genera, quote  # noqa: F401
from mathutils import Vector
from shapely.geometry import Point, box  # noqa: F401
from shapely.ops import unary_union  # noqa: F401

DX, SU, DIETRO = Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, 0, 1))
MOTORE = punto("motore")
QT, QS, QU, QF, QM, QN = (quote(i) for i in ("tubo_scarico_centrale", "silenziatore_post", "guarnizione_scarico", "fascetta_scarico", "gommino_scarico", "gancio_scarico"))
LAMIERA = ((0.46, 0.45, 0.43), 1.0, 0.42)
VISSUTO = ((0.13, 0.055, 0.025), 0.2, 0.9)
CALZA = ((0.55, 0.54, 0.52), 1.0, 0.5)
SCOCCA = ((0.80, 0.33, 0.06), 0.2, 0.5)

# --- Tubo centrale ----------------------------------------------------------------------------------------------------
FLANGIA = USCITA_SCARICO[-1] + MOTORE                       # faccia del catalizzatore
FACCIA = FLANGIA + VERSO_SCARICO * (QU["spessore"] + 0.1)   # faccia della flangia del tubo
Y, BASSO, ALTO = -600.0, 90.0, -117.0                       # lato, altezza davanti, altezza sopra l'assale
CORRE = 62.0                                                # altezza sotto il pavimento
FLESSIBILE = -95.0                                          # dove comincia
FINE_FLESSIBILE = FLESSIBILE + QT["lunghezza_flessibile"]
FINE_TUBO = 1797.0                                          # ritoccato perche' l'ingombro sia quello di catalogo
CURVA = FLANGIA + VERSO_SCARICO * ((BASSO - FLANGIA.x) / VERSO_SCARICO.x)
LINEA_DAVANTI = morbida([FACCIA, CURVA, Vector((BASSO, Y, FLESSIBILE - 12)), Vector((BASSO, Y, FLESSIBILE + 14))], 60, 5)
LINEA_DIETRO = morbida([Vector((BASSO, Y, FINE_FLESSIBILE - 14)), Vector((BASSO, Y, 262)), Vector((CORRE, Y, 420)), Vector((CORRE, Y, FINE_TUBO))], 90, 6)

# --- Silenziatore -----------------------------------------------------------------------------------------------------
INIZIO_SIL = FINE_TUBO - QT["innesto"]
CORPO = Vector((-90.0, -645.0, 2204.0))                     # centro della faccia davanti
FINE_CORPO = CORPO.z + QS["lunghezza_corpo"]
LINEA_ENTRATA = morbida([Vector((CORRE, Y, INIZIO_SIL)), Vector((CORRE, Y, 1862)), Vector((ALTO, Y, 2022)), Vector((ALTO, Y, CORPO.z + 0.6))], 70, 6)
USCITA = Vector((-65.0, -700.0, FINE_CORPO))
FINE_SIL = INIZIO_SIL + QS["lunghezza"]
LINEA_USCITA = morbida([USCITA - DIETRO * 0.6, USCITA + DIETRO * 16, Vector((USCITA.x + 10, USCITA.y, FINE_SIL - 7.0))], 60, 4)
CANNA_1, CANNA_2, CANNA_3 = (ALTO, Y), (-52.0, -612.0), (USCITA.x, USCITA.y)   # tubi interni: entrata, ritorno, uscita
CENTRO_FASCETTA = Vector((CORRE, Y, FINE_TUBO - 22.0))

# --- Appesi: (nome, fianco da cui sporge il perno, verso) ----------------------------------------------------------------
STACCO = 11.5                                               # dal fianco allo spallamento del perno
MEZZO_GOMMINO = QM["spessore"] / 2
_r, _l = QT["diametro_tubo"] / 2, QS["larghezza_corpo"] / 2
APPESI = [("tubo 0", Vector((CORRE, Y - _r, 460)), -1), ("tubo 1", Vector((CORRE, Y + _r, 1460)), 1),
          ("silenziatore 0", Vector((CORPO.x, CORPO.y + _l, 2275)), 1), ("silenziatore 1", Vector((CORPO.x, CORPO.y - _l, 2495)), -1)]


def centro_perno(fianco, v):
    return fianco + DX * v * (STACCO + 0.1 + MEZZO_GOMMINO)


def perno(fianco, v, dentro):
    """Tondino con spallamento e punta larga, saldato al fianco. dentro = quanto entra nella lamiera."""
    r, s, f = QN["diametro_perno"] / 2, STACCO, STACCO + QM["spessore"] + 0.2
    return giro([(0, -dentro), (8, -dentro), (8, 1.5), (r, 3), (r, s - 3), (r + 3, s - 3), (r + 3, s), (r, s), (r, f), (r + 2.5, f), (r + 2.5, f + 1.5), (r - 1.5, f + 7), (0, f + 7)], fianco, DX * v, 24)


# --- Paracalore sotto il pavimento --------------------------------------------------------------------------------------
QPP = quote("paracalore_pianale")
SU_PAVIMENTO = -centro_perno(*APPESI[0][1:]).x + QM["interasse_fori"] + QN["altezza_gancio"] + 2.5      # come SU_GANCI in blender/scocca.py
SU_SCUDO = SU_PAVIMENTO - QPP["distanza_pavimento"]         # faccia alta del paracalore, contro i distanziali del pianale
SCUDO_Z = (500.0, 500.0 + QPP["lunghezza"])
VITI_SCUDO = [Vector((-(SU_SCUDO - QPP["spessore"] - 0.05), Y + d, z)) for z in (SCUDO_Z[0] + 60, SCUDO_Z[1] - 60) for d in (-60.0, 60.0)]


def cavo(linea, r, s, lati=32):
    """Tubo vuoto lungo una linea: (pieno, vuoto). Il vuoto esce dai due capi."""
    dentro = [linea[0] - (linea[1] - linea[0]).normalized() * 4] + list(linea) + [linea[-1] + (linea[-1] - linea[-2]).normalized() * 4]
    return tubo(linea, r, lati), tubo(dentro, r - s, lati)


def arrugginito(ogg, nome, quota=0.7, seme=7):
    """Voce per `finito`: lamiera con macchie di ruggine, piu' o meno estese."""
    uv_cubica(ogg, 160)
    return ogg, nome, materiale(nome, (1, 1, 1), 0.3, 0.85, immagine=ruggine("t_" + nome, (0.31, 0.26, 0.22), (0.43, 0.25, 0.14), quota, seme))


def ovale(da, a, stretto=0.0, smusso=0.0, raggio=55.0):
    """Lastra con la sezione del corpo del silenziatore, tra due quote z."""
    k, h = QS["altezza_corpo"] / 2 - stretto, QS["larghezza_corpo"] / 2 - stretto
    r = raggio - stretto
    s = box(-k + r, -h + r, k - r, h - r).buffer(r, 12)
    return piastra(list(s.exterior.coords)[:-1], (CORPO.x, CORPO.y, da), (1, 0, 0), (0, 1, 0), a - da, smusso)


def sedi():
    """[(nome, id, posizione, base)]. base None = assi dell'auto."""
    zero = Vector((0, 0, 0))
    out = [(i, i, zero, None) for i in ("tubo_scarico_centrale", "silenziatore_post", "guarnizione_scarico", "paracalore_scarico", "staffa_catalizzatore", "paracalore_pianale")]
    out.append(("fascetta_scarico", "fascetta_scarico", CENTRO_FASCETTA, None))
    for k, v in enumerate(PRIGIONIERI):
        out.append((f"dado_scarico flangia {k}", "dado_scarico", FLANGIA + v + VERSO_SCARICO * DADO_FLANGIA, verso_y(-VERSO_SCARICO)))
    for k, s in enumerate((-1, 1)):
        out.append((f"dado_scarico fascetta {k}", "dado_scarico", CENTRO_FASCETTA + SU * s * RAGGIO_U + DX * FACCIA_SELLA, verso_y(-DX)))
    for k, v in enumerate(BORCHIE):
        out.append((f"vite_paracalore {k}", "vite_paracalore", MOTORE + P(U_BORCHIE, CATALIZZATORE.y, CATALIZZATORE.z) + v * TESTA_PARACALORE, verso_y(v)))
    for k, p in enumerate(VITI_STAFFA_BLOCCO):
        out.append((f"vite_staffa_scarico basamento {k}", "vite_staffa_scarico", MOTORE + p, verso_y(-DIETRO)))
    out.append(("vite_staffa_scarico tubo", "vite_staffa_scarico", MOTORE + VITE_STAFFA_TUBO, verso_y(DX)))
    for k, p in enumerate(VITI_SCUDO):      # nome proprio: non sono le viti del paracalore davanti
        out.append((f"scudo vite {k}", "vite_paracalore", p, verso_y(-SU)))
    for n, f, v in APPESI:
        c = centro_perno(f, v)
        out.append((f"gommino_scarico {n}", "gommino_scarico", c + SU * QM["interasse_fori"] / 2, None))
        out.append((f"gancio_scarico {n}", "gancio_scarico", c + SU * QM["interasse_fori"], None if v > 0 else (Vector((1, 0, 0)), -DX, -DIETRO)))
    return out


RAGGIO_U = QF["diametro"] / 2 + QF["diametro_filetto"] / 2 - 0.35     # asse delle gambe della fascetta
FACCIA_SELLA = 34.05                                        # dove appoggiano i dadi della fascetta
TESTA_PARACALORE = quote("paracalore_scarico")["raggio"] + quote("paracalore_scarico")["spessore"] + 0.05


def gas():
    """Strada dei gas a passi uguali, dalla flangia all'uscita: dentro il silenziatore vanno avanti, tornano e ripartono."""
    k = lambda xy, dz: Vector((*xy, CORPO.z + dz))  # noqa: E731
    p = [*LINEA_DAVANTI, *LINEA_DIETRO[1:], *[q for q in LINEA_ENTRATA if q.z > FINE_TUBO], k(CANNA_1, 285), k(CANNA_2, 285), k(CANNA_2, 40), k(CANNA_3, 40), *LINEA_USCITA[1:]]
    out, resto = [p[0]], 25.0
    for a, c in zip(p, p[1:]):
        n = (c - a).length
        while resto <= n:
            out.append(a.lerp(c, resto / n))
            resto += 25.0
        resto -= n
    return out


def moti():
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    return {"motore": r(MOTORE), "verso_flangia": r(VERSO_SCARICO), "flessibile": [FLESSIBILE, FINE_FLESSIBILE], "fine_tubo": FINE_TUBO,
            "appesi": {n: v for n, _, v in APPESI}, "gas": [r(p) for p in gas()]}


if __name__ == "__main__":
    voci = [{"nome": n, "id": i, "p": [round(c, 4) for c in p], **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m in sedi()]
    testo = '{\n"nota": "Scritto da blender/scarico.py: non modificare a mano. mm, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti())
    testo += ',\n"sedi": [\n  ' + ",\n  ".join(json.dumps(v) for v in voci) + "\n]\n}\n"
    (DATI.parent / "scarico.json").write_text(testo, encoding="utf-8")
    print("creato scarico.json:", len(voci), "pezzi")
