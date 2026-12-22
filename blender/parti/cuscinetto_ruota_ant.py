"""Cuscinetto ruota anteriore a due corone di sfere, con anello magnetico per l'ABS a -Z. Origine al centro."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comune import (arco, carica, chiudi, esporta, estruso, materiale, posa, rifinisci, ruggine,  # noqa: E402
                    scena_vuota, sottrai, tornito, unisci, uv_cubica, vesti)

ID = "cuscinetto_ruota_ant"
CORONA = 6.6  # distanza di ogni corona dal piano di mezzo

# Quarto da togliere nello spaccato, girato di 1,3 gradi: cosi' i piani non passano per i vertici degli anelli.
SPICCHIO = [(0.3, -0.2), (80 * math.cos(math.radians(-88.7)), 80 * math.sin(math.radians(-88.7))), (80, -80), (80 * math.cos(math.radians(1.3)), 80 * math.sin(math.radians(1.3)))]


def gola(rm, rb, da, a, zc):
    """Pista delle sfere, con un velo di gioco."""
    return arco(rm, zc, rb + 0.03, da, a, 10)


def pezzi(q):
    ri, re, mezzo = q["diametro_interno"] / 2, q["diametro_esterno"] / 2, q["larghezza"] / 2
    rm, rb = q["raggio_medio_sfere"], q["diametro_sfere"] / 2
    # Pista interna: bassa verso il centro, spalla alta verso l'esterno. Quella esterna e' il contrario: cosi' le corone lavorano inclinate.
    alto = gola(rm, rb, 228, 103, CORONA)
    interno = [(ri + 0.01, 0.02), (alto[0][0], 0.02), *alto, (alto[-1][0], mezzo - 0.6), (alto[-1][0] - 0.6, mezzo), (ri + 0.8, mezzo), (ri + 0.01, mezzo - 0.8)]
    sopra = tornito("interno_a", interno, 128)
    sotto = tornito("interno_b", [(r, -z) for r, z in interno], 128)
    pista = gola(rm, rb, 0, -65, CORONA)
    esterno = [(re - 0.8, mezzo), (30.2, mezzo), (30.2, CORONA + 0.3), *pista, *[(r, -z) for r, z in reversed(pista)], (30.2, -CORONA - 0.3),
               (30.2, -mezzo), (re - 0.8, -mezzo), (re, -mezzo + 0.8), (re, mezzo - 0.8)]
    fuori = tornito("esterno", esterno, 128)
    sfere, n = [], int(q["sfere_per_corona"])
    for zc, fase in ((CORONA, 0), (-CORONA, 0.5)):
        for i in range(n):
            a = 2 * math.pi * (i + fase) / n
            s = tornito("sfera", [(0, -rb), *arco(0, 0, rb, -75, 75, 10), (0, rb)], 24)
            sfere.append(posa(s, (rm * math.cos(a), rm * math.sin(a), zc)))
    tenuta = tornito("tenuta", [(24.3, mezzo - 2.8), (30.1, mezzo - 2.8), (30.1, mezzo - 0.5), (27, mezzo - 0.9), (24.3, mezzo - 1.6)], 96)
    magnete = tornito("magnete", [(24.3, -mezzo + 2.8), (24.3, -mezzo + 0.4), (30.0, -mezzo + 0.4), (30.0, -mezzo + 2.8)], 96)
    return [sopra, sotto, fuori], sfere, tenuta, magnete


def crea(variante="nuovo"):
    q = {k: v["valore"] for k, v in carica(ID)["quote"].items()}
    anelli, sfere, tenuta, magnete = pezzi(q)
    vecchio = variante == "usurato"
    if vecchio:
        for o in anelli:
            uv_cubica(o, 25)
        acciaio = materiale("acciaio", (0.4, 0.3, 0.2), 0.4, 0.8, immagine=ruggine("t_cusc", (0.46, 0.44, 0.42), (0.34, 0.17, 0.10), 0.45, 71))
    else:
        acciaio = materiale("acciaio", (0.63, 0.63, 0.65), 1.0, 0.22)
    lucide = materiale("sfere", (0.75, 0.75, 0.77), 1.0, 0.08)
    gomma = materiale("gomma", (0.16, 0.07, 0.04) if vecchio else (0.02, 0.02, 0.022), 0, 0.8 if vecchio else 0.5)
    scuro = materiale("anello_magnetico", (0.10, 0.045, 0.03), 0.1, 0.6)
    gruppi = [(anelli, acciaio), (sfere, lucide), ([tenuta], gomma), ([magnete], scuro)]
    tutti = []
    for oggetti, m in gruppi:
        for o in oggetti:
            vesti(o, m)
            if variante == "spaccato" and o not in sfere:
                u = estruso("spicchio", SPICCHIO, -40, 40)
                vesti(u, m)
                sottrai(o, u)
            chiudi(o)
            tutti.append(o)
    ogg = unisci(tutti, ID)
    rifinisci(ogg, 35)
    return ogg


def genera():
    for variante in carica(ID)["varianti"]:
        scena_vuota()
        print("creato", esporta(crea(variante), f"{ID}_{variante}.glb"))


if __name__ == "__main__":
    genera()
