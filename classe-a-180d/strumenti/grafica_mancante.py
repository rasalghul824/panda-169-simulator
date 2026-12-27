"""Che cosa resta da rifare nella grafica: per ogni gruppo di schede i pezzi non ancora in libreria_materiali.gd.

Uso: python3 strumenti/grafica_mancante.py [gruppo ...]
"""
import json
import re
import sys

from campi import GAME, libreria

def stato():
    fatti = {"".join(x) for x in libreria()}
    out = {}
    for f in sorted((GAME / "dati/parti").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        out.setdefault(d["gruppo"], []).append(d["id"])
    return {g: (ids, [i for i in ids if i not in fatti]) for g, ids in out.items()}


def attrezzi():
    """Gli attrezzi non hanno scheda. Conta gli oggetti di attrezzi.glb e quelli con un colore senza ricetta."""
    dati = (GAME / "modelli/attrezzi.glb").read_bytes()
    g = json.loads(dati[20:20 + int.from_bytes(dati[12:16], "little")])
    testo = (GAME / "script/libreria_materiali.gd").read_text(encoding="utf-8")
    testo = testo[testo.index("const ATTREZZI :="):testo.index("const ATTREZZI_DIVERSI")] if "const ATTREZZI :=" in testo else ""
    noti = set(re.findall(r'^\t"(\w+)": ', testo, re.M))
    nodi = [n for n in g["nodes"] if "mesh" in n]
    return [n["name"] for n in nodi], [n["name"] for n in nodi if {g["materials"][p["material"]]["name"] for p in g["meshes"][n["mesh"]]["primitives"]} - noti]


if __name__ == "__main__":
    for nome, (tutti, mancano) in {**stato(), "attrezzi": attrezzi()}.items():
        if not sys.argv[1:] or nome in sys.argv[1:]:
            print(f"{nome}: {len(tutti) - len(mancano)} su {len(tutti)}" + (f"\n    {', '.join(mancano)}" if mancano else ""))
