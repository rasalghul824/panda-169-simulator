"""Bulloni, dadi e snodi fatti con lo stesso metodo: filetti con creste e gole in fase tra maschio e femmina."""
import math

from comune import arco, carica, chiudi, esporta, estruso, fondi, maschio, materiale, rifinisci, scena_vuota, sottrai, tornito, vesti

FASE = 0.825  # prima cresta sopra la punta di ogni bullone
ZINCO = ((0.70, 0.66, 0.52), 1.0, 0.32)


def quote(id_parte):
    return {k: v["valore"] for k, v in carica(id_parte)["quote"].items()}


def esagono(chiave, z0, z1):
    e = chiave / math.sqrt(3)
    return tornito("esagono", [(0, z0), (e - 1, z0), (e, z0 + 0.7), (e, z1 - 0.7), (e - 1, z1), (0, z1)], 6)


def filetto(raggio, passo, z0, z1, cresta):
    """Punti (r, z) di un filetto maschio tra z0 e z1, con le creste alle quote cresta + k * passo."""
    z = cresta + passo * math.ceil((z0 + passo / 2 - cresta) / passo)
    p = []
    while z <= z1 - passo / 2:
        p += [(raggio - 0.62 * passo, z - passo / 2), (raggio - 0.1, z)]
        z += passo
    return p + [(raggio - 0.62 * passo, z - passo / 2)]


def femmina(raggio, passo, z0, z1, cresta, segmenti=48):
    """Utensile per un foro filettato tra z0 e z1 (o poco oltre), con le gole sulle creste del maschio."""
    inizio = cresta - 1.5 * passo
    inizio += passo * math.floor((z0 - inizio) / passo)
    return maschio(raggio - 0.62 * passo + 0.03, passo, inizio, z1, segmenti)


def bullone(nome, q, liscio, colore=ZINCO):
    """z=0 = sotto la testa, gambo verso -Z. Le creste stanno a -lunghezza + FASE + k * passo."""
    r, p, n, h, rf = q["diametro_filetto"] / 2, q["passo_filetto"], q["lunghezza"], q["altezza_testa"], q["diametro_flangia"] / 2
    profilo = [(0, -n), (r - 1.1, -n), *filetto(r, p, -n + FASE - p / 2, -liscio, -n + FASE)]
    profilo += [(r - 0.05, profilo[-1][1] + 0.6), (r - 0.05, 0), (rf - 0.4, 0), (rf, 0.4), (rf, 1.4), (0.85 * rf, 2.2), (0, 2.2)]
    ogg = tornito(nome, profilo, 48)
    fondi(ogg, esagono(q["chiave"], 1.2, h))
    return finisci(ogg, colore)


def dado(nome, q, presa, lunghezza_bullone, colore=ZINCO):
    """z=0 = faccia d'appoggio, dado verso -Z. presa = distanza tra sotto-testa del bullone e faccia del dado."""
    r, p, h = q["diametro_filetto"] / 2, q["passo_filetto"], q["altezza"]
    ogg = esagono(q["chiave"], -h, 0)
    sottrai(ogg, femmina(r, p, -h - 3, 3, presa - lunghezza_bullone + FASE))
    for z, v in ((0, 1), (-h, -1)):
        sottrai(ogg, tornito("invito", [(0, z - 1.2 * v), (r - 0.9, z - 1.2 * v), (r + 1.3, z + 1 * v), (0, z + 1 * v)], 48))
    return finisci(ogg, colore)


def finisci(ogg, colore, nome="zinco"):
    vesti(ogg, materiale(nome, *colore))
    chiudi(ogg)
    rifinisci(ogg, 35)
    return ogg


def sfera(raggio, fino, passi=12, cz=0.0):
    """Profilo di una testa sferica: dal polo (r esattamente 0) all'angolo `fino`, in gradi."""
    return [(0, cz - raggio)] + arco(0, cz, raggio, -90, fino, passi)[1:]


def fascia(area, asse, a0, a1, smusso=0.0):
    """Lastra con sagoma shapely. asse x: sagoma nel piano (y, z); asse y: nel piano (x, z)."""
    from mathutils import Matrix
    ogg = estruso("lastra", list(area.simplify(0.05).exterior.coords)[:-1], *((a0, a1) if asse == "x" else (-a1, -a0)), smusso)
    ogg.data.transform((Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))) if asse == "x" else Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))).to_4x4())
    return ogg


def genera(id_parte, crea):
    """Esporta ogni variante e, se la scheda ha modello_sx, anche la versione sinistra."""
    for nome, v in carica(id_parte)["varianti"].items():
        scena_vuota()
        print("creato", esporta(crea(nome), f"{id_parte}_{nome}.glb"))
        if "modello_sx" in v:
            scena_vuota()
            print("creato", esporta(crea(nome, sinistra=True), f"{id_parte}_{nome}_sx.glb"))
