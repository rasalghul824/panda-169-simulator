"""Ammortizzatore anteriore destro, senza molla, stelo tutto fuori. Sistema della gamba: Z = stelo, z=0 = estremita' bassa, +X = lato ruota, +Y = avanti."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import minuteria as M  # noqa: E402
from comune import chiudi, cilindro, estruso, fondi, materiale, rifinisci, sottrai, tornito, unisci, vesti  # noqa: E402
from mathutils import Matrix  # noqa: E402
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

ID = "ammortizzatore_ant"
CRESTA = 4.0       # prima cresta del filetto, sopra lo spallamento
RIENTRO = 23.95    # quanto stelo resta visibile dentro il cappello


def corpo_saldato(q):
    """Tubo, gradino, piattello, collo e attacco della bielletta: un solo pezzo verniciato."""
    rm, r, zp, cima = q["diametro_morsetto"] / 2, q["diametro_corpo"] / 2, q["distanza_piattello"], q["lunghezza_corpo"]
    zg = q["quota_gradino"]
    ogg = tornito("tubo", [(0, 3), (12, 3), (15, 0.4), (rm - 2.5, 0), (rm, 2.5), (rm, zg), (rm + 2.6, zg + 0.3), (rm + 2.6, zg + 5), (r, zg + 8), (r, cima - 24), (0, cima - 24)], 96)
    # piattello della molla: piano, cono di centraggio, collo saldato al tubo
    rp, rc = q["diametro_piattello"] / 2, q["diametro_centraggio"] / 2
    s = 2.6
    sopra = [(r - 1, zp + 34), (r + 2.2, zp + 32), (r + 5, zp + 22), (rc - 9, zp + 9), (rc, zp), (rp - 5, zp), (rp - 1.5, zp + 5), (rp, zp + 5)]
    sotto = [(rp, zp + 2), (rp - 3.4, zp - s), (rc - 2, zp - s), (rc - 12, zp + 5), (r + 2.4, zp + 18), (r - 1, zp + 20)]
    fondi(ogg, tornito("piattello", sopra + sotto, 128))
    # nervature sotto il piattello
    for g in (35, 145, 215, 325):
        n = M.fascia(box(r - 2, zp - 18, rc + 14, zp - 1).difference(box(r + 14, zp - 40, rc + 40, zp - 8)).convex_hull, "y", -1.5, 1.5, 0.3)
        n.data.transform(Matrix.Rotation(math.radians(g), 4, "Z"))
        fondi(ogg, n)
    # fermo della molla: un dado di lamiera sul piano
    rf = q["diametro_centraggio"] / 2 + 8
    fondi(ogg, estruso("fermo", [(-2.4, rf - 5), (2.4, rf - 5), (2.4, rf + 6), (-2.4, rf + 6)], zp - 1, zp + 9, 0.6))
    # attacco della bielletta: piastra dietro il tubo, di piatto verso la ruota
    zb, yb = q["quota_attacco_barra"], -q["distanza_attacco_barra"]
    sagoma = unary_union([box(yb - 13, zb - 19, -r + 6, zb + 19), box(-r - 2, zb - 24, -r + 8, zb + 24)]).buffer(-3).buffer(3)
    fondi(ogg, M.fascia(sagoma, "x", -2.0, 2.0, 0.4))
    for x in (-1, 1):  # i due cordoni di saldatura
        fondi(ogg, cilindro((x * 3.0, -r + 0.6, zb - 21), (x * 3.0, -r + 0.6, zb + 21), 2.4, 16, 0.8))
    sottrai(ogg, cilindro((-20, yb, zb), (20, yb, zb), q["diametro_foro_barra"] / 2, 40, 0.1))
    return ogg


def crea(variante="nuovo"):
    q = M.quote(ID)
    rs, cima, spalla = q["diametro_stelo"] / 2, q["lunghezza_corpo"], q["lunghezza_estesa"] - q["lunghezza_filetto"]
    corpo = corpo_saldato(q)
    r = q["diametro_corpo"] / 2
    cappello = tornito("cappello", [(rs + 0.15, cima - 5), (rs + 0.15, cima - 1), (rs + 2, cima), (r + 0.5, cima), (r + 2.6, cima - 2), (r + 2.6, cima - 22), (r + 1.4, cima - 23.9), (rs + 4, cima - 23.9), (rs + 4, cima - 5)], 96)
    rf, p, punta = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza_estesa"]
    f = M.filetto(rf, p, 1.6, q["lunghezza_filetto"] - 1.2, CRESTA)
    stelo = tornito("stelo", [(0, cima - RIENTRO), (rs, cima - RIENTRO), (rs, spalla - 0.6), (rs - 0.6, spalla), (rf - 0.05, spalla), (rf - 0.05, spalla + 0.6),
                              *[(a, spalla + b) for a, b in f], (rf - 1.4, punta), (0, punta)], 64)
    e = q["chiave_esagonale"] / math.sqrt(3)
    sottrai(stelo, tornito("brugola", [(0, punta - 8), (e, punta - 8), (e, punta + 3), (0, punta + 3)], 6))
    nuovo = variante == "nuovo"
    vesti(corpo, materiale("vernice", (0.018, 0.018, 0.02) if nuovo else (0.1, 0.09, 0.08), 0.0, 0.32))
    vesti(cappello, materiale("cappello", (0.02, 0.02, 0.022), 0.0, 0.4))
    vesti(stelo, materiale("cromo", (0.78, 0.78, 0.80) if nuovo else (0.42, 0.34, 0.22), 1.0, 0.08))
    for o in (corpo, cappello, stelo):
        chiudi(o)
    ogg = unisci([corpo, cappello, stelo], ID)
    rifinisci(ogg, 35)
    return ogg


if __name__ == "__main__":
    M.genera(ID, crea)
