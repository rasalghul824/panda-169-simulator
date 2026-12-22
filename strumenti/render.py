"""Render di controllo: python3 strumenti/render.py <id_parte>"""
import importlib
import math
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RADICE / "blender"), str(RADICE / "blender" / "parti")]
import comune  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

ID = sys.argv[1]
modulo = importlib.import_module(ID)
comune.scena_vuota()
sc = bpy.context.scene
varianti = list(comune.carica(ID)["varianti"])
modulo.crea(varianti[0])
passo = max(bpy.context.object.dimensions) * 1.125
riga = bpy.context.object.dimensions.y * 1.04
comune.scena_vuota()
sc = bpy.context.scene
# In alto il lato ruota, in basso il lato interno: una colonna per variante.
for i, v in enumerate(varianti):
    for retro in (False, True):
        o = modulo.crea(v)
        o.rotation_euler = (math.radians(62 if not retro else -118), 0, math.radians(28))
        o.location = ((i - (len(varianti) - 1) / 2) * passo, 0, -riga / 2 if retro else riga / 2)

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
cam.data.type, cam.data.ortho_scale = "ORTHO", len(varianti) * passo * 1.037
cam.location, cam.rotation_euler = (0, -1.5, 0), (math.radians(90), 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising = 48, True
sc.render.resolution_x, sc.render.resolution_y = 550 * len(varianti), round(550 / 1.037 * riga * 2.1 / passo)
sc.view_settings.view_transform = "AgX"
sc.render.filepath = str(RADICE / "docs" / "img" / f"{ID}_render.png")
bpy.ops.render.render(write_still=True)
