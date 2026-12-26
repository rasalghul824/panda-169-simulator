"""Scocca dell'abitacolo: paratia, tunnel, sottoporta, fiancate coi montanti, tetto, passaruota e coda. Tutto saldato: qui si guarda e si giudica, non si svita. Coordinate dell'auto; superfici in blender/superfici.py.
`python3 blender/cellula.py` scrive game/dati/cellula.json.
"""
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "parti")]
from superfici import *  # noqa: E402,F401,F403
from superfici import A, DX, IND, M, SU, SX, Vector, b, verso_y  # noqa: E402
from comune import DATI  # noqa: E402

PARATIA_Z = (310.1, 311.7)                          # tra servofreno e pedaliera: i pezzi gia' montati lasciano 2 mm
RIPIANO = 770.0                                     # sotto il parabrezza, sopra il motorino del tergicristallo
# Passaggi nella paratia: su, y, raggio. Dai pezzi che la attraversano.
FORI_PARATIA = [(589.4, -1055.0, 9.6), (251.2, -668.1, 16.0), (346.7, -738.3, 16.0), (450.0, -895.0, 24.0), (490.0, -935.0, 5.0), (490.0, -855.0, 5.0), (410.0, -935.0, 5.0), (410.0, -855.0, 5.0),
                (352.0, -952.0, 31.0), (486.0, -753.0, 11.0), (442.0, -753.0, 11.0), (573.0, -1264.0, 9.0), (349.5, -1171.3, 14.0), (349.8, -1201.5, 7.5), (441.4, -1320.1, 7.5), (288.7, -150.2, 5.5)]
PRESA_ARIA = (598.0, 678.0, -535.0, -491.0)         # aria per la ventola: su0, su1, y0, y1
TUNNEL = (470.0, 880.0, -792.0, -606.0, 96.0)       # z0, z1, y0, y1, altezza del dorso
SOTTOPORTA = (402.0, 1938.0, -26.5, 28.0)           # z0, z1, y0, y1
CODA = (2581.0, 2745.0, 192.0, 566.0)               # z0, z1, su del piano, altezza della parete
Y_DUOMO = -300.0                                    # parete interna del passaruota posteriore


def sedi():
    zero = Vector((0, 0, 0))
    out = [(i, i, zero, None, False) for i in ("paratia", "tunnel_pianale", "tetto", "pannello_coda")]
    for i in ("sottoporta", "fiancata", "passaruota_post"):
        out += [(f"{i} destro", i, zero, None, False), (f"{i} sinistro", i, zero, None, True)]
    return out


def scrivi(nome, voci, moti):
    """Un json di posizioni, uguale per cellula, porte e interni."""
    r = lambda p: [round(c, 4) for c in p]  # noqa: E731
    righe = [{"nome": n, "id": i, "p": r(p), **({} if m is None else {"base": [[round(c, 6) for c in v] for v in m]}), **({"specchio": True} if s else {})} for n, i, p, m, s in voci]
    testo = f'{{\n"nota": "Scritto da blender/{nome}.py: non modificare a mano. mm e gradi, coordinate dell\'auto: x basso, y verso la ruota destra, z indietro.",\n"moti": ' + json.dumps(moti) + ',\n"sedi": [\n  '
    (DATI.parent / f"{nome}.json").write_text(testo + ",\n  ".join(json.dumps(v) for v in righe) + "\n]\n}\n", encoding="utf-8")
    print(f"creato {nome}.json:", len(righe), "pezzi")


def battuta_porte():
    """Contorno (z, su) dell'incavo della fiancata dove chiudono le due porte, profondo 56 mm."""
    return unary_union([p.buffer(3.0) for p in PORTE.values()] + [box(1300, 27.0, 1370, cima_fianco(1334.0) - 33.0)])


if __name__ == "__main__":
    scrivi("cellula", sedi(), {})
