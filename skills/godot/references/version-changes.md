# Version changes

Read this when upgrading a project. The full lists are in the migration guides at
<https://docs.godotengine.org/en/stable/tutorials/migrating/>.

## Upgrade steps

1. Commit. Make the change on a branch, with every add-on updated first.
2. Run `gd.py check` and `gd.py test` in the old version and keep the output.
3. Open the project once in the new editor, let it import, and read the diff before committing.
4. Run both again, then `gd.py shot` for the main scenes in both renderers that the game ships.
5. Install matching export templates and test an exported build.

Go through each minor version's guide when skipping several.

## 4.8

- C# projects need the .NET 10 SDK.
- A class can no longer extend a class nested inside itself.
- A standalone string, such as a `"""` block used as a comment, gives a warning. Use `#`, or `##`
  for documentation.
- New projects ignore gamepads while the window has no focus
  (`input_devices/joypads/ignore_joypad_on_unfocused_application`). Turn it off to test two windows
  on one machine.
- `SpinBox.prefix` and `suffix` are deprecated in favor of `format`.
- `OS.alert()` blocks on Android until it is dismissed.
- A release export that uses the local debugger fails. Use `--debug`.
- `EditorPlugin` main screens became docks. The old methods still work but are deprecated.
- New: `Trail3D`, and optional texture streaming under `rendering/textures/streaming/`.

## Old patterns

| Old | Current |
|---|---|
| `TileMap` | `TileMapLayer`, one node per layer |
| `ParallaxBackground` | `Parallax2D` |
| `SkeletonIK3D` | Skeleton modifiers such as `TwoBoneIK3D` |
| `yield` | `await` |
| `connect("pressed", self, "_on_pressed")` | `pressed.connect(_on_pressed)` |
| `export var`, `onready var` | `@export var`, `@onready var` |
| `KinematicBody`, `move_and_slide(velocity)` | `CharacterBody3D`, `velocity` and `move_and_slide()` |
