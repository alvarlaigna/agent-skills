# Testing and publishing

Links are relative to `https://create.roblox.com/docs/`; `DF/n` is `https://devforum.roblox.com/t/n`.

- [Tools](#tools)
- [Hunting a jerk](#hunting-a-jerk)
- [Several agents, one computer](#several-agents-one-computer)
- [Publishing by hand](#publishing-by-hand)
- [Publishing by API](#publishing-by-api)
- [After publishing](#after-publishing)

## Tools

| Tool | Use it for | Know |
|---|---|---|
| Network Simulator | 75 ms each way (150 ms there and back) as the everyday setting, then the presets "Standard Mobile" and "Bad Connection" for jitter and loss | A test without delay proves nothing |
| Player Emulator, "Show Preroll Ad" | The start behind an advert: `Presence` stays Loading for about 15 seconds | The switch is stored for all of Studio. Turn it off again |
| Device Simulator, Performance | Graphics level 1 to 21, memory from 2 GB | Does not slow the processor. A real phone is still needed |
| Controller Emulator | Gamepad without having one | |
| `StudioTestService` | A run with several clients from a script, eight at most | One run at a time on a computer. For more players than eight, computer opponents fill the places and only a published game shows the rest |
| Studio MCP server | Play, run Luau in Edit, Client or Server, read the console, take pictures | `save_place` only saves. Publishing is an action of its own that asks for a confirmation and needs `universe:write` and `universe:publish`. Pictures can miss signs that are always on top |
| Studio command line (`studio/cli`) | Run a script against a local place file and quit | |
| Observability, Sessions | Logs and events of real players, by version, device and memory | Creator Hub, needs no code |
| Game Server API, Luau Execution | A look at the published server without Studio | Partly beta. Server only |

## Hunting a jerk

1. Does it happen without delay? Then it is the camera or the drawing, not the network.
2. Only on the device that drives? Something exists there and not on the server. Look for drawn parts that
   collide, and for parts that are not predicted.
3. Only in the first seconds? Guesses before the first correction: hide them behind an arrival.
4. At one place? Write down position, input and speed of the last six seconds on both sides before changing
   the map.
5. Count corrections of the own body per minute and the largest jump, before and after a change, several
   runs each.

## Several agents, one computer

- Contracts first: one page names modules, builders, functions, attributes and messages between them.
- One module, one builder, one git worktree, one place file. Merge behind switches that are off.
- A Studio window takes about 2.5 GB. Start them 30 seconds apart, or new windows stop at the login.
- Studio stops drawing when the screen of the computer goes to sleep: pictures stay white and windows show old content.
  Keep the screen awake for runs without a person.
- Tests with several clients take turns by a lock file.
- Two builders each finish a part that is right, and the fault lies between them. The lead plays the joined
  build by hand before the big test.
- Close only windows you have started, by process ID.

## Publishing by hand

Open the kept file in a fresh Studio process, then Publish to Roblox As, **Update existing experience**, the
experience, the place, **Overwrite**. The order of the experiences in the window changes, so read the name in
the last step. An agent can do these clicks after a clear yes from the owner.

Before: types, tests, a checker that reads the place file (settings, no test attributes, scripts equal to the
source, no web address in a text, every store in the deletion list).

## Publishing by API

`cloud/guides/usage-place-publishing`. Needs a key of a user, not of a group, with `universe:publish`.

```bash
curl -X PATCH "https://apis.roblox.com/assets/v1/assets/$PLACE_ID" -H "x-api-key: $ROBLOX_KEY" \
  --form-string "request={\"assetId\": $PLACE_ID, \"assetType\": \"Place\", \"published\": true}" \
  --form "fileContent=@build/Game_v7.rbxlx;type=application/xml"
```

Poll `https://apis.roblox.com/assets/v1/operations/{operationId}` until `done`; `revisionId` is the version.
Without `published: true` it is only saved. Unions, `SurfaceAppearance`, `EditableMesh`, `EditableImage` and
wraps
are not updated: publish from Studio when those changed. The key belongs to the owner and never into the
repository.

## After publishing

- Creator Hub, the experience, Places, the place, Version History shows the new number with a tick.
- **Play it live, every time.** Join in the Roblox app or on a phone: a real client on a real server with
  the real profile of the owner, including voice, preroll adverts, video and frame rate. Web Play (public
  beta, Chrome only, Creator Hub "Play in browser", `play.roblox.com/games/start?placeId=...`) is an extra
  pass for camera and maps on that same server. An agent can click, hold keys by `KeyboardEvent` on the
  canvas, start each new map, finish a round, leave it again, open each window, come back. It has no voice,
  no video ads, no friends chat, no haptics. Look at the place where a player lands after each map: half an
  hour after 87 test files and three clients had found nothing, this showed a camera inside a wall behind two
  of five maps. Do not buy anything there.
- Monitoring, Error Report after an hour.
- A restart from Server Management with a delay fires `game.ServerRestartScheduled`, in which a server can
  warn and save.
- To go back, publish the kept older file. Check first that it can read the newer profiles.

## What a picture from Studio does not show

- `screen_capture` of the Studio MCP leaves out every `BillboardGui`: names, arrows, prompts. Photograph the real window before
  you or a reviewer call them missing.
- A Studio window behind others, or a computer nobody touches, runs at 10 frames a second. Measure in the
  Roblox app or on a phone. Web Play's frame rate is the browser, not a phone.
- Visible parts with `CanQuery` off answer no overlap or ray query, so a query can not tell what stands before the camera. Take pictures.
- `ContentProvider:PreloadAsync` with plain id strings asks for pictures. Mesh ids fail there: pass the `MeshPart` itself. A burst of
  wrong requests makes right ones fail for a minute as well.
- A fresh texture takes up to an hour until it is served. Until then a part is grey: keep its average colour as `Color` until
  `GetAssetFetchStatus` says Success. An `rbxthumb` that did not come is not tried again: ask for the other size after 3 seconds.
- A test written below the closing line of a test file is run and not counted. Look at the number of tests, not only at "passed".
