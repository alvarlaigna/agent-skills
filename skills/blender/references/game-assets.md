# Game assets

## Contents

- Before exporting
- Export settings
- What the files contain
- Shape keys and modifiers
- Rigs and animation
- Collision and sockets
- LODs and budgets
- Textures
- Notes for each engine
- Gaussian splats

## Before exporting

1. Apply rotation and scale. A mirrored object (negative scale) also needs its normals recalculated.
2. Run `audit_asset.py`. Give it the triangle limit.
3. Check that every mesh has UVs, and a second UV map when the engine bakes light into it.
4. Remove helpers from the export collection, or turn off their rendering.

## Export settings

`export_asset.py --target` uses these.

| Target | Format | Settings that matter |
|---|---|---|
| `godot`, `web`, `roblox` | `.glb` | `export_apply=True`, `export_yup=True` (default) |
| `unity`, static | `.fbx` | `apply_scale_options="FBX_SCALE_ALL"`, `bake_space_transform=True` |
| `unity`, rigged or animated | `.fbx` | The same without `bake_space_transform` |
| `unreal` | `.fbx` | Default axes and scale |
| all FBX | | `mesh_smooth_type="FACE"`, `add_leaf_bones=False`, `bake_anim_simplify_factor=0.0` |

Blender marks `bake_space_transform` as experimental and broken with armatures and animation.

## What the files contain

Measured with a 1 x 2 x 3 m mesh, the same in 5.2 and 5.3:

| Export | Vertices | Object transform | File unit |
|---|---|---|---|
| glTF | Turned to Y up, metres | None | Metres |
| FBX, defaults | As in Blender | -90 degrees on X, scale 100 | 1 cm |
| FBX, Unity settings, static | Turned to Y up | None | 1 m |

So "rotated by 90 degrees" and "100 times too large" are usually the FBX defaults meeting an
importer that does not resolve them. Fix the export settings, not the object in the engine.

## Shape keys and modifiers

`export_apply` (glTF) and `use_mesh_modifiers` (FBX) remove shape keys from any object with a
modifier other than Armature. No error is shown. Either apply those modifiers before adding shape
keys, or export without applying modifiers. `export_asset.py` stops on this mix.

## Rigs and animation

- One armature for each character, at the origin, with scale 1. Keep control and helper bones
  non-deforming, and leave them out of the export.
- Name bones with `.L` and `.R` for mirroring in Blender. Unreal and some retargeting tools replace
  the dot, so check their names after import.
- Limit weights to four bones for each vertex and normalize them, unless the engine is set up for
  more.
- One action for each clip. An action that nothing uses is not saved: give it a fake user or an NLA
  track. For Godot, end looping clips with `-loop`.
- Constraints and IK are baked on export. Check feet and hands in the engine, where simplification
  shows first.
- Unreal expects root motion on a root bone at the origin; decide on it before animating.

## Collision and sockets

| Engine | Collision by name | Attachment points |
|---|---|---|
| Godot | `Name-convcolonly`, `Name-colonly`, `Name-col` | Empties become `Node3D` |
| Unreal | `UCX_Name_01` convex, `UBX_` box, `USP_` sphere, `UCP_` capsule | Empties named `SOCKET_Name` |
| Unity | None built in: add colliders in the prefab | Empties become transforms |

Collision meshes must be closed and convex where the name says so. A few simple boxes beat one
detailed hull.

## LODs and budgets

- Godot, Unreal (Nanite or automatic LODs) and recent Unity versions can generate LODs. Make them by
  hand only for hero assets or when the result breaks the silhouette.
- For Unity's LOD groups, name the meshes `Name_LOD0`, `Name_LOD1` and so on.
- Count triangles after modifiers. `audit_asset.py` does.
- Materials cost more than triangles in many scenes: each one is a draw call. Share an atlas or a
  trim sheet across props.
- Set the budget from the target platform and test on it. Web and phones need far less than
  desktop.

## Textures

- Engines read a Principled shader whose inputs come straight from images. Procedural nodes, mixes
  and color ramps do not export: bake them first.
- glTF packs occlusion, roughness and metallic into the red, green and blue channels of one image.
- Normal maps: Blender, glTF, Godot and Unity use +Y (OpenGL); Unreal uses -Y (DirectX). Flip the
  green channel on import there.
- Color textures are sRGB; every other map is Non-Color.
- Use power-of-two sizes, and one texel density across a scene.

## Notes for each engine

- **Godot:** import settings, facing and all name suffixes are in the `godot` skill.
- **Unity:** Blender's front (-Y) arrives as +Z with the settings above. Check the first asset.
- **Unreal:** check scale and forward axis on the first import, then keep the settings in an import
  script. Nanite does not need hand-made LODs.
- **Roblox:** Studio imports `.fbx`, `.gltf`, `.glb` and `.obj`. One mesh is 20,000 triangles at most.
  Upload, `MeshId` and the engine path are in the `roblox-games` skill (`models.md`). Check the scale
  in studs on the first asset.
- **Web:** compress. `export_draco_mesh_compression_enable` or meshopt for geometry, WebP or KTX2
  for textures. The loader must have the matching decoder.

## Gaussian splats

Blender 5.3 imports splats from `.ply` and `.spz` files and renders them. It has no splat export, so
keep the original file for the engine.
