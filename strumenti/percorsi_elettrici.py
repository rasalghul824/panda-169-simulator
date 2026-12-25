"""Trova i percorsi dei cavi elettrici: python3 strumenti/percorsi_elettrici.py  (circa 2 minuti)

Legge i modelli di tutta l'auto e le porte di game/dati/elettrico.json, poi stende ogni cablaggio come un albero: ogni ramo parte dalla sua spina e
raggiunge il punto piu' vicino del fascio gia' steso, restando accosto ai pezzi senza toccarli. Scrive game/dati/percorsi_elettrici.json.
Coi nomi di uno o piu' cablaggi stende solo quelli e lascia gli altri dove sono: python3 strumenti/percorsi_elettrici.py cablaggio_porte
Va rilanciato quando si sposta o si aggiunge un pezzo vicino ai cavi; poi si rigenerano cablaggio_* e cavo_*.
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.ndimage import distance_transform_edt, map_coordinates
from skimage.graph import MCP_Geometric

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "tests"))
import elettrico as E  # noqa: E402
from abitacolo import montati as abitacolo  # noqa: E402

H = 10.0
INIZIO, FINE = np.array([-1000.0, -1560.0, -760.0]), np.array([330.0, 200.0, 2960.0])
FORMA = np.ceil((FINE - INIZIO) / H).astype(int)
PARATIA, PASSAGGI = 310.0, [(-330.0, -1190.0), (-300.0, -640.0), (-460.0, -1305.0)]   # fori nella paratia: x, y
GRAFFA = 45.0           # oltre questa distanza dai pezzi il cavo non ha dove fissarsi: costa di piu'
VUOTO = {"collettore_scarico": 55.0, "tubo_scarico": 60.0, "silenziatore": 60.0, "cinghia": 25.0, "elettroventola": 14.0, "radiatore": 12.0, "manicotto": 12.0, "tubo_acqua": 12.0, "puleggia": 22.0, "gomma": 40.0, "cerchio": 40.0, "semiasse": 25.0, "volante": 25.0, "pedale": 20.0, "pedale_frizione": 20.0}
# Zone dove un cavo non deve passare. min, max.
RISERVATE = {
    "aria dell'abitacolo": ((-1236, -1236, 640), (-700, -120, 2500)), "davanti al parabrezza": ((-1236, -1236, 180), (-800, -120, 641)),
    "davanti al radiatore": ((-345, -960, -760), (90, -320, -545)),
    "fuori sotto": ((95, -1560, -760), (330, 200, 2960)),
    "ruota ant dx": ((-300, -150, -310), (330, 200, 310)), "ruota ant sx": ((-300, -1560, -310), (330, -1206, 310)),
    "ruota post dx": ((-290, -20, 1990), (330, 200, 2610)), "ruota post sx": ((-290, -1560, 1990), (330, -1336, 2610)),
}

# Primo tratto obbligato di un ramo, dal capo in la'. G10: tra cielo e tetto, sopra la porta e giu' lungo il montante, dove la griglia da 10 mm non vede i passaggi. PTL: dall'innesto sotto il tetto al pavimento. D35, D36: dai montanti centrali fin sotto la plancia.
GUIDE = {
    "D36": [
            (np.float64(-230.0), np.float64(45.0), np.float64(1396.0)), (np.float64(-218.3), np.float64(31.6), np.float64(1396.7)), (np.float64(-202.4), np.float64(23.5), np.float64(1393.4)), (np.float64(-185.0), np.float64(19.5), np.float64(1389.9)), (np.float64(-167.0), np.float64(17.5), np.float64(1386.8)), (np.float64(-148.7), np.float64(17.5), np.float64(1385.3)),
            (np.float64(-130.4), np.float64(17.5), np.float64(1383.8)), (np.float64(-112.0), np.float64(17.3), np.float64(1382.8)), (np.float64(-93.7), np.float64(17.0), np.float64(1382.5)), (np.float64(-75.3), np.float64(16.6), np.float64(1382.1)), (np.float64(-57.1), np.float64(14.3), np.float64(1382.0)), (np.float64(-39.8), np.float64(9.5), np.float64(1380.9)),
            (np.float64(-27.0), np.float64(0.2), np.float64(1373.7)), (np.float64(-22.4), np.float64(-7.0), np.float64(1358.1)), (np.float64(-22.0), np.float64(-10.0), np.float64(1340.0)), (np.float64(-22.0), np.float64(-10.0), np.float64(1276.9)), (np.float64(-22.0), np.float64(-10.0), np.float64(1213.8)), (np.float64(-22.0), np.float64(-10.0), np.float64(1150.8)),
            (np.float64(-22.0), np.float64(-10.0), np.float64(1087.7)), (np.float64(-22.0), np.float64(-10.0), np.float64(1024.6)), (np.float64(-22.0), np.float64(-10.0), np.float64(961.5)), (np.float64(-22.0), np.float64(-10.0), np.float64(898.5)), (np.float64(-22.0), np.float64(-10.0), np.float64(835.4)), (np.float64(-22.0), np.float64(-10.0), np.float64(772.3)),
            (np.float64(-22.0), np.float64(-10.0), np.float64(709.2)), (np.float64(-22.0), np.float64(-10.0), np.float64(646.1)), (np.float64(-22.2), np.float64(-9.8), np.float64(583.1)), (np.float64(-23.0), np.float64(-9.0), np.float64(520.0)),
            ],                                              # sotto il montante centrale e sotto la soglia
    "D35": [
            (np.float64(-230.0), np.float64(-1401.0), np.float64(1396.0)), (np.float64(-218.3), np.float64(-1387.6), np.float64(1396.7)), (np.float64(-202.4), np.float64(-1379.5), np.float64(1393.4)), (np.float64(-185.0), np.float64(-1375.5), np.float64(1389.9)), (np.float64(-167.0), np.float64(-1373.5), np.float64(1386.8)), (np.float64(-148.7), np.float64(-1373.5), np.float64(1385.3)),
            (np.float64(-130.4), np.float64(-1373.5), np.float64(1383.8)), (np.float64(-112.0), np.float64(-1373.3), np.float64(1382.8)), (np.float64(-93.7), np.float64(-1373.0), np.float64(1382.5)), (np.float64(-75.3), np.float64(-1372.6), np.float64(1382.1)), (np.float64(-57.1), np.float64(-1370.3), np.float64(1382.0)), (np.float64(-39.8), np.float64(-1365.5), np.float64(1380.9)),
            (np.float64(-27.0), np.float64(-1356.2), np.float64(1373.7)), (np.float64(-22.4), np.float64(-1349.0), np.float64(1358.1)), (np.float64(-22.0), np.float64(-1346.0), np.float64(1340.0)), (np.float64(-22.0), np.float64(-1346.0), np.float64(1276.9)), (np.float64(-22.0), np.float64(-1346.0), np.float64(1213.8)), (np.float64(-22.0), np.float64(-1346.0), np.float64(1150.8)),
            (np.float64(-22.0), np.float64(-1346.0), np.float64(1087.7)), (np.float64(-22.0), np.float64(-1346.0), np.float64(1024.6)), (np.float64(-22.0), np.float64(-1346.0), np.float64(961.5)), (np.float64(-22.0), np.float64(-1346.0), np.float64(898.5)), (np.float64(-22.0), np.float64(-1346.0), np.float64(835.4)), (np.float64(-22.0), np.float64(-1346.0), np.float64(772.3)),
            (np.float64(-22.0), np.float64(-1346.0), np.float64(709.2)), (np.float64(-22.0), np.float64(-1346.0), np.float64(646.1)), (np.float64(-22.2), np.float64(-1346.2), np.float64(583.1)), (np.float64(-23.0), np.float64(-1347.0), np.float64(520.0)),
            ],
    "PTL": [
            (-1105.0, np.float64(-1252.5), 2557.0), (-1085.0, np.float64(-1260.8), 2557.4), (-1065.0, np.float64(-1268.8), 2557.9), (-1045.0, np.float64(-1275.7), 2558.0), (-1025.0, np.float64(-1282.0), 2558.0), (-1005.0, np.float64(-1288.1), 2558.0),
            (-985.0, np.float64(-1293.5), 2557.5), (-965.0, np.float64(-1298.5), 2556.8), (-945.0, np.float64(-1303.3), 2556.2), (-925.0, np.float64(-1308.2), 2554.9), (-905.0, np.float64(-1313.0), 2553.4), (-885.0, np.float64(-1317.4), 2550.0),
            (-865.0, np.float64(-1321.6), 2545.8), (-850.0, np.float64(-1324.7), 2542.2), (-843.0, np.float64(-1326.2), 2540.5), (-836.0, np.float64(-1327.8), 2538.6), (-829.0, np.float64(-1330.6), 2536.7), (-822.0, np.float64(-1335.9), 2534.9),
            (-815.0, np.float64(-1342.5), 2533.0), (-808.0, np.float64(-1349.3), 2532.1), (-801.0, np.float64(-1355.2), 2531.1), (-794.0, np.float64(-1358.9), 2530.6), (-787.0, np.float64(-1360.2), 2530.1), (-776.0, np.float64(-1361.0), 2529.8),
            (-747.0, np.float64(-1363.0), 2529.2), (-718.0, np.float64(-1364.3), 2529.0), (-689.0, np.float64(-1365.2), 2529.0), (-660.0, np.float64(-1366.1), 2529.0), (-631.0, np.float64(-1366.9), 2529.0), (-602.0, np.float64(-1367.7), 2529.0),
            (-573.0, np.float64(-1368.3), 2529.0), (-544.0, np.float64(-1368.8), 2529.0), (-515.0, np.float64(-1369.3), 2529.0), (-486.0, np.float64(-1369.7), 2529.0), (-457.0, np.float64(-1369.9), 2529.0), (-428.0, np.float64(-1370.0), 2529.0),
            (-399.0, np.float64(-1370.0), 2529.0), (-376.0, np.float64(-1368.2), 2529.0),
            ],                                              # montante di coda e fianco sinistro del bagagliaio, dietro i rivestimenti
    "G10": [(-1270.0, -746.0, 1038.0), (-1269.5, -778.0, 1039.8), (-1268.9, -809.9, 1041.3), (-1268.1, -841.8, 1042.1), (-1267.0, -873.4, 1042.1), (-1265.5, -904.9, 1041.0),
            (-1263.7, -936.2, 1038.7), (-1261.5, -967.4, 1035.4), (-1259.1, -998.4, 1031.2), (-1256.3, -1029.3, 1026.3), (-1253.4, -1060.1, 1020.7), (-1250.1, -1091.0, 1014.4),
            (-1246.2, -1122.1, 1007.7), (-1242.1, -1153.6, 1001.8), (-1238.1, -1185.2, 995.9), (-1234.0, -1216.7, 990.0), (-1214.4, -1230.1, 970.5), (-1193.9, -1240.7, 941.0),
            (-1173.4, -1251.0, 911.0), (-1152.9, -1260.8, 878.5), (-1132.4, -1270.0, 875.8), (-1111.9, -1278.6, 848.8), (-1091.5, -1286.5, 822.0), (-1071.1, -1293.8, 795.1),
            (-1050.7, -1300.4, 768.1), (-1030.3, -1306.6, 741.2), (-1010.0, -1312.3, 714.3), (-989.6, -1317.7, 687.3), (-969.2, -1322.8, 660.2), (-948.9, -1327.7, 633.3),
            (-928.5, -1333.0, 619.0), (-908.1, -1337.1, 602.2), (-888.1, -1354.1, 578.6), (-864.2, -1367.2, 561.7), (-829.6, -1367.8, 557.4), (-794.6, -1368.1, 553.7),
            (-759.5, -1368.0, 550.5), (-724.0, -1367.5, 548.2), (-688.6, -1366.9, 545.9), (-653.2, -1366.4, 543.5), (-617.8, -1365.8, 541.2), (-584.2, -1364.2, 540.7),
            (-562.0, -1364.2, 546.0)],
}

# Cavo -> rami (porta, fili), dal primo (la sorgente) in poi. "massa X" = occhiello, "+"/"-" = polo, gli altri sono i capicorda di blender/elettrico.py.
CABLAGGI = {
    "cavo_positivo": (5.5, ["+", ("contatto", 1), ("B1 +", 1)]),
    "cavo_alternatore": (4.5, ["contatto alternatore", ("B+", 1)]),
    "cavo_massa": (5.5, ["-", ("massa C3", 1), ("massa C2", 1)]),
    "cablaggio_motore": (None, ["M10 B", ("A30", 3), ("N70 4", 2), ("N70 3", 2), ("N70 2", 2), ("N70 1", 2), ("K46", 2), ("K47", 3), ("K36", 2), ("K43", 4), ("K56", 3), ("N74", 4), ("K50", 2), ("K30", 1), ("K17", 4), ("K18", 4), ("L10", 2)]),
    "cablaggio_anteriore": (None, ["B1 X", ("M10 A", 14), ("massa C60", 3), ("M50", 14), ("F11 a", 3), ("F11 b", 2), ("N22", 2), ("F10 b", 2), ("F10 a", 3), ("N30", 2), ("N12", 3), ("K70 dx", 2), ("K70 sx", 2), ("A20 50", 1), ("A10 D", 1), ("I20", 2), ("N15", 4)]),
    "cablaggio_plancia": (None, ["M1 A", ("B1 Y", 16), ("H1", 5), ("H5", 10), ("E50", 8), ("I30", 2), ("M86", 6), ("massa C15", 3), ("N85", 2), ("O30", 4), ("H80", 5), ("massa C16", 3)]),
    "cablaggio_fendinebbia": (None, ["B1 Z", ("F16", 2), ("F15", 2), ("massa C11", 2)]),
    "cablaggio_frecce": (None, ["M1 F", ("PTL", 14), ("F21", 2), ("F20", 2)]),
    "cablaggio_posteriore": (None, ["M1 C", ("I50", 3), ("I40", 1), ("N40", 4), ("massa C30", 2), ("K72 dx", 2), ("K72 sx", 2), ("F31", 6), ("F30", 6), ("G40", 2)]),      # questi tre in quest'ordine: gli altri chiudono la strada
    "cablaggio_porte": (None, ["M1 M", ("D30", 8), ("H42", 3), ("H90", 2), ("massa C20", 5), ("D31", 6), ("H43", 3), ("D35", 4), ("D36", 4), ("G10", 3), ("P50", 3)]),
}


def raggio(fili):
    """Un fascio si allarga con la radice del numero di fili."""
    return round(max(2.2, 1.25 * np.sqrt(fili) + 0.6), 2)


def cella(p):
    return np.clip(((np.asarray(p, float) - INIZIO) / H).astype(int), 0, FORMA - 1)


def centro(c):
    return INIZIO + (np.asarray(c) + 0.5) * H


def segna(griglia, m):
    v, f = np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)
    t = trimesh.Trimesh(v, f, process=False)
    p = np.vstack([trimesh.sample.sample_surface(t, int(t.area / 14) + 100, seed=1)[0], v])
    p = p[((p > INIZIO) & (p < FINE)).all(1)]
    griglia[tuple(cella(p).T)] = True


class Spazio:
    def __init__(self, da_stendere):
        pieni = {**E.vicini(), **E.montati(senza=da_stendere), **E.in_moto(), **{f"{v} {k}": x for v in (-1.0, 1.0) for k, x in abitacolo(("interni",), sedili=v).items() if k.startswith("sedile_ant")}, **{k: x for k, x in abitacolo().items() if not k.startswith("tappeto")}}      # il tappeto si posa sopra i cavi
        base, gruppi = np.zeros(FORMA, bool), {}
        for k, m in pieni.items():
            mesh = m.to_mesh()
            segna(base, mesh)
            for n, d in VUOTO.items():
                if d and k.replace("motore ", "").replace("dietro ", "").replace("acqua ", "").replace("scarico ", "").replace("benzina ", "").replace("aria ", "").startswith(n):
                    segna(gruppi.setdefault(d, np.zeros(FORMA, bool)), mesh)
        passo = np.linspace(0, 1, 9)
        for d in E.PORTE.values():                                       # le spine volanti occupano posto
            a = np.array(d["spina"], float)
            for i in passo:
                for j in passo:
                    for k in passo:
                        base[tuple(cella(a[0] + (a[4] - a[0]) * i + (a[2] - a[0]) * j + (a[1] - a[0]) * k))] = True
        self.pieno, self.vietato = base, np.zeros(FORMA, bool)
        for d, g in gruppi.items():
            self.vietato |= distance_transform_edt(~g) * H < d
        for a, b in RISERVATE.values():
            i, j = cella(a), cella(b)
            self.vietato[i[0]:j[0], i[1]:j[1], i[2]:j[2]] = True
        muro = np.zeros(FORMA, bool)
        z = cella((0, 0, PARATIA))[2]
        muro[:, :, z - 1:z + 1] = True
        for x, y in PASSAGGI:
            i = cella((x, y, 0))
            muro[i[0] - 2:i[0] + 3, i[1] - 2:i[1] + 3] = False
        muro[cella((60, 0, 0))[0], :, z:] = True                       # pavimento
        for y in (-1290.0, -66.0):                                       # fori per i sensori ABS posteriori
            i = cella((60, y, 2180))
            muro[i[0], i[1] - 3:i[1] + 4, i[2] - 3:i[2] + 4] = False
        self.vietato |= muro
        self.misura()

    def misura(self):
        self.dist = distance_transform_edt(~self.pieno) * H

    def aggiungi(self, punti):
        self.pieno[tuple(cella(punti).T)] = True
        self.misura()

    def lontano(self, p):
        return map_coordinates(self.dist, ((np.asarray(p) - INIZIO) / H - 0.5).T, order=1, mode="nearest")

    def permesso(self, p):
        return ~self.vietato[tuple(cella(p).T)]

    def percorso(self, da, verso, luce):
        """Dal punto `da` alla cella piu' comoda tra quelle di `verso`."""
        costo = np.where((self.dist >= luce) & ~self.vietato, 1.0 + 1.5 * np.clip((self.dist - luce) / GRAFFA, 0, 1.5), np.inf)
        for q in [da, *verso]:
            i = cella(q)
            zona = tuple(slice(max(a - 1, 0), a + 2) for a in i)
            costo[zona] = np.minimum(costo[zona], 8.0)
        m = MCP_Geometric(costo)
        fini = [tuple(cella(q)) for q in verso]
        spesa, _ = m.find_costs([tuple(cella(da))], fini, find_all_ends=False)
        k = int(np.argmin([spesa[f] for f in fini]))
        if not np.isfinite(spesa[fini[k]]):
            return None, None
        return np.array([centro(c) for c in m.traceback(fini[k])]), k

    def liscia(self, p, luce, giri=150):
        """Ammorbidisce senza avvicinarsi ai pezzi piu' di `luce` e senza entrare nelle zone vietate. I due capi (3 punti) stanno fermi."""
        p = ricampiona(p)
        for _ in range(giri):
            q = p.copy()
            q[2:-1] = p[2:-1] * 0.4 + (p[1:-2] + p[3:]) * 0.3 if len(p) > 4 else p[2:-1]
            buono = (self.lontano(q) >= np.minimum(luce, self.lontano(p))) & (self.permesso(q) | ~self.permesso(p))
            buono[:2] = buono[-1:] = False
            p = np.where(buono[:, None], q, p)
        return p


