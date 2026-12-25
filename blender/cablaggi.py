"""Foro nel passaruota posteriore per i fili del fanale: segue il percorso gia' trovato da strumenti/percorsi_elettrici.py. Se si ristendono i cavi rigenerare `passaruota_post`."""
import json

from auto import tubo
from comune import DATI


def passaggio(largo=5.0):
    from superfici import M
    d = json.loads((DATI.parent / "percorsi_elettrici.json").read_text(encoding="utf-8"))["cablaggi"]["cablaggio_posteriore"]["tratti"]
    # Il ramo di destra che dal pavimento sale al fanale; a sinistra ne passa uno quasi uguale.
    from comune import fondi
    out = None
    for t in d:
        p = t["punti"]
        q = [(x, y if y > M else 2 * M - y, w) for x, y, w in p if 300 < -x < 470 and w > 2300]
        if len(q) > 3:                              # anche se la luce del bagagliaio lo divide in due tratti
            o = tubo(q, t["raggio"] + largo, 20)
            if out is None:
                out = o
            else:
                fondi(out, o)
    return out
