"""Faro anteriore destro: vetro curvo a filo di paraurti, cofano e parafango, scatola che lo segue, riflettore, freccia. In sede; il sinistro lo specchia il gioco.

Le superfici sono in blender/carrozzeria.py (griglia_faro): cambiando il muso il faro si rifa' da solo.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from elettrico import F11, F11_FRECCIA, PLASTICA, finito, fondi, genera, giro, presa, quote, sottrai, trasparente  # noqa: E402
from carrozzeria import DX, GIOCO, SU, S_ORECCHIA, VITI_F, foro, scatola as scat, fondo_faro, griglia_faro, posto_cofano, rientrata, tra_griglie  # noqa: E402
from comune import interseca  # noqa: E402

ID = "faro_ant"


def crea(variante="nuovo"):
    q, t = quote(ID), F11                 # w = avanti; l'origine e' il centro della lampada
    s = q["spessore_vetro"]
    pelle = griglia_faro()
    vetro = tra_griglie(pelle, rientrata(pelle, s))
    sottrai(vetro, posto_cofano(1.5))
    # Scatola: dal vetro al fondo, svuotata; dietro sporge il vaso del riflettore.
    n = len(pelle), len(pelle[0])
    dentro = lambda k, da: [[c[j] for j in range(2, n[1] - 2)] for c in (da(k))[2:n[0] - 2]]  # noqa: E731
    scatola = tra_griglie(rientrata(pelle, s + 0.05), fondo_faro(0.72))
    fondi(scatola, giro([(0, -62), (40, -62), (72, -38), (97.5, 32), (97.5, 58), (0, 58)], t.o, t.w, 64))
    interseca(scatola, tra_griglie(rientrata(pelle, s + 0.05), _fuga(pelle)))
    sottrai(scatola, tra_griglie(dentro(-6.0, lambda k: rientrata(pelle, k)), dentro(0.76, fondo_faro)))
    sottrai(scatola, giro([(0, -80), (22, -80), (22, -60), (0, -60)], t.o, t.w, 48))
    sottrai(scatola, t.cil((0, 0, -80), (0, 0, 20), 28, 48, 0))
    sottrai(scatola, giro([(0, -58.15), (30.2, -56.15), (62.3, -36.1), (84.3, -0.1), (95.3, 38), (95.3, 150), (0, 150)], t.o, t.w, 64))
    sottrai(scatola, posto_cofano())
    fondi(scatola, presa("F11 b", 10))
    fondi(scatola, t.cil((80, 45, -39), (63, 35.5, -33), 4.5, 24, 0.3))
    # Tre orecchie, dal disegno Fiat 5540B14: due verso il centro dell'auto, una di lato.
    alta, bassa, lato = (p for p, _ in VITI_F)
    k = S_ORECCHIA
    for p, da, z0, z1 in ((alta, -130.0, -588.0, -568.0), (bassa, -128.0, -572.0, -552.0)):
        s0 = -p.x - k - GIOCO
        fondi(scatola, scat(s0, s0 + k, p.y - 9.0, da, z0, z1, 0.4))
    fondi(scatola, scat(-lato.x - 11.0, -lato.x + 11.0, lato.y - k - GIOCO, lato.y - GIOCO, -533.0, lato.z + 11.0, 0.4))
    fondi(scatola, scat(-lato.x - 10.9, -lato.x + 10.9, lato.y - k, 17.0, -532.9, -529.9, 0.4))     # piega verso il fondo
    sottrai(scatola, foro(alta, SU, 3.4, 8))
    sottrai(scatola, foro(bassa, SU, 3.4, 8))
    sottrai(scatola, foro(lato, DX, 3.4, 8))
    riflettore = giro([(0, -58), (30, -56), (62, -36), (84, 0), (95, 38), (95, 90), (0, 90)], t.o, t.w, 64)
    sottrai(riflettore, giro([(0, -57.9), (0.0, -54), (29, -53.5), (60, -34), (81.5, 1), (92, 38), (92, 120), (0, 120)], t.o, t.w, 64))
    sottrai(riflettore, t.cil((0, 0, -80), (0, 0, 0), 14.4, 48, 0))
    interseca(riflettore, tra_griglie(rientrata(pelle, s + 5), _fuga(pelle)))
    # Freccia: schermo arancione nell'angolo alto, verso il fianco.
    angolo = griglia_faro(9, 9, 0.80, 0.93, 0.48, 0.74)
    freccia = tra_griglie(rientrata(angolo, s + 3), rientrata(angolo, s + 5.5))
    # Portalampada della freccia: un tubo dietro lo schermo, aperto dietro per sfilare la lampada.
    buco = lambda r, da, a: F11_FRECCIA.cil((0, 0, da), (0, 0, a), r, 40, 0)  # noqa: E731
    sottrai(scatola, buco(13.6, -52, 40))
    # Dentro il vetro una maschera chiara nasconde la scatola.
    maschera = tra_griglie(dentro(0.775, fondo_faro), dentro(0.795, fondo_faro))
    sottrai(maschera, giro([(0, -90), (98.2, -90), (98.2, 150), (0, 150)], t.o, t.w, 64))
    sottrai(maschera, posto_cofano(4.0))
    sottrai(maschera, buco(14.0, -52, 40))
    sottrai(maschera, _copia(scatola))   # i bordi poggiano sulle pareti
    opaco = variante != "nuovo"
    return finito(ID, [(scatola, "scatola", PLASTICA), (riflettore, "riflettore", ((0.86, 0.86, 0.86), 1, 0.12)), (maschera, "maschera", ((0.70, 0.71, 0.73), 0.9, 0.22)), (freccia, "freccia", ((0.95, 0.36, 0.03), 0.0, 0.3)),
                       (vetro, "vetro", trasparente("vetro", (0.85, 0.88, 0.9), 0.25) if not opaco else trasparente("vetro", (0.6, 0.5, 0.27), 0.8))])


def _copia(ogg):
    import bpy
    c = bpy.data.objects.new("copia", ogg.data.copy())
    bpy.context.scene.collection.objects.link(c)
    return c


def _fuga(pelle):
    """La stessa griglia, molto piu' indietro: con lei un solido va dal vetro fin dietro a tutto."""
    from carrozzeria import CENTRO_FARO, Vector
    return [[Vector((CENTRO_FARO.x + (p.x - CENTRO_FARO.x) * 0.98, CENTRO_FARO.y + (p.y - CENTRO_FARO.y) * 0.98, -440.0 + (p.z + 500) * 0.05)) for p in c] for c in pelle]


if __name__ == "__main__":
    genera(ID, crea)
