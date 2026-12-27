"""Check the meshes of the open .blend for problems that break in a game engine.

    python bl.py run in_blender/audit_asset.py --blend crate.blend -- [--max-tris N]
        [--max-materials N] [--collection NAME] [--no-uv-check]

Changes nothing. Exits with 1 when it finds an error. Warnings do not fail it.
"""

import argparse
import os
import sys

import bmesh
import bpy


def script_args():
    parser = argparse.ArgumentParser(prog="audit_asset")
    parser.add_argument("--max-tris", type=int, help="limit for each object")
    parser.add_argument("--max-materials", type=int, default=4)
    parser.add_argument("--collection")
    parser.add_argument("--no-uv-check", action="store_true")
    argv = sys.argv
    return parser.parse_args(argv[argv.index("--") + 1:] if "--" in argv else [])


def audit(obj, depsgraph, args):
    """Return (triangle count, errors, warnings) for the evaluated mesh."""
    errors, warnings = [], []
    if any(abs(s - 1) > 1e-4 for s in obj.scale):
        message = "scale is %.3g, %.3g, %.3g" % tuple(obj.scale)
        if obj.matrix_world.determinant() < 0:
            errors.append(message + ": mirrored. Apply it and recalculate the normals")
        else:
            warnings.append(message + ": apply it")
    if len(obj.material_slots) > args.max_materials:
        warnings.append(f"{len(obj.material_slots)} materials, one draw call each")
    if any(slot.material is None for slot in obj.material_slots):
        warnings.append("empty material slot")
    if not obj.material_slots:
        warnings.append("no material")

    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    tris = len(mesh.loop_triangles) or sum(len(p.vertices) - 2 for p in mesh.polygons)
    if tris == 0:
        errors.append("no faces")
    if args.max_tris and tris > args.max_tris:
        errors.append(f"{tris} triangles, limit is {args.max_tris}")
    if not mesh.uv_layers and not args.no_uv_check:
        errors.append("no UV map: textures and tangents will be wrong")

    bm = bmesh.new()
    bm.from_mesh(mesh)
    counts = {
        "loose vertices": sum(not v.link_edges for v in bm.verts),
        "edges with no face": sum(not e.link_faces for e in bm.edges),
        "zero-area faces": sum(f.calc_area() < 1e-10 for f in bm.faces),
        "edges shared by three or more faces": sum(len(e.link_faces) > 2 for e in bm.edges),
        "edges whose faces point opposite ways": sum(
            len(e.link_faces) == 2 and not e.is_contiguous for e in bm.edges),
        "n-gons": sum(len(f.verts) > 4 for f in bm.faces),
    }
    bm.free()
    evaluated.to_mesh_clear()
    for name, count in counts.items():
        if count:
            target = errors if "opposite" in name else warnings
            target.append(f"{count} {name}")
    return tris, errors, warnings


def main():
    args = script_args()
    objects = (bpy.data.collections[args.collection].all_objects if args.collection
               else bpy.context.scene.objects)
    meshes = [o for o in objects if o.type == "MESH" and not o.hide_render]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    unit = bpy.context.scene.unit_settings.scale_length
    failed = not meshes
    if not meshes:
        print("ERROR no visible meshes")
    if abs(unit - 1) > 1e-6:
        print(f"WARN  scene unit scale is {unit:g}, not 1: exporters treat it differently")
    total = 0
    for obj in sorted(meshes, key=lambda o: o.name):
        tris, errors, warnings = audit(obj, depsgraph, args)
        total += tris
        size = " x ".join(f"{d:.3g}" for d in obj.dimensions)
        print(f"{obj.name}: {tris} tris, {size} m")
        for text in errors:
            print("  ERROR", text)
        for text in warnings:
            print("  WARN ", text)
        failed = failed or bool(errors)
    for image in bpy.data.images:
        path = bpy.path.abspath(image.filepath)
        if image.source == "FILE" and not image.packed_file and not os.path.exists(path):
            print("ERROR missing image:", image.name, path)
            failed = True
    print(f"{len(meshes)} meshes, {total} tris, {'FAILED' if failed else 'ok'}")
    sys.stdout.flush()
    if failed:
        raise SystemExit(1)


main()
