# Python API

## Contents

- What changed
- Data access over operators
- Context
- Actions and keyframes
- Materials
- Geometry nodes
- Evaluated meshes
- Script skeleton

## What changed

These fail in both 5.2 and 5.3.

| 4.x | 5.x |
|---|---|
| `action.fcurves` | Removed. Use a slot and channelbag, below |
| `scene.render.engine = "BLENDER_EEVEE_NEXT"` | `"BLENDER_EEVEE"` |
| `scene.node_tree` | `scene.compositing_node_group` |
| `mesh.use_auto_smooth` | `bpy.ops.object.shade_auto_smooth()` |
| `modifier["Socket_2"] = 1.0` | `modifier.properties.inputs.Socket_2.value = 1.0` |
| Principled inputs `Emission`, `Specular` | `Emission Color`, `Specular IOR Level` |

`Material.use_nodes` still exists and gives a deprecation warning. New materials already have nodes,
so do not set it.

From 5.2 to 5.3, for scripts that support both:

- glTF export lost `export_image_add_webp`, `export_image_webp_fallback` and
  `at_collection_center`. It gained `export_use_ktx_compression`, `export_compressed_images_type`,
  `export_image_add_compressed_images`, `export_pointclouds` and `collection_center_mode`. An
  unknown argument raises `TypeError`.
- FBX, OBJ, STL and USD export arguments are the same.
- New operators: `wm.spz_import` for Gaussian splats and `wm.otio_import`.
- Vulkan is the default backend on Windows and Linux.

Check for a feature rather than a version where possible:

```python
import bpy

known = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
options = {"export_use_ktx_compression": True} if "export_use_ktx_compression" in known else {}
```

## Data access over operators

Operators act like a person clicking: they need the right mode, selection and window. Direct data
access does not. Build with `bpy.data` and `bmesh`, and keep `bpy.ops` for what exists only there
(import, export, bake, render, UV unwrap).

```python
import bmesh
import bpy


def add_box(name, size, collection):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")  # calc_uvs fills an existing layer only.
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


box = add_box("Crate", (1.0, 1.0, 1.0), bpy.context.scene.collection)
bevel = box.modifiers.new("Bevel", "BEVEL")
bevel.width = 0.02
bevel.segments = 2
```

For large meshes use `mesh.from_pydata()` or `foreach_set()`, not one operator call per vertex.

## Context

An operator that reports `context is incorrect` needs an override:

```python
import bpy

mesh = bpy.data.meshes.new("Part")
mesh.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)])
obj = bpy.data.objects.new("Part", mesh)
bpy.context.scene.collection.objects.link(obj)
obj.scale = (2.0, 2.0, 2.0)

with bpy.context.temp_override(active_object=obj, object=obj, selected_objects=[obj],
                               selected_editable_objects=[obj]):
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
assert tuple(obj.scale) == (1.0, 1.0, 1.0)
```

There is no window in background mode. Operators that need a viewport do not work there.

## Actions and keyframes

`keyframe_insert()` works as before and creates the action, slot and layer itself. Prefer it.

```python
import bpy

obj = bpy.data.objects.new("Mover", None)
bpy.context.scene.collection.objects.link(obj)
obj.keyframe_insert("location", frame=1)
obj.location.x = 3.0
obj.keyframe_insert("location", frame=24)
obj.animation_data.action.name = "move-loop"
```

For direct access to curves, go through the slot:

```python
import bpy
from bpy_extras import anim_utils

obj = bpy.data.objects.new("Lift", None)
bpy.context.scene.collection.objects.link(obj)
data = obj.animation_data_create()
data.action = bpy.data.actions.new("Lift")
data.action_slot = data.action.slots.new(id_type="OBJECT", name=obj.name)
bag = anim_utils.action_ensure_channelbag_for_slot(data.action, data.action_slot)
curve = bag.fcurves.new("location", index=2)
for frame, height in ((1, 0.0), (24, 2.0)):
    curve.keyframe_points.insert(frame, height).interpolation = "LINEAR"
```

An action assigned without a slot does nothing.

## Materials

Find nodes by type, not by name: names are translated in a localized Blender.

```python
import bpy


def material(name, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name)
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


rust = material("Rust", (0.45, 0.16, 0.06), roughness=0.85)
```

Color values are linear, not sRGB. Convert a hex color channel by channel: `c / 12.92` when
`c <= 0.04045`, otherwise `((c + 0.055) / 1.055) ** 2.4`.

## Geometry nodes

```python
import bpy

group = bpy.data.node_groups.new("Grow", "GeometryNodeTree")
group.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
offset = group.interface.new_socket("Offset", in_out="INPUT", socket_type="NodeSocketVector")
group.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
start = group.nodes.new("NodeGroupInput")
end = group.nodes.new("NodeGroupOutput")
move = group.nodes.new("GeometryNodeTransform")
group.links.new(start.outputs["Geometry"], move.inputs["Geometry"])
group.links.new(start.outputs["Offset"], move.inputs["Translation"])
group.links.new(move.outputs["Geometry"], end.inputs["Geometry"])

mesh = bpy.data.meshes.new("Dot")
mesh.from_pydata([(0, 0, 0)], [], [])
obj = bpy.data.objects.new("Dot", mesh)
bpy.context.scene.collection.objects.link(obj)
modifier = obj.modifiers.new("Grow", "NODES")
modifier.node_group = group
getattr(modifier.properties.inputs, offset.identifier).value = (0.0, 0.0, 2.0)
```

Use the socket's `identifier`, not its label. The interface may differ between versions, so read
the result back from the evaluated mesh.

## Evaluated meshes

`obj.data` is the mesh before modifiers. For the final one:

```python
import bpy

mesh = bpy.data.meshes.new("Plate")
mesh.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
obj = bpy.data.objects.new("Plate", mesh)
bpy.context.scene.collection.objects.link(obj)
obj.modifiers.new("Thick", "SOLIDIFY").thickness = 0.1

evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
final = evaluated.to_mesh()
assert len(final.polygons) == 6 and len(obj.data.polygons) == 1
evaluated.to_mesh_clear()
```

## Script skeleton

```python
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)

# Build here.

out = args[0] if args else "/tmp/asset.blend"
bpy.ops.wm.save_as_mainfile(filepath=out)
print("OK", bpy.app.version_string, out)
```

Seed every random generator, so that the same script gives the same asset. Through MCP, leave out
`read_factory_settings()`: it is blocked there and would drop the open file.
