"""Bielletta della barra, a ruota sollevata. Assi del disco, zero nel centro della sferetta bassa. I due perni sono parti a se': stanno fermi coi loro vicini."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
import sospensione_ant as SO  # noqa: E402
from comune import chiudi, cilindro, fondi, materiale, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from mathutils import Vector  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402

ID = "bielletta_ant"
S = SO.POSTI["bielletta"]["sporge"]
PIASTRE = (4.0, 8.0)       # quanto sono grossi i due pezzi che i perni attraversano: ammortizzatore, barra
SPORGE = 20.0              # filetto oltre il pezzo, per il dado
RS = 8.5


def perno(q, piastra):
    r, p = q["diametro_filetto"] / 2, q["passo_filetto"]
    punta = S + piastra + SPORGE
    f = M.filetto(r, p, S + 0.8, punta - M.FASE + 0.2, punta - M.FASE)
    giu = int(math.degrees(math.acos(5.0 / RS)))
    o = tornito("perno", [(0, -RS), *[(RS * math.cos(math.radians(g)), RS * math.sin(math.radians(g))) for g in range(-80, giu, 8)], (5.0, math.sqrt(RS * RS - 25)), (5.0, S - 5), (10.5, S - 3.2), (10.5, S - 0.02), (r - 0.62 * p, S - 0.02), *f[1:], (r - 1.1, punta), (0, punta)], 48)
    e = q["chiave_esagonale"] / math.sqrt(3)
    sottrai(o, tornito("brugola", [(0, punta - 6), (e, punta - 6), (e, punta + 3), (0, punta + 3)], 6))
    return o


def testa(q):
    """Tazza che chiude la sferetta, Z = verso il pezzo."""
    rt = q["diametro_testa"] / 2
    o = tornito("tazza", [(0, -11.5), (rt - 3, -11.5), (rt, -8.5), (rt, 5.2), (rt - 1, 6.2), (0, 6.2)], 56)
    sottrai(o, tornito("sede", [(0, -RS - 0.2), *[((RS + 0.2) * math.cos(math.radians(g)), (RS + 0.2) * math.sin(math.radians(g))) for g in range(-80, 90, 10)], (0, RS + 0.2)], 48))
    sottrai(o, tornito("bocca", [(0, 5.0), (7.2, 5.0), (9.5, 9), (0, 9)], 48))
    return o


def cuffia(q, rotta, giro):
    o = tornito("cuffia", [(10.6, 6.25), (12.8, 6.25), (14.6, 9.0), (13.4, 11.5), (9.0, 14.6), (7.0, 14.8), (5.05, 14.8), (5.05, 13.2), (8.0, 12.6), (11.8, 10.2), (12.6, 9.0), (11.6, 7.7), (10.6, 7.7)], 56)
    if rotta:
        from comune import estruso
        from mathutils import Matrix
        u = estruso("strappo", [(3, 0.8), (7, 2.2), (10, 1.6), (13, 3.4), (18, 2.6), (18, -2.2), (13, -2.8), (9, -1.4), (6, -2.0), (3, -0.8)], 4, 20)
        u.data.transform(Matrix.Rotation(math.radians(giro), 4, "Z"))
        sottrai(o, u)
    return o


def crea(variante="nuova"):
    q = M.quote(ID)
    basso, alto = (Vector(v) for v in SO.bielletta())
    su = alto - basso
    versi = {"alto": (SO.RUOTA, su, PIASTRE[0]), "basso": ((0, 0, -1), Vector((0, 0, 0)), PIASTRE[1])}
    nuova = variante == "nuova"
    asta = cilindro(su.normalized() * 6, su - su.normalized() * 6, q["diametro_asta"] / 2, 32, 0.3)
    for v, dove, _ in versi.values():
        fondi(asta, SO.lungo_verso(tornito("tappo", [(0, -10.5), (11.5, -10.5), (11.5, 3), (0, 3)], 56), dove, v))
    for v, dove, _ in versi.values():
        sottrai(asta, SO.lungo_verso(tornito("vuoto", [(0, -11.0), (11.8, -11.0), (12.4, -8), (12.4, 6), (0, 6)], 56), dove, v))
        fondi(asta, SO.lungo_verso(testa(q), dove, v))
    vesti(asta, materiale("vernice", (0.02, 0.02, 0.02) if nuova else (0.10, 0.08, 0.06), 0.0, 0.4))
    parti = [asta]
    for n, (v, dove, piastra) in versi.items():
        p = SO.lungo_verso(perno(q, piastra), dove, v)
        vesti(p, materiale("perno_" + n, (0.75, 0.73, 0.65) if nuova else (0.45, 0.36, 0.26), 1.0, 0.35))
        c = SO.lungo_verso(cuffia(q, not nuova and n == "alto", 200), dove, v)
        vesti(c, materiale("cuffia_alta" if n == "alto" else "cuffia_bassa", (0.02, 0.02, 0.02) if nuova else (0.07, 0.06, 0.055), 0.0, 0.7))
        parti += [p, c]
    for o in parti:
        chiudi(o)
    ogg = unisci(parti, ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