def ricampiona(p, passo=9.0):
    p = np.asarray(p, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(3, int(s[-1] / passo) + 1))
    return np.stack([np.interp(t, s, p[:, i]) for i in range(3)], 1)


def estremo(nome):
    """Punto e verso di uscita di un capo."""
    if nome in E.PORTE:
        return [np.array(c, float) for c in E.PORTE[nome]["cavo"]]
    if nome.startswith("massa "):
        return [np.array(c, float) for c in E.MASSE[nome[6:]]["cavo"]]
    return [np.array(c, float) for c in E.DATI["capi"][nome]]


def stendi(spazio, nome, r_fisso, capi):
    """Albero: linee = [(punti dalla sorgente in la')]. Ogni ramo si attacca a un punto del fascio gia' steso."""
    inizio, verso = estremo(capi[0])
    radice = np.array([inizio, inizio + verso * 12, inizio + verso * 24])
    rami = []                            # (capo, fili, punti dal capo al fascio)
    fascio = [radice[-1]]
    tutti = sum(f for _, f in capi[1:])
    for capo, fili in capi[1:]:
        r = r_fisso or raggio(fili if rami else tutti)
        p, v = estremo(capo)
        testa = np.array([p, p + v * 10, p + v * 20])
        guida = np.array(GUIDE.get(capo, []), float).reshape(-1, 3)
        if len(guida):
            testa = guida[-3:]
        via = None
        for l in (r + 9, r + 7, r + 5, r + 3.5):
            via, k = spazio.percorso(testa[-1], fascio, l)
            if via is not None:
                break
        if via is None:
            raise RuntimeError(f"{nome}: nessuna strada per {capo}")
        linea = np.vstack([testa, via[1:-1], [fascio[k]]])
        linea = spazio.liscia(linea, l)
        linea[0], linea[-1] = testa[0], fascio[k]
        if len(guida):
            linea = np.vstack([[p], ricampiona(guida[:-2])[:-1], linea])
        rami.append((capo, fili, linea))
        fascio += [q for q in linea[2:-1]]
    return radice, rami


