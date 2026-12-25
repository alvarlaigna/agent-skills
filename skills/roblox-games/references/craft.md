# Craft: screens, input, sound, picture

Links are relative to `https://create.roblox.com/docs/`; `DF/n` is `https://devforum.roblox.com/t/n`.

- [Screens](#screens)
- [Accessibility](#accessibility)
- [Input](#input)
- [Sound](#sound)
- [Picture](#picture)

## Screens

- Keep positions in one layout module as numbers and test them on many sizes, from 568 x 320 to a television.
- A thumb needs 44 pixels. Buttons stay inside `ScreenInsets = CoreUISafeInsets`. The view of the camera
  belongs to the whole
  screen (`None`). Mixing the two makes pictures too large on phones with a notch.
- On a television the outer 5 % stay empty and the smallest text is 28 pixels at 1080p.
  `GuiService.ViewportDisplaySize` tells a large screen better than "a gamepad is there".
- Roblox's own player list lies over the top right corner with a full server. Try it with more than four
  players.
- Try every list with nothing, one, and more entries than fit.
- Texts go through one module, whole sentences with places for names, two languages from the first day. The
  second
  language shows which buttons are too small.

## Accessibility

| The player's setting | What to do |
|---|---|
| `GuiService.PreferredTextSize` | `TextScaled` does **not** follow it. Use automatic size, or fit again when it changes, and look at every screen at the largest size |
| `GuiService.PreferredTransparency` | Multiply the transparency of every panel by it |
| `GuiService.ReducedMotionEnabled` | Fade or jump instead of moving. No shaking, no flashing, fewer particles |

Never signal by colour alone or by sound alone. Contrast 4.5 to 1 for text:
`Color3:GetContrastRatio` checks it, `GetContrastingColor` chooses a text colour.

## Input

- Show a key with `InputAction.PreferredBinding` and `UserInputService:GetImageForKeyCode`, and change it
  when the player
  takes another device.
- A menu opens an `InputContext` with a higher priority and `Sink`, so the game below does not listen.
- Gamepad: A accepts, B goes back, everything can be reached without a pointer, one entry is always selected.
- `HapticEffect` makes a bump or a landing felt on phones and gamepads. Use it rarely.
- Community tutorials older than the Input Action System still teach `ContextActionService`. Do not copy them.

## Sound

- `AudioPlayer` through `Wire` to `AudioEmitter` or `AudioDeviceOutput`. Groups for music, effects and
  voices with own switches.
- Music from the partner catalogues in the Creator Store is licensed for use on Roblox, not for a stream. A
  switch
  for streamers turns it off and hides names.
- Uploads: own rights, under 20 MB and 7 minutes.
- The Audio Activity Monitor in Studio shows which sounds play and where they clip.

## Picture

- From above, a perspective camera with a small field of view works today. The orthographic camera has to be
  live
  before a published game can use it, and sun shadows are wrong under it.
- `ParticleEmitter2D` for celebrations in the interface, `UIGradient` and `UIShadow` for depth.
- `Atmosphere.StartDistance` keeps the foreground clear in haze.
- What makes a room, a wall or a horizon stands nearer than 500 studs, or cheap phones show sky.
- Build scenery from parts by code. It can be changed by an agent, tested and rebuilt, and needs no uploads.
