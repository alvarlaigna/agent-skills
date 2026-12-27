---
name: godot
description: Builds, tests, and ships Godot 4 games in GDScript with an agent working from files and the command line. Use for .gd, .tscn, .tres and project.godot files, nodes and scenes, signals, resources, autoloads, CharacterBody and Jolt physics, input actions, Forward+, Mobile and Compatibility renderers, importing Blender and glTF assets with collision suffixes, headless import, script checks, GDScript tests, screenshots, export presets for web, desktop and mobile, Godot MCP servers, and upgrades to Godot 4.8. Also use when a headless Godot run hangs, exits with 0 despite errors, or reports "Identifier not found" for an autoload.
compatibility: Agent Skills format. Scripts need Python 3.9+ and a Godot 4.5+ editor binary. Tested with Godot 4.8 on Linux.
---

# Godot

An operating model for agent-driven Godot 4 work: what to edit as text, how to prove that a change
works without a person pressing Play, and the failure modes that stay silent. It assumes GDScript
and scene-tree basics.

Godot suits agents well: scripts, scenes, resources and settings are all text. The weak point is
feedback. **Godot exits with code 0 after script errors, and a script run that fails before
`quit()` never exits.** Use `scripts/gd.py`, which judges a run by its log and has a timeout.

## Pick the layer

| Need | Where it goes |
|---|---|
| Rules: damage, inventory, scoring, state machines | `RefCounted` classes with no nodes, tested headless |
| Lifecycle, physics, animation, audio | Thin node scripts that call the rules and show the result |
| Tuning values, item definitions | Custom `Resource` classes saved as `.tres` |
| State shared across scenes (save data, audio, scene changes) | An autoload, kept to a handful |
| A few nodes in a scene | Edit the `.tscn` text |
| Large or generated layouts | A `SceneTree` script that builds and packs the scene |
| Something that depends on look or feel | A screenshot, then a person |

## Start of every session

1. Read `AGENTS.md` / `CLAUDE.md` and `project.godot`. `config/features` names the version the
   project was last saved with; do not open it in an older editor.
2. `python scripts/gd.py env --project <dir>` prints the binary and its version. API advice
   depends on both.
3. `python scripts/gd.py check --project <dir>` loads every script, shader, scene and resource.
   Record what was already broken before changing anything.
4. If the editor is open on the project, tell the person before editing scenes on disk. The editor
   asks to reload changed files, and saving an old copy overwrites the edit.

For an empty folder: `python scripts/new_project.py <dir> --name "My Game"`. It creates typed
GDScript settings, named physics layers, Jolt, a rules class and passing tests.

## Verify a change

| Command | Proves |
|---|---|
| `gd.py check --project .` | Every script and scene loads, with autoloads and class names resolved |
| `gd.py test --project .` | `tests/test_*.gd` pass; a run that finds no tests fails |
| `gd.py run --project . --frames 300` | The main scene runs for 300 frames with no logged error |
| `gd.py shot --project . --out shot.png` | What the player sees. Needs a display; read the image |
| `gd.py export --project . --preset Web --out build/web/index.html` | The build is written |

All of them import assets first. Set `GODOT` or pass `--godot` when the binary is not on `PATH`.

## Definition of done

1. `check` and `test` pass. New rules arrived with tests.
2. `run` passes on the changed scene.
3. Visual changes: a screenshot was read at full size and given a one-line verdict.
4. New assets: size, facing and collision were checked in the engine, not only in the DCC tool.
5. `.uid` and `.import` files are committed with their sources; `.godot/` is not.
6. The report names anything that was not checked.

## Rules that prevent silent breakage

1. **Never trust the exit code alone.** Search the log for `SCRIPT ERROR` and `ERROR:`.
2. **Do not check scripts with `--check-only`.** It does not load autoloads, so correct scripts fail
   with `Identifier not found`. On a project that was never imported it also misses `class_name`
   types. `gd.py check` handles both.
3. **Move a file together with its `.uid` and `.import`.** A script renamed without its `.uid` gets
   a new identity, and references by UID break.
4. **Type everything.** Untyped code turns a wrong name into a runtime error on a path nobody ran.
5. **Do not edit imported scenes.** A `.glb` is regenerated on import. Inherit from it or instance
   it, and change the source or the import settings.
6. **Set `owner` when building scenes in code.** `PackedScene.pack()` drops nodes without it.

## Reference routing

- [GDScript and architecture](references/gdscript-and-architecture.md): typing, signals, resources,
  autoloads, scene text format, building scenes in code, `await`, freed objects, performance.
- [Assets and import](references/assets-and-import.md): glTF from Blender, name suffixes for
  collision and navigation, facing, `.import` files, animation, textures and audio.
- [Physics, input and rendering](references/physics-input-and-rendering.md): Jolt, movement,
  interpolation, layers, input actions, choosing a renderer, UI scaling.
- [Testing, CLI and export](references/testing-cli-and-export.md): how Godot fails headless, the
  test runner, GUT and gdUnit4, screenshots, export presets, CI, MCP servers.
- [Version changes](references/version-changes.md): 4.8 changes that affect existing projects.

For making the models themselves, use the `blender` skill.

## Gotchas

- `physics/3d/physics_engine` at `DEFAULT` means Godot Physics, not Jolt. A hand-written
  `project.godot` gets that; the Project Manager writes Jolt into new projects.
- Cameras and `look_at()` use -Z as forward, but imported glTF models face +Z. Pass
  `use_model_front = true` to `look_at()`, or turn the model node by 180 degrees inside its scene.
- A `Resource` loaded from disk is shared by everything that loads it. Changing `stats.health` on
  one enemy changes all of them. Call `duplicate()` or turn on `resource_local_to_scene`.
- Children are ready before their parent. A child cannot use what its parent sets in `_ready()`.
- `_init()` runs before exported values are assigned. Read them in `_ready()`.
- A broken `assert()` stops the function in a debug run and is removed from release exports. Never
  put a side effect inside one.
- `--headless` draws nothing, so a screenshot or `--write-movie` run needs a real or virtual display.
- `7 / 2` is `3`, and `-7 % 3` is `-1`. Use a float operand, and `posmod()` for wrapping.
- `load()` with a path built at run time is invisible to the exporter when the preset exports only
  selected scenes. Reference the asset, or export all resources.