def taglia(radice, rami):
    """Divide i rami nei punti di innesto e conta i fili di ogni tratto."""
    figli = {i: [] for i in range(-1, len(rami))}
    attacco = []
    for i, (_, _, l) in enumerate(rami):
        fine, dove = l[-1], (-1, len(radice) - 1)
        for j in range(i):
            d = np.linalg.norm(rami[j][2] - fine, axis=1)
            if d.min() < 1e-6:
                dove = (j, int(d.argmin()))
                break
        attacco.append(dove)
        figli[dove[0]].append((dove[1], i))
    totale = {}

    def fili(i):
        if i not in totale:
            totale[i] = rami[i][1] + sum(fili(k) for _, k in figli[i])
        return totale[i]

    tratti, di_chi = [], {}
    for i, (capo, n, l) in enumerate(rami):
        tagli = sorted({0, len(l) - 1} | {k for k, _ in figli[i]})
        for a, b in zip(tagli, tagli[1:]):
            passano = n + sum(fili(k) for q, k in figli[i] if q <= a)
            di_chi[i, a] = len(tratti)
            tratti.append({"nome": f"tratto_{len(tratti)}", "fili": int(passano), "punti": l[a:b + 1]})
    di_chi["radice"] = len(tratti)
    tratti.append({"nome": f"tratto_{len(tratti)}", "fili": int(sum(fili(i) for _, i in figli[-1])), "punti": radice})
    strade = {}
    for i, (capo, _, _) in enumerate(rami):
        strada, j, da = [], i, 0
        while j != -1:
            strada += [t for k, t in di_chi.items() if k != "radice" and k[0] == j and k[1] >= da]
            j, da = attacco[j]
        strade[capo] = sorted(strada + [di_chi["radice"]])
    return tratti, strade


