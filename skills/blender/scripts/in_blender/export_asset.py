"""Export the open .blend, or one collection, with settings for a game engine.

    python bl.py run in_blender/export_asset.py --blend crate.blend -- --target godot
        --out export/crate.glb [--collection NAME] [--animations]

Targets: godot, web and roblox write .glb; unity and unreal write .fbx. The .blend
on disk is never saved, so modifiers stay editable.
"""

import argparse
import sys
from pathlib import Path

import bpy

EXTENSION = {"godot": ".glb", "web": ".glb", "roblox": ".glb", "unity": ".fbx", "unreal": ".fbx"}


def script_args():
    parser = argparse.ArgumentParser(prog="export_asset")
    parser.add_argument("--target", choices=sorted(EXTENSION), required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--collection")
    parser.add_argument("--animations", action="store_true")
    argv = sys.argv
    args = parser.parse_args(argv[argv.index("--") + 1:] if "--" in argv else [])
    if Path(args.out).suffix.lower() != EXTENSION[args.target]:
        parser.error(f"--out must end in {EXTENSION[args.target]} for {args.target}")
    return args


def select(collection):
    source = (bpy.data.collections[collection].all_objects if collection
              else bpy.context.scene.objects)
    in_view = bpy.context.view_layer.objects
    objects = [o for o in source if o.name in in_view and not o.hide_render and o.type in
               {"MESH", "ARMATURE", "EMPTY", "CURVE", "FONT", "SURFACE"}]
    for obj in in_view:
        obj.select_set(obj in objects)
    if not objects:
        raise SystemExit("ERROR nothing to export")
    return objects


def refuse_lossy_mix(objects):
    """Applying modifiers silently drops shape keys, so stop on that mix."""
    keyed = [o for o in objects if o.type == "MESH" and o.data.shape_keys]
    mixed = [o.name for o in keyed if any(m.type != "ARMATURE" for m in o.modifiers)]
    if mixed:
        raise SystemExit("ERROR shape keys and modifiers on the same object, the export "
                         f"would lose one of them: {', '.join(mixed)}")


def main():
    args = script_args()
    objects = select(args.collection)
    refuse_lossy_mix(objects)
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    rigged = any(o.type == "ARMATURE" for o in objects)

    if EXTENSION[args.target] == ".glb":
        # glTF is always metres and Y up. The exporter rotates the vertices.
        bpy.ops.export_scene.gltf(
            filepath=str(out), export_format="GLB", use_selection=True,
            export_apply=True, export_tangents=False, export_extras=True,
            export_animations=args.animations, export_cameras=False, export_lights=False)
    else:
        options = dict(
            filepath=str(out), use_selection=True, use_mesh_modifiers=True,
            mesh_smooth_type="FACE", add_leaf_bones=False, use_tspace=False,
            bake_anim=args.animations, bake_anim_use_all_actions=args.animations,
            bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0)
        if args.target == "unity":
            # Bakes the axis change into the vertices, so the transform is clean.
            # Blender marks this as broken with armatures and animation.
            options.update(apply_scale_options="FBX_SCALE_ALL",
                           bake_space_transform=not (rigged or args.animations))
        bpy.ops.export_scene.fbx(**options)

    if not out.is_file():
        raise SystemExit(f"ERROR {out} was not written")
    print(f"OK {out} {out.stat().st_size} bytes, {len(objects)} objects, "
          f"Blender {bpy.app.version_string}")


main()
