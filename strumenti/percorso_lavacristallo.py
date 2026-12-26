"""Trova la strada del tubo del lavacristallo, dalla pompa alla cerniera destra del cofano: python3 strumenti/percorso_lavacristallo.py

Come percorso_lavalunotto.py, da rilanciare dopo i cavi elettrici. Scrive game/dati/lavacristallo.json, poi si rigenera tubo_lavacristallo.
"""
import json

import numpy as np
import percorsi_elettrici as P

import tergi  # noqa: E402  (il percorso lo aggiunge percorsi_elettrici)

DATI = P.RADICE / "game/dati/lavacristallo.json"
P.E.DATI["capi"]["LAC pompa"] = [[-90.0 + 21.0, 5.0 + 28.0, -500.0 - 5.0], [0, 1, 0]]       # uscita davanti della pompa N22


def main():
    from carrozzeria import MOTI
    x, _, z = MOTI["perno_cofano"]
    # Finisce sull'asse della cerniera del cofano: li' il tratto fermo e quello che si alza si toccano sempre.
    alto = [(x, -86.0, z), (x + 14.0, -86.0, z + 1.0), (x + 34.0, -86.0, z - 6.0), (x + 60.0, -88.0, z - 20.0), (x + 90.0, -94.0, z - 40.0)]
    P.E.DATI["capi"]["LAC cofano"] = [list(alto[0]), [1, 0, 0]]
    P.GUIDE["LAC cofano"] = alto
    s = P.Spazio([])
    for m in tergi.montati(0, ("tubo_lavacristallo",)).values():
        P.segna(s.pieno, m.to_mesh())
    s.misura()
    _, rami = P.stendi(s, "tubo_lavacristallo", 2.75, ["LAC pompa", ("LAC cofano", 1)])
    linea = np.vstack([rami[0][2], np.array(_)[::-1][1:]])
    linea = linea[np.r_[True, np.linalg.norm(np.diff(linea, axis=0), axis=1) > 0.5]]
    lungo = float(np.linalg.norm(np.diff(linea, axis=0), axis=1).sum())
    DATI.write_text(json.dumps({"nota": "Scritto da strumenti/percorso_lavacristallo.py: non modificare a mano. mm, coordinate dell'auto; dalla cerniera del cofano alla pompa.", "lunghezza": round(lungo, 1), "punti": [[round(float(c), 2) for c in p] for p in linea]}) + "\n", encoding="utf-8")
    print(f"tubo del lavacristallo: {lungo / 1000:.2f} m")


if __name__ == "__main__":
    main()
