"""I sei tubi rigidi dell'impianto, ognuno col suo materiale per poterli accendere uno a uno. Nascono in sede."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from auto import dado_tubo, finito, tubo  # noqa: E402
from comune import unisci  # noqa: E402
from freni import USCITE_POMPA, linee  # noqa: E402
from minuteria import ZINCO, genera, quote  # noqa: E402

ID = "tubi_freno"


def crea(variante="nuovi"):
    r = quote(ID)["diametro"] / 2
    pezzi, dadi, vicini = [], [], []
    scuro = ((0.10, 0.12, 0.11), 0.4, 0.45) if variante == "nuovi" else ((0.33, 0.17, 0.09), 0.2, 0.9)
    for nome, (punti, bocche) in linee().items():
        pezzi.append((tubo(punti, r, 12), nome, scuro))
        for p, v in bocche:
            (vicini if any((p - u).length < 1 for u in USCITE_POMPA) else dadi).append(dado_tubo(p, v))
    for o in dadi + vicini:
        from comune import chiudi
        chiudi(o)
    pezzi += [(unisci(dadi, "raccordi"), "raccordi", ZINCO), (unisci(vicini, "raccordi_pompa"), "raccordi_pompa", ZINCO)]
    return finito(ID, pezzi)


if __name__ == "__main__":
    genera(ID, crea)