def main():
    scelti = sys.argv[1:] or list(CABLAGGI)
    s, file = Spazio(scelti), E.GAME / "dati/percorsi_elettrici.json"
    out = {} if len(scelti) == len(CABLAGGI) else json.loads(file.read_text(encoding="utf-8"))["cablaggi"]
    for nome in scelti:
        r, capi = CABLAGGI[nome]
        radice, rami = stendi(s, nome, r, capi)
        tratti, strade = taglia(radice, rami)
        for t in tratti:
            t["raggio"] = r or raggio(t["fili"])
            c = ricampiona(t["punti"], 4.0)
            for d in np.vstack([np.eye(3), -np.eye(3)]) * t["raggio"]:     # anche la pelle del fascio, non solo l'asse
                s.pieno[tuple(cella(c + d).T)] = True
        s.misura()
        lung = sum(np.linalg.norm(np.diff(t["punti"], axis=0), axis=1).sum() for t in tratti)
        tutti = [capi[0]] + [c for c, _ in capi[1:]]
        out[nome] = {"sorgente": capi[0], "porte": [c for c in tutti if c in E.PORTE], "masse": [c[6:] for c in tutti if c.startswith("massa ")], "lunghezza": round(float(lung), 1),
                     "strade": strade, "tratti": [{"nome": t["nome"], "fili": t["fili"], "raggio": t["raggio"], "punti": [[round(float(c), 2) for c in p] for p in t["punti"]]} for t in tratti]}
        print(f"{nome}: {len(tratti)} tratti, {lung / 1000:.2f} m, raggio massimo {max(t['raggio'] for t in tratti)} mm")
    testo = '{\n"nota": "Scritto da strumenti/percorsi_elettrici.py: non modificare a mano. mm, coordinate dell\'auto.",\n"cablaggi": {\n'
    testo += ",\n".join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in out.items()) + "\n}\n}\n"
    file.write_text(testo, encoding="utf-8")


if __name__ == "__main__":
    main()
