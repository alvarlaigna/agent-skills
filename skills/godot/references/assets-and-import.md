# Assets and import

## Contents

- Format
- Name suffixes
- Facing, scale and origin
- Import settings
- Animation
- Textures and audio
- Checking an import

## Format

Use glTF binary (`.glb`). It is always in metres with Y up, so size and rotation arrive clean. The
FBX importer also works, but an FBX exported with Blender's defaults arrives with a -90 degree
rotation and a scale of 100 on the node.

Godot can import `.blend` files directly when it knows where Blender is. Everyone who opens the
project, and the build server, then needs a compatible Blender. For shared projects, commit the
exported `.glb` and keep the `.blend` in a folder with a `.gdignore` file.

## Name suffixes

The importer reads the end of an object's name in the source file and removes it from the node.

| Suffix | Result |
|---|---|
| `-col` | Keeps the mesh and adds a `StaticBody3D` with an exact triangle shape |
| `-convcol` | The same with one convex shape |
| `-colonly` | Replaces the mesh with a `StaticBody3D` and a triangle shape |
| `-convcolonly` | Replaces the mesh with a `StaticBody3D` and a convex shape |
| `-rigid` | A `RigidBody3D` with a convex shape and the mesh |
| `-navmesh` | Replaces the mesh with a `NavigationRegion3D` |
| `-occ` | Keeps the mesh and adds an occluder |
| `-occonly` | Occluder only |
| `-vehicle`, `-wheel` | `VehicleBody3D`, `VehicleWheel3D` |
| `-noimp` | Not imported. For guides and reference objects |
| `-loop` on an animation | The animation loops |

- Triangle shapes are for static level geometry only. Moving bodies need convex or primitive shapes.
- For props, model a few simple boxes named `Something-convcolonly` beside the visible mesh. It is
  cheaper than `-col` and gives control over what the player touches.
- Empties become `Node3D`. Use them as sockets and spawn points: `Socket_Hand`, `Spawn_Enemy`.
- Characters get their body and capsule in Godot, not from a suffix.

## Facing, scale and origin

- A model that faces -Y in Blender faces +Z in Godot. That is the glTF convention, and
  `Vector3.MODEL_FRONT` names it. Cameras, lights and `look_at()` treat -Z as forward.
- Two consistent choices: call `look_at(target, Vector3.UP, true)`, or put the model under a parent
  and rotate the model by 180 degrees, so that the parent's -Z is forward. Choose one per project.
- Put the origin where the object is placed: at the feet of a character, at the hinge of a door.
- Never scale a physics body or collision shape. Fix the size in the source file.

## Import settings

Each source file gets a `.import` file next to it, in text, with the settings under `[params]`.

- Commit it. Without it, everyone else gets the defaults and a new UID.
- Change settings by editing `[params]` and running `gd.py import`.
- `.godot/imported/` holds the results. It is a cache and is never committed.
- To add nodes or scripts to an imported scene, create an inherited scene, or instance it inside
  another one. Edits to the imported scene itself are lost at the next import.
- To change every import the same way, set `import_script/path` to an `EditorScenePostImport`
  script. It gets the scene and returns the changed one.

```gdscript
@tool
extends EditorScenePostImport


func _post_import(scene: Node) -> Object:
	for node: Node in scene.find_children("*", "MeshInstance3D"):
		(node as MeshInstance3D).gi_mode = GeometryInstance3D.GI_MODE_STATIC
	return scene
```

## Animation

- One Blender action becomes one animation in the `AnimationPlayer`. FBX imports add the
  armature's name in front, such as `Armature|walk`; glTF imports do not.
- Name looping actions `walk-loop` in Blender. The clip arrives as `walk`, set to loop.
- Use an `AnimationTree` for blending. Drive it from the state in code, never the other way round.
- Shape keys survive only if the Blender object has no modifier other than Armature. See the
  `blender` skill.

## Textures and audio

- Color textures import as sRGB on their own when a material uses them. Check that normal maps are
  imported as normal maps and that roughness and metallic are not treated as color.
- Turn on mipmaps for 3D textures. Pixel art needs the nearest filter:
  `rendering/textures/canvas_textures/default_texture_filter=0`.
- Short sounds are WAV, music is Ogg Vorbis. Looping is an import setting.
- In a web build, sound starts only after the first click or key press.

## Checking an import

After the first export of an asset, before making the rest: run `gd.py import`, instance the asset
next to a 1 m cube, and take a `gd.py shot`. Check size, facing, normals and collision
(`--debug-collisions` draws the shapes).
