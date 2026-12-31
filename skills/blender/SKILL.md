---
name: blender
description: Builds, checks, renders, and exports 3D assets with Blender 5 through Python scripts or a live Blender MCP connection. Use for bpy scripts, .blend files, procedural modeling, modifiers, geometry nodes, materials, UVs, texture baking, rigging and keyframes, Cycles and EEVEE renders, turntables and preview images, mesh cleanup and audits, triangle budgets, LODs, and exporting glTF, FBX, USD or STL to Unreal, Unity, Godot, Roblox or the web. Also use when a script written for Blender 4 fails in 5.x, when an exported model arrives rotated, mirrored, 100 times too large or without shape keys, or when setting up the Blender MCP server.
compatibility: Agent Skills format. Scripts need Python 3.9+ on the host and Blender 5.1+. Tested with the bpy module of Blender 5.2 LTS and 5.3 on Linux.
---

# Blender

An operating model for agent-driven Blender 5 work: which channel to use, what changed in the
Python API, how to look at the result, and how to hand an asset to a game engine without surprises.

**Most Blender code online is for 4.x or older and breaks.** Print `bpy.app.version_string` first
and read [the Python API notes](references/python-api.md) before writing a script.

## Pick the channel

| Need | Channel |
|---|---|
| A repeatable asset, an export, a render, a batch over many files | A script in the repo, run by `scripts/bl.py` |
| Look development beside a person, a question about the open file | The Blender MCP server |
| A shape that depends on parameters, scatter, panels | Geometry nodes or modifiers built by a script |
| Sculpting, hand-placed detail, taste | A person. Ask for a specific change |
| A mechanical part with tolerances | A CAD tool; Blender for the render |

Prefer the script. It can be reviewed, compared and run again; a chain of live edits cannot.

## Start of every session

1. `python scripts/bl.py env` lists the installed versions. Agree on one. A file saved in a newer
   version may lose data when opened in an older one.
2. For an existing file, work on a copy, or commit it first.
3. Settle the target before modeling: engine, triangle and texture budget, real size in metres,
   origin, facing.
4. With MCP: read the scene before changing it. See [live control](references/live-mcp.md).

## The loop

1. Write a script that builds the asset from an empty scene and saves the `.blend`.
2. Run it: `python scripts/bl.py run build_crate.py`.
3. Audit: `python scripts/bl.py run scripts/in_blender/audit_asset.py --blend crate.blend -- --max-tris 5000`.
4. Look: `python scripts/bl.py run scripts/in_blender/render_views.py --blend crate.blend -- --out previews`,
   then read the images. Use `--clay` to judge the shape without materials.
5. Fix the worst problem and repeat from step 1. Do not patch the output by hand.
6. Export: `python scripts/bl.py run scripts/in_blender/export_asset.py --blend crate.blend -- --target godot --out export/crate.glb`.
7. Import it in the engine and check size, facing, normals and collision there.

## Conventions

- Metres, scene unit scale 1, Z up, front of the model facing -Y.
- Rotation and scale applied on every mesh before export.
- Origin where the object is placed: the feet of a character, the bottom centre of a prop, the
  hinge of a door.
- Meaningful names for objects, meshes, materials and actions. They become file and node names.
- Modifiers stay live in the `.blend`; the exporter applies them.
- One collection for each exported asset. Helpers go into a collection with rendering turned off.

## Definition of done

1. The build script runs from an empty scene with exit code 0.
2. The audit reports no errors, and each warning was read.
3. Four preview renders were read, not only written.
4. The export was opened in the target engine, or the report says that it was not.
5. The script, the `.blend` and the export are committed (binaries in Git LFS), with the source and
   licence of every third-party texture or model.

## Reference routing

- [Python API](references/python-api.md): what changed from 4.x to 5.2 and 5.3, data access versus
  operators, context, actions and keyframes, materials, geometry nodes, evaluated meshes.
- [Live control](references/live-mcp.md): the official Blender Lab MCP server, its tools, ports,
  two versions side by side, safety, the edit loop.
- [Game assets](references/game-assets.md): export settings and what the files really contain, for
  Godot, Unity, Unreal, Roblox and the web; shape keys, rigs, LODs, collision, textures.
- [Rendering and baking](references/rendering-and-baking.md): Cycles and EEVEE headless, devices,
  color, baking, animation output.

For the engine side, use the `godot`, `unity`, `unreal-engine` or `roblox-games` skill.

## Scripts

Run these; there is no need to read them first. Each prints `--help`.

- `scripts/bl.py env|run`: finds Blender and runs a script headless, with factory settings, a
  timeout, and a failing exit code when Python fails.
- `scripts/in_blender/audit_asset.py`: triangle count, mirrored or unapplied scale, missing UVs,
  flipped and zero-area faces, loose geometry, missing image files. Changes nothing.
- `scripts/in_blender/render_views.py`: front, side, back and three-quarter views. Needs no GPU or
  display.
- `scripts/in_blender/export_asset.py`: exports for `godot`, `web`, `roblox`, `unity` or `unreal`,
  and stops when shape keys would be lost.

## Gotchas

- `blender --background --python x.py` exits with 0 when the script raises. `--python-exit-code 1`
  fixes that, but only when it stands **before** `--python`. `bl.py` does both.
- Applying modifiers on export removes shape keys without an error. Only an Armature modifier is
  safe. This is true for glTF and FBX.
- Properties read right after a change can be stale. Call `bpy.context.view_layer.update()` before
  reading `matrix_world` or `dimensions`.
- Blender renames on collision: a second `Crate` becomes `Crate.001`. Keep the returned object
  rather than looking it up by name.
- Data without a user is not saved. An action, material or mesh that nothing uses is gone after
  reopening the file. Set `use_fake_user = True` to keep it.
- Relative paths that start with `//` resolve only in a saved file. Save first.
- A new object is invisible until it is linked to a collection in the scene.
- Changing a mesh that several objects share changes all of them. Copy it with `obj.data.copy()`.
- Angles in Python are radians.
