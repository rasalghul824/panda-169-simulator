"""Pianale dalla paratia alla coda: piano dell'abitacolo, gradino, piano sopra il serbatoio e coda. Dadi del serbatoio, rialzi dei ganci di scarico, feritoia del freno a mano, foro della pompa. In sede. Sagoma ipotizzata."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from scocca import A, APPESI, DX, FASE, FERITOIA, GIOCO, GIU, IND, LARGO, POMPA_Y, POMPA_Z, RUGGINE, STRETTO, SU, SU_CODA, SU_DAVANTI, SU_GANCI, SU_ORECCHIE, SU_SCUDO, SU_SERBATOIO, VERNICE, VITI_SCUDO, VITI_SEDILE, VITI_SERBATOIO, Vector, Z_FINE, Z_GRADINO, Z_PARATIA, Z_PARETE, altro_lato, asta, b, centro_perno, dado_saldato, femmina, filettato, finito, fondi, foro, genera, lamiera, meno, piastra, posa, quote, scatola, somma  # noqa: E402

ID = "pianale"


def _cieco(p):
    """Foro filettato che non buca il pavimento."""
    q = quote("vite_paracalore")
    return posa(femmina(q["diametro_filetto"] / 2, q["passo_filetto"], -q["lunghezza"] - 0.8, 1.0, -q["lunghezza"] + FASE), b(p), b(GIU).to_track_quat("Z", "Y"))


def crea(variante="nuovo"):
    q = quote(ID)
    s = q["spessore"]
    linea = [(SU_DAVANTI, Z_PARATIA), (SU_DAVANTI, Z_GRADINO), (SU_SERBATOIO, Z_GRADINO + 6), (SU_SERBATOIO, Z_PARETE), (SU_CODA, Z_PARETE + 6), (SU_CODA, Z_FINE)]
    o = piastra(lamiera(linea[::-1], s), (0, LARGO[0], 0), SU, IND, LARGO[1] - LARGO[0], 0.2)
    vuoti = [scatola(SU_DAVANTI + 20, 400, a, c, Z_GRADINO - 20, Z_FINE + 20, 0) for a, c in ((LARGO[0] - 20, STRETTO[0]), (STRETTO[1], LARGO[1] + 20))]
    vuoti += [scatola(-20, 60, *FERITOIA, 4), foro(A(SU_SERBATOIO, POMPA_Y, POMPA_Z), SU, q["foro_pompa"] / 2, 20)]
    meno(o, vuoti)
    # Nervature stampate sul piano davanti.
    for y in (-1240.0, -1120.0, -900.0, -456.0, -236.0, -116.0):
        fondi(o, scatola(SU_DAVANTI + 0.4, SU_DAVANTI + 5, y - 17, y + 17, Z_PARATIA + 60, Z_GRADINO - 70, 1.5))
    # Mensole e piedi che scendono sulle orecchie del serbatoio, ognuno col suo dado.
    b0, b1 = SU_ORECCHIE, SU_ORECCHIE + q["spessore_piedi"]
    for p in VITI_SERBATOIO:
        y0, y1 = p.y - 20, p.y + 20
        if p.z < 1800:
            fondi(o, scatola(b0, b1, y0, y1, Z_GRADINO + 1.6, p.z + 11, 0.4))
            for y in (y0, y1 - 2.5):
                fondi(o, piastra([(b1 - 0.5, Z_GRADINO + 1.9), (b1 - 0.5, p.z - 12), (b1 + 45, Z_GRADINO + 3)], (0, y, 0), SU, IND, 2.5, 0.2))
        else:
            fondi(o, scatola(b0, SU_SERBATOIO + 0.6, y0, y1, p.z + 13, p.z + 15.5, 0.4))
            fondi(o, scatola(b0, b1, y0, y1, p.z - 11, p.z + 15, 0.4))
    for (_, f, v), su in list(zip(APPESI, SU_GANCI))[2:]:       # rialzi dei due ganci del silenziatore
        c = centro_perno(f, v) + DX * v * 0
        yg = c.y + v * 20.5
        rialzo = scatola(su, SU_CODA + 0.6, yg - 26, yg + 26, c.z - 24, c.z + 24, 1)
        meno(rialzo, [scatola(su + 2, SU_CODA - 1.5, yg - 24, yg + 24, c.z - 22, c.z + 22, 0.5)])
        fondi(o, rialzo)
    viti = [(p.copy(), GIU, "vite_serbatoio", 10.05 + q["spessore_piedi"]) for p in VITI_SERBATOIO]
    for p in VITI_SEDILE:                           # sedili anteriori, destra e sinistra
        for y in (p.y, altro_lato(p.y)):
            viti.append((Vector((p.x, y, p.z)), SU, "vite_sedile", -p.x - SU_DAVANTI))
    from rivestimenti import STRETTO_FIBBIA, VITE_FIBBIA
    viti += [(Vector((VITE_FIBBIA.x, y, VITE_FIBBIA.z)), SU, "vite_cintura_post", STRETTO_FIBBIA) for y in (VITE_FIBBIA.y, altro_lato(VITE_FIBBIA.y))]
    import scorta                                   # perno del ruotino di scorta
    viti.append((scorta.centro(scorta.SOTTO_POMELLO), SU, "fermo_ruota_scorta", scorta.SOTTO_POMELLO - SU_CODA))
    for v in viti:
        fondi(o, dado_saldato(*v))
    # Quattro distanziali filettati per il paracalore dello scarico.
    for p in VITI_SCUDO:
        fondi(o, asta(A(SU_SCUDO + GIOCO, p.y, p.z), A(SU_DAVANTI + 0.8, p.y, p.z), 8, 32, 0.3))
    from freni import FASCETTE_TUBI, fascette      # fori delle fascette dei tubi freno
    c, _, _ = fascette()
    meno(o, [foro(A(SU_DAVANTI, c.y, z), SU, 3.2, 20) for z in FASCETTE_TUBI])
    marcio = variante != "nuovo"
    if marcio:                                      # bucato dalla ruggine vicino al sottoporta
        meno(o, [foro(A(SU_DAVANTI, -62.0 - 8 * (k % 2), 700.0 + 14.3 * k), SU, 13.1 - 1.7 * abs(k - 2), 12 + k) for k in range(5)])
    meno(o, [filettato(*v[:3]) for v in viti] + [_cieco(p) for p in VITI_SCUDO])
    return finito(ID, [(o, "vernice_scocca", VERNICE if not marcio else ((0.33, 0.14, 0.05), 0.1, 0.85))])


if __name__ == "__main__":
    genera(ID, crea)
