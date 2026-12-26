"""Trova la strada del tubo del lavalunotto sulla scocca, dalla pompa al soffietto destro del portellone: python3 strumenti/percorso_lavalunotto.py

Usa la stessa griglia dei cavi elettrici, che restano dove sono: va rilanciato dopo percorsi_elettrici.py. Scrive game/dati/lavalunotto.json, poi si rigenerano tubo_lavalunotto, tappeto_pavimento e paratia.
"""
import json

import numpy as np
import percorsi_elettrici as P

import abitacolo  # noqa: E402  (il percorso lo aggiunge percorsi_elettrici)

P.E.DATI["capi"]["LAV pompa"] = [[-90.0 + 21.0, 5.0 + 28.0, -500.0 + 5.0], [0, 1, 0]]      # uscita dietro della pompa N22
DATI = P.RADICE / "game/dati/lavalunotto.json"
M2 = -1356.0
P.PASSAGGI.append((-300.0, -180.0))
P.RISERVATE["vani delle porte a destra"] = ((-1236, -62, 325), (-34, 200, 2030))      # non deve attraversare la porta
P.RISERVATE["sopra il pavimento davanti"] = ((-1236, -1400, 430), (-62, 200, 1480))      # sta sotto il tappeto
P.RISERVATE["sopra il pavimento dietro"] = ((-1236, -1400, 1480), (-300, 200, 2030))     # e sotto la seduta
P.RISERVATE["sotto l'auto"] = ((-215, -310, 1530), (330, 200, 2060))                     # qui il pianale non ha ancora i fianchi: il tubo resta dentro
abitacolo.SEDI["porte"].pop("tubo_lavalunotto", None)       # se stesso non e' un ostacolo


def main():
    # Dal soffietto in giu': lo specchio della strada dei fili, che scendono a sinistra.
    alto = [(x, M2 - y, z) for x, y, z in P.GUIDE["PTL"]]
    P.E.DATI["capi"]["LAV tetto"] = [list(alto[0]), [1, 0, 0]]
    P.GUIDE["LAV tetto"] = alto
    s = P.Spazio([])
    _, rami = P.stendi(s, "tubo_lavalunotto", 2.75, ["LAV pompa", ("LAV tetto", 1)])
    linea = np.vstack([rami[0][2], np.array(_)[::-1][1:]])
    linea = linea[np.r_[True, np.linalg.norm(np.diff(linea, axis=0), axis=1) > 0.5]]
    lungo = float(np.linalg.norm(np.diff(linea, axis=0), axis=1).sum())
    DATI.write_text(json.dumps({"nota": "Scritto da strumenti/percorso_lavalunotto.py: non modificare a mano. mm, coordinate dell'auto; dal tetto alla pompa.", "lunghezza": round(lungo, 1), "punti": [[round(float(c), 2) for c in p] for p in linea]}) + "\n", encoding="utf-8")
    print(f"tubo del lavalunotto: {lungo / 1000:.2f} m")
    for a, b in zip(linea, linea[1:]):
        if (a[2] - P.PARATIA) * (b[2] - P.PARATIA) < 0:
            q = a + (b - a) * (310.9 - a[2]) / (b[2] - a[2])
            print("foro nella paratia: su %.1f y %.1f" % (-q[0], q[1]))


if __name__ == "__main__":
    main()
