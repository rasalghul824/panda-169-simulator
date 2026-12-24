"""Raffreddamento: radiatore, elettroventola, manicotti, vaschetta. Coordinate dell'auto, come blender/auto.py: x = basso, y = verso la ruota destra, z = indietro.

I manicotti hanno lunghezza fissa: il percorso si gonfia finche' misura il dovuto. Alle estremita' la gomma calza sui bocchettoni e si allarga.
`python3 blender/raffreddamento.py` scrive game/dati/raffreddamento.json: posizioni e linee d'asse, lette da tests/raffreddamento.py e game/script/raffreddamento.gd.
"""
import json
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from motore import ACCIAIO_SCURO, AV, BOCCA_CALDA, BOCCA_CALDA_LUNGA, BOCCA_CALDA_VERSO, DX, FASE, GETTO, GIU, IND, INGRESSO_POMPA, MM, P as MO_P, SU, SX, VITE_TUBO_ACQUA, cil, dipingi, femmina, fondi, giro, meno, pezzo, posa, scatola, somma, sottrai, verso_y  # noqa: E402,F401
from auto import BORDINO, GOMMA, PLASTICA, asta, b, blocco, bocchettone, finito, lunghezza, morbida, piastra, punto, tubo  # noqa: E402,F401
from comune import DATI, chiudi, tornito, vesti  # noqa: E402,F401
from minuteria import ZINCO, esagono, filetto, genera, quote  # noqa: E402,F401
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import LineString, Point, box  # noqa: E402,F401
from shapely.ops import unary_union  # noqa: E402,F401

MOTORE = punto("motore")
QR, QV, QS, QI, QT, QW, QP, QF = (quote(i) for i in ("radiatore", "elettroventola", "manicotto_superiore", "manicotto_inferiore", "tubo_acqua", "vaschetta_acqua", "tubo_vaschetta", "tubo_sfiato"))
D_TERMOSTATO = quote("termostato")["diametro_bocchettone"]
PLASTICA_NERA = ((0.035, 0.035, 0.038), 0.0, 0.55)
FERRO = ((0.33, 0.33, 0.34), 0.9, 0.45)
RUGGINE = ((0.27, 0.13, 0.06), 0.4, 0.9)


def A(su, y, z):
    """Punto da altezza sopra il centro ruota, posizione di lato, quota all'indietro."""
    return Vector((-su, y, z))


# --- Radiatore e ventola ----------------------------------------------------------------------------------------------
# Spostato verso destra: a sinistra, davanti al cambio, resta il posto per il manicotto alto e la vaschetta.
MASSA = A(150.0, -625.0, -526.5)                    # centro della massa radiante
MEZZA_L, MEZZA_H, MEZZO_S = QR["larghezza_massa"] / 2, QR["altezza_massa"] / 2, QR["spessore_massa"] / 2
LARGA, FONDA = QR["larghezza_vaschette"], QR["profondita_vaschette"]
Y_SX, Y_DX = MASSA.y - MEZZA_L - LARGA / 2, MASSA.y + MEZZA_L + LARGA / 2      # mezzeria delle due vaschette laterali
DIETRO_VASCHETTE = MASSA.z + FONDA / 2
PORTA = QR["sporgenza_bocchettone"]
ALTO, BASSO = MEZZA_H + 4.0, -MEZZA_H - 4.0         # fine delle vaschette, dal centro massa
ENTRATA = A(150.0 + MEZZA_H - 26.0, Y_SX, DIETRO_VASCHETTE)       # in alto a sinistra
USCITA = A(150.0 - MEZZA_H + 26.0, Y_DX, DIETRO_VASCHETTE)        # in basso a destra
PRESA_VASCHETTA = A(40.0, Y_SX - LARGA / 2, MASSA.z)
PRESA_SFIATO = A(150.0 + MEZZA_H - 14.0, Y_SX - LARGA / 2, MASSA.z)
SPURGO = A(150.0 + ALTO + 6.0, Y_SX + 11.0, MASSA.z - 6.0)        # faccia d'appoggio della vite
PIOLI = [(A(150.0 + ALTO, y, MASSA.z), SU) for y in (Y_SX - 11.0, Y_DX)] + [(A(150.0 + BASSO, y, MASSA.z), GIU) for y in (Y_SX, Y_DX)]
VENTOLA = A(150.0, -714.0, 0)                       # asse della ventola
R_VENTOLA = QV["diametro_ventola"] / 2
Z_TELAIO = DIETRO_VASCHETTE + 6.0                   # il telaio appoggia sulle borchie delle vaschette
VITI_VENTOLA = [A(150.0 + u, y, Z_TELAIO + 3.0) for u in (-95.0, 100.0) for y in (Y_SX + 12.0, Y_DX - 12.0)]    # sotto-testa


