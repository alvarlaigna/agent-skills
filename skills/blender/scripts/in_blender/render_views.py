"""Render the open .blend from four sides, so an agent can look at the asset.

    python bl.py run in_blender/render_views.py --blend crate.blend -- --out previews
        [--size 512] [--samples 32] [--clay]

Uses Cycles on the CPU, which needs no display or GPU. Adds its own camera and
light, and does not save the .blend. --clay hides materials to show the shape.
"""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

# Direction from the asset to the camera. The front of a model faces -Y.
VIEWS = {
    "front": (0, -1, 0.15),
    "side": (1, 0, 0.15),
    "back": (0, 1, 0.15),
    "three_quarter": (0.8, -1, 0.7),
}


def script_args():
    parser = argparse.ArgumentParser(prog="render_views")
    parser.add_argument("--out", required=True, help="folder")
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--clay", action="store_true")
    argv = sys.argv
    return parser.parse_args(argv[argv.index("--") + 1:] if "--" in argv else [])


def bounds(depsgraph):
    points = [o.matrix_world @ Vector(corner) for o in bpy.context.scene.objects
              if o.type == "MESH" and not o.hide_render
              for corner in o.evaluated_get(depsgraph).bound_box]
    if not points:
        raise SystemExit("ERROR no visible meshes")
    low = Vector(min(p[i] for p in points) for i in range(3))
    high = Vector(max(p[i] for p in points) for i in range(3))
    return (low + high) / 2, max((high - low).length / 2, 1e-3)


def main():
    args = script_args()
    scene = bpy.context.scene
    center, radius = bounds(bpy.context.evaluated_depsgraph_get())

    camera = bpy.data.objects.new("PreviewCamera", bpy.data.cameras.new("PreviewCamera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    distance = radius / math.sin(camera.data.angle / 2) * 1.05
    camera.data.clip_start = distance / 1000
    camera.data.clip_end = distance * 10

    light = bpy.data.objects.new("PreviewSun", bpy.data.lights.new("PreviewSun", "SUN"))
    light.data.energy = 3
    light.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(light)
    world = bpy.data.worlds.new("PreviewWorld")
    scene.world = world
    background = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if background:
        background.inputs["Color"].default_value = (0.35, 0.35, 0.35, 1)

    if args.clay:
        bpy.context.view_layer.material_override = bpy.data.materials.new("PreviewClay")

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    out = Path(args.out).resolve()
    for name, direction in VIEWS.items():
        offset = Vector(direction).normalized()
        camera.location = center + offset * distance
        camera.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("OK", scene.render.filepath)


main()
