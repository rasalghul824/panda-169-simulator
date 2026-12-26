"""Manicotto 1-2: gola per la forcella, dentatura diritta della retro fuori. Assi del motore."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
from cambio import GOLE, MOZZI, RETRO, RINVIO, R_MANICOTTO, R_RINVIO, SECONDARIO, TEMPRATO, TEMPRATO_VECCHIO, Z_MANICOTTO, Z_RINVIO, direzione, elicoidale, fondi, genera, manicotto, math, pezzo, ruota  # noqa: E402

ID = "manicotto_12"


def sfasamento():
    """Dove cadono i denti del rinvio visti dal secondario: il rinvio e' in fase col primario, questo si adegua."""
    from cambio import fase_rinvio
    passo = 2 * math.pi / Z_RINVIO
    # Scarto angolare tra la congiungente e il vano del rinvio piu' vicino, riportato sul manicotto con segno opposto.
    scarto = (direzione(RINVIO, SECONDARIO) - fase_rinvio() - passo / 2) % passo
    return scarto * Z_RINVIO / Z_MANICOTTO


def crea(variante="nuovo"):
    s0, s1 = MOZZI["12"]
    o = manicotto(SECONDARIO, s0 - 1, s1 + 1, 40.0, GOLE["12"], (s0 + s1) / 2)
    # Un dente guarda il rinvio, che li' ha un vano.
    a = R_RINVIO + R_MANICOTTO
    fase = direzione(SECONDARIO, RINVIO) + sfasamento()
    sag, *_ = ruota(Z_RINVIO, Z_MANICOTTO, a, 0, SECONDARIO, fase, False, scheggiata=variante != "nuovo")
    corona = elicoidale(sag, *RETRO)
    from cambio import C, sottrai
    sottrai(corona, C(SECONDARIO, RETRO[0] - 3, RETRO[1] + 3, 37.0, 96, 0.1))
    fondi(o, corona)
    return pezzo(ID, [(o, "acciaio", TEMPRATO if variante == "nuovo" else TEMPRATO_VECCHIO)])


if __name__ == "__main__":
    genera(ID, crea)