# --- Vaschetta --------------------------------------------------------------------------------------------------------
VASCHETTA = A(0, -1045.0, -330.0)
SU_FONDO = 335.0                                    # fondo del corpo
CORPO_Y, CORPO_Z, RAGGIO_V = 71.0, 56.0, 22.0       # semilati del corpo
SPORGE_SOTTO = 28.0


def sagoma_vaschetta(dentro=0.0):
    """(y, z) attorno al centro della vaschetta."""
    r = RAGGIO_V
    return box(-CORPO_Y + r, -CORPO_Z + r, CORPO_Y - r, CORPO_Z - r).buffer(r, 12).buffer(-dentro, 12)


AREA_V = sagoma_vaschetta(QW["spessore"]).area
DENTRO_V = QW["capacita"] * 1e6 / AREA_V            # altezza utile che da' la capacita' di catalogo
SU_TETTO = SU_FONDO + DENTRO_V + 2 * QW["spessore"]
SU_COLLO = SU_FONDO - SPORGE_SOTTO + QW["altezza"]  # bordo del collo
COLLO = A(SU_COLLO, VASCHETTA.y + 25.0, VASCHETTA.z)
SOTTO_V = A(SU_FONDO, VASCHETTA.y - 20.0, VASCHETTA.z)
PORTA_SFIATO = A(SU_TETTO - 12.0, VASCHETTA.y - 30.0, VASCHETTA.z - CORPO_Z)
DILATAZIONE = 5e-4                  # per grado: acqua e antigelo a meta', media tra 20 e 100 gradi
LIVELLI = {"min": SU_FONDO + QW["spessore"] + DENTRO_V * 0.32, "max": SU_FONDO + QW["spessore"] + DENTRO_V * 0.62}


# --- Manicotti --------------------------------------------------------------------------------------------------------
CALZA = 28.0                        # quanto il manicotto entra sul bocchettone
CENTRO_FASCETTA = 11.0              # dal bordo del manicotto
ARIA = 0.1                          # per lato, tra gomma e bocchettone: nella realta' la gomma stringe


def dal_motore(p):
    return Vector(p) + MOTORE


# Tubo rigido: esce dal basamento verso il cambio, accanto alla pompa. Un ramo grosso va al manicotto inferiore; il ramo sottile attraversa il fronte
# del basamento dietro il collettore di scarico e finisce davanti alla campana, dove calza il ritorno del riscaldamento. Forma da foto.
INNESTO = dal_motore(INGRESSO_POMPA)
VITE_TUBO = dal_motore(VITE_TUBO_ACQUA) + AV * 2.05
DRITTO = 58.0                       # tratto grosso in asse con l'innesto, poi si stringe
INCROCIO = INNESTO + SX * 30.0      # da qui parte il ramo del radiatore
FINE_TUBO = dal_motore(MO_P(6.0, 106.0, -250.0))
VERSO_TUBO = (GIU * 80.0 + SX * 40.0).normalized()
RAGGIO_TUBO = 36.0
D_RITORNO, RITORNO_LUNGO = QT["diametro_ritorno"], 34.0
RITORNO = dal_motore(MO_P(66.0, INGRESSO_POMPA.y - QT["larghezza"], -140.0))       # base del bocchettone: davanti all'astina e alla campana


