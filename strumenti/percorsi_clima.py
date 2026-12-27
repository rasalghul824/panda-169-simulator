"""Trova il percorso dei fili del climatizzatore: python3 strumenti/percorsi_clima.py  (circa 2 minuti)

Come percorsi_elettrici.py, ma sull'auto col clima: coi pezzi di game/dati/clima.json e senza quelli che sostituiscono. Scrive game/dati/percorsi_clima.json.
Dopo: python3 blender/parti/cablaggio_clima.py
"""
import json

import numpy as np
import percorsi_elettrici as PE

import clima as C                                    # noqa: E402  tests/clima.py
from clima_vicini import vicini                      # noqa: E402

E = PE.E
ID = "cablaggio_clima"
CAPI = ["M10 B", ("B1 Y", 3), ("L20", 2), ("massa C11", 3), ("K120", 3), ("N86", 3), ("H80 B", 3), ("massa C16", 1)]
FILI = json.loads((E.GAME / "dati/clima_fili.json").read_text(encoding="utf-8"))["porte"]

# Attorno ai pezzi che girano o scottano.
PE.VUOTO.update({"cinghia_clima": 22.0, "puleggia_clima": 18.0, "puleggia_motore_clima": 18.0, "piattello_clima": 18.0, "tenditore_clima": 14.0, "tubo_mandata_clima": 10.0, "elettroventola_clima": 14.0, "radiatore_clima": 10.0, "condensatore_clima": 0})
PE.RISERVATE = {k: v for k, v in PE.RISERVATE.items() if k != "davanti al radiatore"}
PE.RISERVATE["davanti al condensatore"] = ((-345, -1000, -760), (30, -400, -556))

class Spazio(PE.Spazio):
    def __init__(self):
        attorno = vicini() | C.montati(senza=("stazione_clima", ID))
        E.PORTE.clear()
        E.PORTE.update(FILI)
        E.vicini, E.montati = (lambda: attorno), (lambda senza=(): {})
        super().__init__([])


def main():
    s = Spazio()
    radice, rami = PE.stendi(s, ID, None, CAPI)
    tratti, strade = PE.taglia(radice, rami)
    for t in tratti:
        t["raggio"] = PE.raggio(t["fili"])
    lung = sum(np.linalg.norm(np.diff(t["punti"], axis=0), axis=1).sum() for t in tratti)
    tutti = [CAPI[0]] + [c for c, _ in CAPI[1:]]
    out = {"sorgente": CAPI[0], "porte": [c for c in tutti if c in FILI], "masse": [c[6:] for c in tutti if c.startswith("massa ")], "lunghezza": round(float(lung), 1), "strade": strade,
           "tratti": [{"nome": t["nome"], "fili": t["fili"], "raggio": t["raggio"], "punti": [[round(float(c), 2) for c in p] for p in t["punti"]]} for t in tratti]}
    testo = '{\n"nota": "Scritto da strumenti/percorsi_clima.py: non modificare a mano. mm, coordinate dell\'auto.",\n"cablaggi": {\n' + f"{json.dumps(ID)}: {json.dumps(out)}" + "\n}\n}\n"
    (E.GAME / "dati/percorsi_clima.json").write_text(testo, encoding="utf-8")
    print(f"{ID}: {len(tratti)} tratti, {lung / 1000:.2f} m, raggio massimo {max(t['raggio'] for t in tratti)} mm")


if __name__ == "__main__":
    main()
