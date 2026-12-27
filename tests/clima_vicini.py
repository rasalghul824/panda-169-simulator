"""Il resto dell'auto visto dal climatizzatore: senza i pezzi che nella versione col clima sono diversi."""
from functools import lru_cache

import clima as C
import elettrico as E

# Al loro posto ci sono radiatore, ventola, vaschetta, scatola dell'aria e comandi della versione col clima. I manicotti dell'acqua seguono il radiatore senza clima.
DIVERSI = ("acqua radiatore", "acqua elettroventola", "acqua vaschetta_acqua", "acqua manicotto_superiore", "acqua manicotto_inferiore", "aria mezza_scatola", "aria sportell", "aria radiatore_riscaldamento", "aria riparo_tubi", "aria comandi_riscaldatore")


@lru_cache(None)
def vicini():
    """Auto intera, coi suoi pezzi elettrici ma senza i cablaggi: quelli del clima viaggiano nello stesso fascio."""
    m = {k: x for k, x in E.vicini().items() if not k.startswith(DIVERSI) and not k.startswith(tuple("motore " + n for n in C.AL_POSTO_DI))}
    return m | {"elettrico " + k: x for k, x in E.montati(senza=[c for c in E.CABLAGGI if not c.startswith("cavo_")]).items()}
