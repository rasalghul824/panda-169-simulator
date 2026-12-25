"""Traversa della plancia: tubo da montante a montante con le staffe di piantone, riscaldatore, body computer e rivestimento. In sede. Sagoma ipotizzata."""
import math
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from plancia import A, ATTACCHI, DADI_PIANTONE, DX, FLANGIA, GIOCO, IND, L_FORI, LATO, M, M1, PIANTONE, R_TUBO, SOPRA, SPORGE_PRIGIONIERO, SU, SU_ATTACCHI, S_ALTO, S_FLANGIA, S_PIEDE, S_PL, S_STAFFA, SX, TRAVERSA, TUBO, VITE_FIANCO, VITI_BODY, VITI_CIELO, VITI_MONTANTE, VITI_PIANTONE, VITI_RISCALDATORE, Y_BRACCI, Y_FIANCO, Y_FLANGIA, Y_MONTANTINI, Z_ORECCHIE, _l, asta, dado_saldato, filettato, finito, fondi, foro, genera, giro, meno, piastra, profilo, quote, scatola, specchio, sul_piantone  # noqa: E402
from minuteria import gambo  # noqa: E402

ID = "traversa_plancia"
BRACCIO = [(632.0, 612.0), (512.0, 614.0), (490.0, 627.0), (428.0, 734.0), (436.0, 742.0), (456.0, 758.0), (482.0, 690.0), (514.0, 639.0), (632.0, 636.0)]     # z, su: scende, passa tra il motore del piantone e il condotto della bocchetta, poi segue il piede


def crea(variante="buona"):
    q = quote(ID)
    su, z = TUBO
    y1 = Y_FLANGIA
    y0 = specchio(A(0, y1, 0)).y
    o = asta(A(su, y0 - 1, z), A(su, y1 + 1, z), R_TUBO, 64, 0.1)
    fondi(o, scatola(*FLANGIA[:2], y1, y1 + S_FLANGIA, *FLANGIA[2:], 0.5))
    fondi(o, scatola(*FLANGIA[:2], y0 - S_FLANGIA, y0, *FLANGIA[2:], 0.5))
    fori, filetti = [], []
    for p in VITI_MONTANTE:
        fori += [foro(p, DX, 4.5, 8), foro(specchio(p), DX, 4.5, 8)]
    # Piantone: due bracci e quattro piedi. Il piede sta sopra l'ala della staffa.
    for l, y in zip((-1, 1), Y_BRACCI):
        piede = [sul_piantone(u, l * (_l + 1.0), S_ALTO + s) for u, s in ((34, 13.0), (34, 2.0), (-34, 2.0))]
        fondi(o, profilo(BRACCIO + [(p.z, -p.x) for p in piede], y - 1.5, y + 1.5))
        c = sul_piantone(0, l * (_l - 9.0), S_ALTO + GIOCO + (S_PIEDE if PIANTONE.cross(LATO).dot(SOPRA) < 0 else 0))
        fondi(o, piastra([(-34, -12.0), (34, -12.0), (34, 12.0), (-34, 12.0)], c, PIANTONE, LATO, S_PIEDE, 0.4))
    stretto = 5.0 + 2 * GIOCO + S_PIEDE
    qv = quote("dado_piantone")
    for p in VITI_PIANTONE:
        fondi(o, dado_saldato(p, -SOPRA, "vite_traversa_plancia", stretto))
        filetti.append(filettato(p, -SOPRA, "vite_traversa_plancia"))
    for p in DADI_PIANTONE:
        fondi(o, giro([*gambo(qv["diametro_filetto"] / 2, qv["passo_filetto"], SPORGE_PRIGIONIERO), (3.9, 0.6), (3.9, 7.0), (0, 7.0), (0, -SPORGE_PRIGIONIERO)], p, SOPRA, 48))
    # Riscaldatore: due staffe a L sotto il tubo.
    for (y, zz), p in zip(ATTACCHI, VITI_RISCALDATORE):
        a = SU_ATTACCHI + GIOCO
        fondi(o, scatola(a, a + S_STAFFA, y - 12, y + 12, 432.0, zz + 9, 0.3))
        fondi(o, scatola(a + 0.3, su - R_TUBO + 6, y - 12, y + 12, 432.2, 435.0, 0.3))
        fori.append(foro(p, SU, 2.8, 8))
    # Body computer: una bandella che scende, un braccio sopra la cassa e due orecchie.
    zf, sb = VITI_BODY[0].z - GIOCO * 2 - 4.0, -VITI_BODY[0].x
    ya, yb = sorted(p.y for p in VITI_BODY)
    fondi(o, scatola(sb + 20, sb + 37.6, ya - 6.6, yb + 6.6, zf - S_STAFFA, zf, 0.3))
    fondi(o, scatola(sb + 22, su + 8, yb - 14, yb + 6.4, zf - S_STAFFA, zf, 0.3))
    fondi(o, scatola(su + 5.4, su + 7.9, yb - 13.8, yb + 6.2, zf - S_STAFFA + 0.3, z, 0.3))
    for p in VITI_BODY:
        fondi(o, scatola(-p.x - 12, -p.x + 38, p.y - 6.8, p.y + 6.8, zf - S_STAFFA, zf, 0.3))
        fondi(o, dado_saldato(p, IND, "vite_plancia", 4.0 + 2 * GIOCO + S_STAFFA))
        filetti.append(filettato(p, IND, "vite_plancia"))
    # Rivestimento: due mensole che corrono ai lati della radio e un'orecchia per fianco.
    for p, ym in zip(VITI_CIELO, Y_MONTANTINI):
        a = Z_ORECCHIE - S_PL - GIOCO
        fondi(o, scatola(su - 1.5, su + 1.5, ym - 8, ym + 8, z + 15, a, 0.3))
        v = math.copysign(1.0, ym - M)
        fondi(o, scatola(su - 1.4, su + 48.0, *sorted((ym + v * 7.8, M + v * 106.0)), a - S_STAFFA, a - 0.1, 0.3))
        fondi(o, scatola(su + 15.0, su + 47.8, *sorted((M + v * 108.0, p.y - v * 9.0)), a - S_STAFFA + 0.05, a - 0.15, 0.2))     # sopra la radio
        fondi(o, dado_saldato(p, IND, "vite_plancia", S_PL + 2 * GIOCO + S_STAFFA))
        filetti.append(filettato(p, IND, "vite_plancia"))
    for p, v in ((VITE_FIANCO, 1), (specchio(VITE_FIANCO), -1)):
        faccia = p.y - v * (2 * GIOCO + S_PL)
        fondi(o, scatola(su - 8, su + 26, *sorted((faccia, faccia - v * S_STAFFA)), z + 8, p.z + 11, 0.3))
        d = DX if v > 0 else SX
        fondi(o, dado_saldato(p, d, "vite_plancia", S_PL + 2 * GIOCO + S_STAFFA))
        filetti.append(filettato(p, d, "vite_plancia"))
    # Il tubo e' vuoto da una flangia all'altra.
    meno(o, fori + filetti + [asta(A(su, y0 - 20, z), A(su, y1 + 20, z), R_TUBO - q["spessore"], 48, 0.1)])
    return finito(ID, [(o, "vernice", TRAVERSA if variante == "buona" else ((0.27, 0.13, 0.06), 0.3, 0.9))])


if __name__ == "__main__":
    genera(ID, crea)
