"""Che cosa resta da rifare nella grafica: per ogni gruppo di docs/GRAFICA.md i pezzi non ancora in libreria_materiali.gd.

Uso: python3 strumenti/grafica_mancante.py [numero del gruppo]
"""
import json
import re
import sys

from campi import GAME, libreria

# Numero: (nome, gruppi delle schede)
GRUPPI = {
    1: ("Avantreno", ["freni_anteriori", "sospensione_anteriore"]),
    2: ("Freno e assale posteriori", ["freni_posteriori", "sospensione_posteriore"]),
    3: ("Sterzo, impianto freni, freno a mano", ["sterzo", "impianto_freni", "freno_a_mano", "attrezzi"]),
    4: ("Motore", ["motore"]),
    5: ("Frizione, cambio e comandi", ["frizione", "cambio", "comandi"]),
    6: ("Raffreddamento, aria e riscaldamento", ["raffreddamento", "aria"]),
    7: ("Benzina e scarico", ["alimentazione", "scarico"]),
    8: ("Impianto elettrico", ["elettrico"]),
    9: ("Scocca e cellula", ["scocca", "cellula"]),
    10: ("Carrozzeria, porte e vetri", ["carrozzeria", "porte", "tergi"]),
    11: ("Plancia e interni", ["plancia", "interni"]),
    13: ("Climatizzatore", ["clima"]),
}


def stato():
    fatti = {"".join(x) for x in libreria()}
    schede = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((GAME / "dati/parti").glob("*.json"))]
    return {n: (nome, [d["id"] for d in schede if d["gruppo"] in g], [d["id"] for d in schede if d["gruppo"] in g and d["id"] not in fatti]) for n, (nome, g) in GRUPPI.items()}


def attrezzi():
    """Gruppo 12: gli attrezzi non hanno scheda. Conta gli oggetti di attrezzi.glb e quelli con un colore senza ricetta."""
    dati = (GAME / "modelli/attrezzi.glb").read_bytes()
    g = json.loads(dati[20:20 + int.from_bytes(dati[12:16], "little")])
    testo = (GAME / "script/libreria_materiali.gd").read_text(encoding="utf-8")
    testo = testo[testo.index("const ATTREZZI :="):testo.index("const ATTREZZI_DIVERSI")] if "const ATTREZZI :=" in testo else ""
    noti = set(re.findall(r'^\t"(\w+)": ', testo, re.M))
    nodi = [n for n in g["nodes"] if "mesh" in n]
    return [n["name"] for n in nodi], [n["name"] for n in nodi if {g["materials"][p["material"]]["name"] for p in g["meshes"][n["mesh"]]["primitives"]} - noti]


if __name__ == "__main__":
    solo = [int(x) for x in sys.argv[1:]]
    for n, (nome, tutti, mancano) in {**stato(), 12: ("Attrezzi e carrello", *attrezzi())}.items():
        if not solo or n in solo:
            print(f"{n:2}. {nome}: {len(tutti) - len(mancano)} su {len(tutti)}" + (f"\n    {', '.join(mancano)}" if mancano and solo else ""))