def ramo_grosso():
    return morbida([INCROCIO, INCROCIO + AV * 62.0, FINE_TUBO - VERSO_TUBO * 92.0, FINE_TUBO], RAGGIO_TUBO, 3.0)


def ramo_sottile():
    a = INNESTO + SX * DRITTO
    return morbida([a, a + SX * 106.0, RITORNO + DX * 82.0, RITORNO], 40.0, 3.0)


def tubo_rigido():
    """Strada dell'acqua del radiatore: dall'innesto al manicotto inferiore."""
    return morbida([INNESTO + DX * 14.0, INCROCIO, INCROCIO + AV * 62.0, FINE_TUBO - VERSO_TUBO * 92.0, FINE_TUBO], 20.0, 3.0)


VERSO_CALDO = Vector(BOCCA_CALDA_VERSO)
# nome: (base e verso del primo bocchettone, sua lunghezza, diametro), (idem il secondo)
_LINEE = {
    "manicotto_superiore": ((dal_motore(BOCCA_CALDA), VERSO_CALDO, BOCCA_CALDA_LUNGA, D_TERMOSTATO), (ENTRATA, IND, PORTA, QR["diametro_bocchettone"])),
    "manicotto_inferiore": ((FINE_TUBO - VERSO_TUBO * 40, VERSO_TUBO, 40.0, QT["diametro"]), (USCITA, IND, PORTA, QR["diametro_bocchettone"])),
    "tubo_vaschetta": ((SOTTO_V, GIU, SPORGE_SOTTO, QW["diametro_bocchettone"]), (PRESA_VASCHETTA, SX, 34.0, QW["diametro_bocchettone"])),
    "tubo_sfiato": ((PORTA_SFIATO, AV, 24.0, QF["diametro_interno"]), (PRESA_SFIATO, SX, 22.0, QF["diametro_interno"])),
}
CALZE = {"tubo_vaschetta": 22.0, "tubo_sfiato": 14.0}


def capi(nome):
    """[(centro del bordo, verso in cui va il manicotto, diametro del bocchettone)] alle due estremita'."""
    h = CALZE.get(nome, CALZA)
    return [(Vector(p) + Vector(v) * (n - h), Vector(v), d) for p, v, n, d in _LINEE[nome]]


def _hermite(a, u, b_, v, k, passo=3.0):
    """Curva dolce da a (verso u) a b_ (arrivando contro v), tangenti lunghe k."""
    n = max(24, int((b_ - a).length * 1.6 / passo))
    out = []
    for i in range(n + 1):
        t = i / n
        c0, c1, c2, c3 = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append(a * c0 + (a + u * k) * c1 + (b_ + v * k) * c2 + b_ * c3)
    return out


def linea(nome):
    """Linea d'asse dal primo al secondo capo, lunga quanto dice la scheda (lo sfiato: quanto serve)."""
    (a, u, _), (c, v, _) = capi(nome)
    h = CALZE.get(nome, CALZA) + 3.0
    lunga = quote(nome).get("lunghezza")
    fai = lambda k: [a + u * h * i / 6 for i in range(6)] + _hermite(a + u * h, u, c + v * h, v, k) + [c + v * h * i / 6 for i in range(5, -1, -1)]  # noqa: E731
    if not lunga:
        return fai(60.0)
    lo, hi = 5.0, 600.0
    assert lunghezza(fai(lo)) < lunga, (nome, "troppo corto", lunghezza(fai(lo)))
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if lunghezza(fai(m)) < lunga else (lo, m)
    return fai(m)


def punti_a(l, distanze):
    """Punti di una spezzata alle distanze date dall'inizio."""
    out, s, i = [], 0.0, 0
    for d in distanze:
        while i < len(l) - 2 and s + (l[i + 1] - l[i]).length < d:
            s += (l[i + 1] - l[i]).length
            i += 1
        t = (l[i + 1] - l[i]).length
        out.append(l[i].lerp(l[i + 1], (d - s) / t))
    return out


