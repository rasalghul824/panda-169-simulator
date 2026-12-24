"""Paraurti: guscio da un arco ruota all'altro, presa d'aria, attacchi in alto, sotto e sui parafanghi. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, ARCO_R, AV, BAIA, FARETTO, INCASSO, QCF, QNB, QPT, VITI_CF, VITI_TG, Z_TARGA, ARCO_SU, DX, GIOCO, IND, M, PLASTICA_NERA, QB_, SPESSO, SU, TINTA, TRAVE, VITI_L, VITI_P, VITI_PA, VITI_PB, Vector, Z_UNIONE, altro_lato, asta, bugna, dado_saldato, fianco, filettato, finito, fondi, foro, genera, meno, guscio, pelle_paraurti, piastra, quote, scatola, striscia, z_paraurti  # noqa: E402

ID = "paraurti_ant"


def crea(variante="nuovo"):
    s = QB_["spessore"]
    corpo = pelle_paraurti()
    meno(corpo, [asta(A(ARCO_SU, *y, 0), A(ARCO_SU, *z, 0), ARCO_R, 160, 0.1) for y, z in (((0,), (200,)), ((altro_lato(200),), (altro_lato(0),)))])
    # Presa d'aria: tre feritoie.
    meno(corpo, [scatola(su, su + 24, M - 330, M + 330, -760, -640, 2) for su in (36, 70, 104)])
    # Striscia di carrozzeria tra griglia e faro, fino al cofano; dietro un cordone la irrigidisce.
    for lato in (False, True):
        g = striscia()
        if lato:
            g = [[Vector((p.x, altro_lato(p.y), p.z)) for p in c] for c in g[::-1]]
        fondi(corpo, guscio(g, s, (2, 12, AV)))
    # Il bordo alto gira attorno alla colonna tra radiatore e faro.
    meno(corpo, [scatola(338, 358, *sorted((M + v * 362, M + v * 456)), -606, -520, 0) for v in (1, -1)])
    # Aperture dei fendinebbia, con tre appoggi filettati dietro ognuna.
    d0, d1, u0, u1 = BAIA
    r = 14.0
    import math
    from elettrico import tondo
    sagoma = [(x + (d0 + d1) / 2, y + (u0 + u1) / 2) for x, y in tondo((d1 - d0) / 2, (u1 - u0) / 2, r, 5)]
    for v in (1, -1):
        meno(corpo, [piastra([(v * x, y) for x, y in sagoma][::v], (0, M, -740), DX, SU, 130, 0)])       # destra x alto = indietro
    for p, _ in VITI_CF:
        d, su = p.y - M, -p.x
        dietro = p.z + 0.6 + QCF["spessore"] + 0.1
        for y in (p.y, altro_lato(p.y)):
            fondi(corpo, asta(Vector((p.x, y, dietro)), Vector((p.x, y, dietro + 14)), 6.4, 24, 0.4))
            fuori = 1 if su > (u0 + u1) / 2 else -1
            bordo_ = u1 if fuori > 0 else u0
            fondi(corpo, scatola(min(su, bordo_ + fuori * 9), max(su, bordo_ + fuori * 9), y - 7, y + 7, dietro + 5, dietro + 14, 0.4))
            fondi(corpo, scatola(min(bordo_ + fuori * 2.5, bordo_ + fuori * 9), max(bordo_ + fuori * 2.5, bordo_ + fuori * 9), y - 7, y + 7, z_paraurti(d, bordo_ + fuori * 6) + 1.2, dietro + 13, 0.4))
    # Due borchie per la targa.
    for p, _ in VITI_TG:
        fondi(corpo, asta(Vector((p.x, p.y, Z_TARGA + 1.5)), Vector((p.x, p.y, Z_TARGA + 16)), 6.5, 24, 0.4))
    # Linguette sulla traversa, sotto la griglia.
    su0 = TRAVE[1] + GIOCO
    for p, _ in VITI_PA:
        fondi(corpo, scatola(su0, su0 + s, p.y - 14, p.y + 14, -650, -556, 0.3))
        fondi(corpo, scatola(su0 + 0.4, 422.5, p.y - 14.6, p.y + 14.6, -654.4, -648.0, 0.3))
    # Verso ogni parafango: una staffa col dado e tre bugne per il passaruota.
    z1 = Z_UNIONE - GIOCO
    piastre = [scatola(307, 346, 56, 98, z1 - 3, z1, 0.3), scatola(303, 309.6, 56.3, fianco(z1, 300) - 1.0, z1 - 12, z1 - 1.0, 0.3)]
    piastre += [bugna(v, 12.0, 58.0, fianco(v[0].z, 330) - 1.6 - 4e-5 * (-v[0].x - 330) ** 2) for v in VITI_L[:3]]
    di_la = lambda p: Vector((p.x, altro_lato(p.y), p.z))  # noqa: E731
    for o in piastre:
        c = o.copy()
        c.data = o.data.copy()
        _specchia(c)
        fondi(corpo, o)
        fondi(corpo, c)
    vuoti = []
    p = VITI_P[6][0]
    for q in (p, di_la(p)):
        fondi(corpo, dado_saldato(q, IND, "vite_carrozzeria_m6", SPESSO + 3 + 2 * GIOCO))
        vuoti.append(filettato(q, IND, "vite_carrozzeria_m6"))
    for q, v in VITI_L[:3]:
        vuoti += [filettato(q, v, "vite_autofilettante"), filettato(di_la(q), Vector((v.x, -v.y, v.z)), "vite_autofilettante")]
    vuoti += [filettato(Vector((p.x, y, p.z)), v, "vite_autofilettante") for p, v in VITI_CF for y in (p.y, altro_lato(p.y))]
    vuoti += [filettato(p, v, "vite_autofilettante") for p, v in VITI_TG]
    r = quote("vite_paraurti")["diametro_filetto"] / 2 + 0.87
    vuoti += [foro(q, v, r, 12) for q, v in VITI_PA + VITI_PB]
    meno(corpo, vuoti)
    if variante != "nuovo":                         # urto da parcheggio: crepa a zig zag dal bordo basso
        for k, (su, d) in enumerate(((-52, 380), (-30, 386), (-8, 378), (14, 387))):
            meno(corpo, [scatola(su, su + 24, M + d, M + d + 2.2 - 0.4 * k, -760, -652, 0), scatola(su + 21, su + 24, M + min(d, 380), M + 389, -760, -652, 0)])
    return finito(ID, [(corpo, "carrozzeria", TINTA)], 40)


def _specchia(o):
    from carrozzeria import Matrix, bmesh
    m = Matrix.Identity(4)
    m[2][2], m[2][3] = -1, 2 * M * 0.001             # Z di Blender = y dell'auto
    o.data.transform(m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    import bpy
    bpy.context.scene.collection.objects.link(o)


if __name__ == "__main__":
    genera(ID, crea)
