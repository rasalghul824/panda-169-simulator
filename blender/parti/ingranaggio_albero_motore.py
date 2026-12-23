"""Ingranaggio dentato sul codolo dell'albero motore, denti in fase con la cinghia. Assi del motore, cilindro 1 al PMS."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from motore import ACCIAIO_SCURO, BIANCO, DX, P, VITI_PULEGGIA, cil, fetta, filettato, fondi, meno, pezzo, ruota_dentata, scatola  # noqa: E402
from minuteria import genera, quote  # noqa: E402

ID = "ingranaggio_albero_motore"


def crea(variante="nuovo"):
    q = quote(ID)
    a = 192.0
    o = fetta(ruota_dentata(0, int(q["denti"])), a + 1, a + q["larghezza"], 0)
    fondi(o, cil((0, 0, 0), DX, a, a + 2.4, q["diametro_bordo"] / 2, 64, 0.3))
    meno(o, [cil((0, 0, 0), DX, 180, 214.1, 15.02, 64, 0.1), cil((0, 0, 0), DX, 180, 240, 6.6, 32, 0.1), cil((0, 0, 0), DX, 218, 240, 14.4, 48, 0.1)])
    meno(o, [filettato("vite_puleggia", P(r, 230, s), DX, 6, 21, 1) for r, s in VITI_PULEGGIA])
    tacca = scatola(30.4, 32.6, a + 2.42, a + 2.8, -0.8, 0.8, 0)
    return pezzo(ID, [(o, "acciaio", ACCIAIO_SCURO), (tacca, "tacca", BIANCO)])


if __name__ == "__main__":
    genera(ID, crea)
