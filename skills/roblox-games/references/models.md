# Own models from Blender into a live game

For a table, a room or a prop that has to look made and not assembled from blocks. It worked for five racing tables and a lobby in one
day with several agents, one table each.

## The order of work

1. The rules stay in plain blocks: collision, rays, triggers. They are invisible, and the meshes lie over them with `CanCollide`,
   `CanQuery` and `CanTouch` off. So a new look can not change how the game plays, and the lap times prove it.
2. A script per place, run by the `blender` skill: `python scripts/bl.py run place.py -- look|build`.
   "look" renders the game camera in half a minute, "build" exports GLB with `export_asset.py --target roblox`.
   Look twenty times before the first upload.
3. Export GLB. Upload as `Model` with `POST /assets/v1/assets`, poll the operation, then `AssetService:LoadAssetAsync(id)` in Studio
   and read `MeshId`, `TextureID`, size and position of each `MeshPart` into a table in the source. The build puts them there.
   `MeshId` is not scriptable (`write: NotAccessibleSecurity`); use `CreateMeshPartAsync` / `ApplyMesh` or write the place file.
4. Plain pictures (posters, maps, screens) go up as `Image`.

## Numbers that held

| What | Value |
|---|---|
| Triangles in a race view | under 200,000 at the peak, 120,000 to 150,000 usual |
| Draw calls | 45 to 90 |
| Textures in memory | 85 to 90 MB for five places |
| One mesh | under 20,000 triangles, cut by region so that what is not seen is not drawn |

## What went wrong

- glTF vertex colours are read as sRGB: raise them to 1/2.2 first, or everything gets dark.
- Baked shade and the light of the game add up. Bake only contact shade, softly, and judge it in the game.
- Neutral `SmoothPlastic` looks like clay, with a grain in the texture and the material `Fabric` or `Cardboard` it does not.
- Dark red jam looks like blood to everybody but the maker. Ask a fresh pair of eyes what a thing is, without telling them.
- Parts that wait for their turn are created at the origin, and there something else stands. Park them far below.
- A photo of the real place on its rug, card and poster says more than a drawing. Take it last, when the place is finished.
- Two critics one after the other, each with fresh eyes and only pictures, found more than ten passes by the builder.
