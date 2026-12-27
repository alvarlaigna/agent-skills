# Rendering and baking

## Contents

- Choose the engine
- Devices
- Settings
- Color
- Animation output
- Baking

## Choose the engine

| | Cycles | EEVEE |
|---|---|---|
| Use for | Final stills, glass, correct light, baking | Animation, stylized looks, fast previews |
| Headless without a GPU | Works on the CPU | Needs a graphics driver |
| Output | Same on every machine, apart from noise | Varies with the driver |

For checking an asset without a display, use `scripts/in_blender/render_views.py`.

## Devices

`--factory-startup` also resets the GPU choice, so a headless Cycles render runs on the CPU without
saying so. Choose the device in the script:

```python
import bpy

prefs = bpy.context.preferences.addons["cycles"].preferences
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
for backend in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
    try:
        prefs.compute_device_type = backend
    except TypeError:
        continue  # Not available in this build or on this system.
    prefs.refresh_devices()
    gpus = [d for d in prefs.devices if d.type == backend]
    if gpus:
        for device in prefs.devices:
            device.use = device in gpus
        scene.cycles.device = "GPU"
        break
print("Cycles device:", scene.cycles.device, prefs.compute_device_type)
```

## Settings

- Set every setting that matters in the script: engine, samples, resolution, percentage, frame
  range, output path, file format. Do not rely on what the file was saved with.
- `scene.cycles.use_adaptive_sampling` with a noise threshold beats a high fixed sample count.
- Denoise stills. For animation, check moving frames for flicker first.
- Preview at 25 percent resolution, and render one full-size frame before the sequence.

## Color

- The default view transform is AgX. It softens saturated colors, so a brand color in a material
  does not come out as the same hex value. For exact interface or product colors set
  `scene.view_settings.view_transform = "Standard"`.
- Save data passes and HDR images as OpenEXR. PNG and JPEG have the view transform baked in.
- Compare colors in the final file, not in the viewport.

## Animation output

- Render frames as images, then encode. A crash then costs one frame, and single frames can be
  rendered again.
- Set `scene.render.use_overwrite = False` and `use_placeholder = True` to resume or to share the
  work between machines.
- Keep frame rate, range and resolution in one place that the encoder also reads.

## Baking

Baking works only in Cycles. The target is the **active** image node of each material, whether or
not it is connected.

```python
import bpy

bpy.ops.mesh.primitive_cube_add()
obj = bpy.context.object
mat = bpy.data.materials.new("Baked")
obj.data.materials.append(mat)
image = bpy.data.images.new("Crate_AO", 64, 64)
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
node.image = image
mat.node_tree.nodes.active = node

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
bpy.ops.object.bake(type="AO", margin=8)
assert max(image.pixels[:]) > 0.0
```

- UVs must not overlap and need padding between islands. Leave a margin of 8 pixels at 1K and 16 at
  2K.
- For base color, bake `DIFFUSE` with `pass_filter={"COLOR"}`. Metal has no diffuse color: set
  metallic to 0 for that bake.
- Set normal, roughness and occlusion images to Non-Color.
- For high to low poly, select the high mesh, make the low one active, and pass
  `use_selected_to_active=True` with a small `cage_extrusion`. Triangulate the low mesh first, so
  that the engine splits its quads in the same way.
- Save the image. A bake lives only in memory until `image.save()` or `image.pack()`.
