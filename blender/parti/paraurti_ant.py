"""Paraurti: guscio da un arco ruota all'altro, presa d'aria, attacchi in alto, sotto e sui parafanghi. In sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from carrozzeria import A, ARCO_R, ARCO_SU, DX, GIOCO, IND, M, PLASTICA_NERA, QB_, SPESSO, SU, TINTA, TRAVE, VITI_L, VITI_P, VITI_PA, VITI_PB, Vector, Z_UNIONE, altro_lato, asta, bugna, dado_saldato, fianco, filettato, finito, fondi, foro, genera, meno, pelle_paraurti, quote, scatola  # noqa: E402

ID = "paraurti_ant"


def crea(variante="nuovo"):
    s = QB_["spessore"]
    corpo = pelle_paraurti()
    meno(corpo, [asta(A(ARCO_SU, *y, 0), A(ARCO_SU, *z, 0), ARCO_R, 160, 0.1) for y, z in (((0,), (200,)), ((altro_lato(200),), (altro_lato(0),)))])
    # Presa d'aria: tre feritoie.
    meno(corpo, [scatola(su, su + 24, M - 330, M + 330, -760, -640, 2) for su in (36, 70, 104)])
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
