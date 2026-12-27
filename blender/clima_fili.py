"""I fili del climatizzatore: spine e cablaggio. Coordinate dell'auto, come blender/elettrico.py, da cui vengono spine, tubi e masse.

Sull'auto col clima questi fili viaggiano dentro i fasci grandi: qui sono un cablaggio a parte, per poterli seguire. Le spine M10 B e B1 Y sono le stesse degli altri cablaggi.
`python3 blender/clima_fili.py` scrive game/dati/clima_fili.json (porte e masse); il percorso lo trova strumenti/percorsi_clima.py.
"""
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
import elettrico as EL  # noqa: E402
import clima as K  # noqa: E402
from aria import PANNELLO  # noqa: E402
from comune import DATI  # noqa: E402
from minuteria import quote  # noqa: E402

ID = "cablaggio_clima"
DX, SX, SU, DIETRO, AVANTI, GIU = EL.DX, EL.SX, EL.SU, EL.DIETRO, EL.AVANTI, EL.GIU
QT = quote("termostato_clima")

# Pulsante sul pannello dei comandi, accanto al cursore del ricircolo: su, y. La sua presa sta dietro il pannello.
PULSANTE = (577.0, -742.0)
PRESA_H80 = 18.0                                    # quanto sporge dietro il pannello

PORTE = {
    "L20": (K.SPINA_C + SU * 6.5 + SX * 18.2, SX, 2, DIETRO, None),
    "K120": (K.SENSORE + DX * 48.2, DX, 3, SU, None),
    "N86": (K.TERMOSTATO + DX * (QT["lunghezza"] / 2 + 17.0), DX, 3, SU, None),
    "H80 B": (K.A(PULSANTE[0], PULSANTE[1], PANNELLO[4] - PRESA_H80 - 0.2), AVANTI, 3, DX, None),
}
EL.PORTE.update(PORTE)
USATE = ["M10 B", "B1 Y", *PORTE]
MASSE = ["C11", "C16"]


def tratti():
    return json.loads((DATI.parent / "percorsi_clima.json").read_text(encoding="utf-8"))["cablaggi"][ID]


if __name__ == "__main__":
    r = lambda p: [round(c, 3) for c in p]  # noqa: E731
    porte = {n: {"p": r(EL.PORTE[n][0]), "verso": [round(c, 5) for c in EL.V(EL.PORTE[n][1]).normalized()], "vie": EL.PORTE[n][2], "spina": EL.ingombro(n), "cavo": [r(c) for c in EL.uscita_cavo(n)]} for n in USATE}
    testo = '{\n"nota": "Scritto da blender/clima_fili.py: non modificare a mano. mm, coordinate dell\'auto.",\n"porte": {\n  ' + ",\n  ".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in porte.items()) + "\n}\n}\n"
    (DATI.parent / "clima_fili.json").write_text(testo, encoding="utf-8")
    print("creato clima_fili.json:", len(porte), "connettori")
