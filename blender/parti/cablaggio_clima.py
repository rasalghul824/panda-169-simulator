"""Fili del climatizzatore: un solido per tratto, spine, occhielli di massa e il passafilo della scatola dell'aria. Percorso da strumenti/percorsi_clima.py."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import clima_fili as F  # noqa: E402
import elettrico as EL  # noqa: E402

EL.tratti = lambda _id: F.tratti()
ID = "cablaggio_clima"


def crea(variante="nuovo"):
    voci = EL.fascio(ID)
    if variante != "nuovo":           # la guaina consumata sul ramo del compressore: il filo che si mangia i volt
        n = F.tratti()["strade"]["L20"][0]
        k = next(i for i, v in enumerate(voci) if v[1] == next(t["nome"] for t in F.tratti()["tratti"] if t["nome"] == f"tratto_{n}"))
        voci[k] = (voci[k][0], voci[k][1], EL.RAME)
    return EL.finito(ID, voci)


if __name__ == "__main__":
    EL.genera(ID, crea)