def condotto(l, stazioni, lati=48):
    """Tubo vivo lungo la linea l: stazioni = [(distanza, raggio dentro, raggio fuori)]. Un solido chiuso, senza booleane."""
    p, bm, x, giri = punti_a(l, [s[0] for s in stazioni]), bmesh.new(), None, []
    n = len(p)
    for i, (_, r0, r1) in enumerate(stazioni):
        t = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized()
        x = t.orthogonal().normalized() if x is None else (x - t * x.dot(t)).normalized()
        y = t.cross(x)
        giri.append([[bm.verts.new(b(p[i] + (x * math.cos(a) + y * math.sin(a)) * r) * MM) for a in (2 * math.pi * k / lati for k in range(lati))] for r in (r0, r1)])
    for k in range(lati):
        j = (k + 1) % lati
        for u, v in zip(giri, giri[1:]):
            for w in (0, 1):
                bm.faces.new((u[w][k], u[w][j], v[w][j], v[w][k]))
        for g in (giri[0], giri[-1]):
            bm.faces.new((g[0][k], g[0][j], g[1][j], g[1][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("condotto")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("condotto", mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def _calzato(t, d, h):
    """Raggio interno del manicotto a t mm dal suo bordo, finche' sta sul bocchettone lungo oltre h."""
    r = d / 2 + ARIA
    return r + BORDINO if h - 8.2 <= t <= h - 3.8 else r


def manicotto(nome, liberi, spessore, gonfio=0.0):
    """Gomma calzata ai due capi. liberi = diametri interni a riposo, vicino al primo e al secondo capo."""
    l, h = linea(nome), CALZE.get(nome, CALZA)
    tot = lunghezza(l)
    (_, _, d0), (_, _, d1) = capi(nome)
    passi = [0, h - 9.4, h - 8.2, h - 3.8, h - 2.0, h + 3.0]
    ds = passi + [h + 14 + k * 5.0 for k in range(int((tot - 2 * h - 28) / 5.0) + 1)]
    ds += [tot - t for t in reversed(passi)]
    out = []
    for s in ds:
        if s <= h + 3:
            r = _calzato(s, d0, h)
        elif s >= tot - h - 3:
            r = _calzato(tot - s, d1, h)
        else:
            r = (liberi[0] + (liberi[1] - liberi[0]) * (s - h) / (tot - 2 * h)) / 2
        g = gonfio * math.exp(-((s - (tot - h - 34)) / 14) ** 2)
        out.append((s, r + g * 0.8, r + spessore + g))
    return condotto(l, out)


def fascette():
    """[(nome, id, centro, asse)]"""
    out = []
    for m, a, c in (("manicotto_superiore", "media", "grande"), ("manicotto_inferiore", "media", "grande"), ("tubo_vaschetta", "piccola", "piccola")):
        for k, (q, (p, v, _)) in enumerate(zip((a, c), capi(m))):
            out.append((f"fascetta_{q} {m} {k}", "fascetta_" + q, p + v * (CENTRO_FASCETTA if q != "piccola" else 7.0), v))
    return out


def fascetta(id_):
    """Fascetta a vite: nastro, blocchetto e vite di traverso. Asse del foro lungo Z."""
    q = quote(id_)
    r, m = q["diametro"] / 2 + 0.03, q["larghezza"] / 2
    nastro = tornito("nastro", [(r, -m), (r + 0.8, -m), (r + 0.8, m), (r, m)], 64)
    from comune import cilindro, estruso
    corpo = estruso("blocchetto", [(-6, r + 0.4), (6, r + 0.4), (6, r + 6.6), (-6, r + 6.6)], -m - 1, m + 1, 0.8)
    fondi(nastro, corpo)
    fondi(nastro, cilindro((-9, r + 4.6, 0), (12, r + 4.6, 0), 2.6, 24, 0.4))
    testa = esagono(7, 0, 5)
    from mathutils import Quaternion
    fondi(nastro, posa(testa, (11, r + 4.6, 0), Quaternion((0, 1, 0), math.pi / 2)))
    return nastro


def sedi():
    """[(nome, id, posizione, base)]. base None = gia' in sede."""
    out = [(i, i, Vector((0, 0, 0)), None) for i in ("radiatore", "elettroventola", "manicotto_superiore", "manicotto_inferiore", "tubo_acqua", "vaschetta_acqua", "tubo_vaschetta", "tubo_sfiato")]
    out += [(n, i, p, verso_y(v, SU if abs(v.dot(SU)) < 0.95 else IND)) for n, i, p, v in fascette()]
    out += [(f"vite_ventola {k}", "vite_ventola", p, verso_y(IND)) for k, p in enumerate(VITI_VENTOLA)]
    out += [("vite_tubo_acqua", "vite_tubo_acqua", VITE_TUBO, verso_y(AV)), ("vite_spurgo_radiatore", "vite_spurgo_radiatore", SPURGO, verso_y(SU)), ("tappo_vaschetta", "tappo_vaschetta", COLLO, verso_y(SU))]
    h = quote("gommino_radiatore")["altezza"] / 2
    out += [(f"gommino_radiatore {k}", "gommino_radiatore", p + v * (h + 0.3), verso_y(v)) for k, (p, v) in enumerate(PIOLI)]
    return out


def moti():
    r = lambda x: round(x, 4)  # noqa: E731
    return {"ventola": [r(c) for c in A(150.0, VENTOLA.y, MASSA.z)], "fondo_liquido": r(SU_FONDO + QW["spessore"]), "alto_liquido": r(DENTRO_V), "area_vaschetta": r(AREA_V), "livelli": {k: r(v) for k, v in LIVELLI.items()},
            "soglie": {"apre": quote("termostato")["temperatura"], "aperto": quote("termostato")["tutto_aperto"], "ventola": QV["accensione"], "ventola_forte": QV["seconda_velocita"], "ventola_ferma": QV["spegnimento"]},
            "litri": QR["liquido_impianto"], "dilatazione": DILATAZIONE}


if __name__ == "__main__":
    voci = [{"nome": n, "id": i, "p": [round(c, 4) for c in p], **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]})} for n, i, p, m in sedi()]
    massa = [A(150 + u, y, MASSA.z) for u, y in ((MEZZA_H - 26, Y_SX), (MEZZA_H - 26, Y_SX + 30), (0, MASSA.y), (-MEZZA_H + 26, Y_DX - 30), (-MEZZA_H + 26, Y_DX))]
    linee = {"calda": linea("manicotto_superiore"), "radiatore": massa, "fredda": linea("manicotto_inferiore")[::-1] + tubo_rigido()[::-1]}
    linee = {k: [[round(c, 2) for c in p] for p in v] for k, v in linee.items()}
    testo = '{\n"nota": "Scritto da blender/raffreddamento.py: non modificare a mano. mm, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti(), indent=1)
    testo += ',\n"sedi": [\n  ' + ",\n  ".join(json.dumps(v) for v in voci) + '\n],\n"linee": {\n  ' + ",\n  ".join(f'"{k}": {json.dumps(v)}' for k, v in linee.items()) + "\n}\n}\n"
    (DATI.parent / "raffreddamento.json").write_text(testo, encoding="utf-8")
    print("creato raffreddamento.json:", len(voci), "pezzi")
    for n in _LINEE:
        l = linea(n)
        curva = max((q - p).normalized().angle((s - q).normalized(), 0) / ((s - p).length / 2) for p, q, s in zip(l, l[1:], l[2:]))
        print(f"  {n}: {lunghezza(l):.1f} mm, curva piu' stretta {1 / max(curva, 1e-6):.0f} mm")
