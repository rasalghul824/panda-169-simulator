"""Render di controllo: python3 strumenti/render.py <id_parte>"""
import importlib
import math
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RADICE / "blender"), str(RADICE / "blender" / "parti")]
import comune  # noqa: E402
import bpy  # noqa: E402
from mathutils import Euler, Vector  # noqa: E402

ID = sys.argv[1]
modulo = importlib.import_module(ID)
comune.scena_vuota()
sc = bpy.context.scene
varianti = list(comune.carica(ID)["varianti"])
# In alto la vista davanti, in basso quella dietro: una colonna per variante.
griglia, largo, riga = [], 0, 0
for i, v in enumerate(varianti):
    for retro in (False, True):
        o = modulo.crea(v)
        r = Euler((math.radians(-118 if retro else 62), 0, math.radians(28))).to_matrix()
        p = [r @ x.co for x in o.data.vertices]
        lo, hi = [Vector(f(c) for c in zip(*p)) for f in (min, max)]
        largo, riga = max(largo, hi.x - lo.x), max(riga, hi.z - lo.z)
        griglia.append((o, r, (lo + hi) / 2, i, retro))
passo, riga = largo * 1.08, riga * 1.08
for o, r, centro, i, retro in griglia:
    o.rotation_euler = r.to_euler()
    o.location = Vector(((i - (len(varianti) - 1) / 2) * passo, 0, -riga / 2 if retro else riga / 2)) - centro

mondo = bpy.data.worlds.new("w")
mondo.use_nodes = True
mondo.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.34, 0.37, 1)
sc.world = mondo
for pos, energia, lato in (((-0.6, -0.8, 0.8), 14, 0.5), ((0.9, -0.5, 0.2), 8, 0.3), ((0, 0.7, 0.9), 12, 0.6)):
    k = passo / 0.27
    pos, energia, lato = tuple(c * k for c in pos), energia * k * k, lato * k
    l = bpy.data.lights.new("l", "AREA")
    l.energy, l.size = energia, lato
    lo = bpy.data.objects.new("l", l)
    lo.location = pos
    lo.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(lo)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.type, cam.data.ortho_scale = "ORTHO", max(len(varianti) * passo, 2 * riga)
cam.location, cam.rotation_euler = (0, -1.5, 0), (math.radians(90), 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising = 48, True
sc.render.resolution_x, sc.render.resolution_y = 550 * len(varianti), round(550 * riga * 2 / passo)
sc.view_settings.view_transform = "AgX"
sc.render.filepath = str(RADICE / "docs" / "img" / f"{ID}_render.png")
bpy.ops.render.render(write_still=True)
