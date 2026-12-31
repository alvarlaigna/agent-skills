# Engine: prediction, input, data, speed

Links are relative to `https://create.roblox.com/docs/`; `DF/n` is `https://devforum.roblox.com/t/n`.

- [Server authority](#server-authority)
- [A predicted car, complete](#a-predicted-car-complete)
- [What goes wrong silently](#what-goes-wrong-silently)
- [Smoothing](#smoothing)
- [Security at the boundary](#security-at-the-boundary)
- [Data stores](#data-stores)
- [Speed and memory](#speed-and-memory)

## Server authority

The client sends input and shows a guess, the server decides, and a wrong guess is rolled back and played
again. Read `projects/server-authority` and its `techniques` page, and load the Studio skill
`rbx-server-authority`: its read-only audit finds 18 mistakes that give no error.

- `Workspace.AuthorityMode = Server` in Studio turns on what goes with it: next generation replication, input
  actions for the player scripts, deferred signals, fixed simulation, streaming.
- Put everything that moves a body into one module that both sides run in `BindToSimulation`, with
  `Enum.StepFrequency.Hz60` (or `Hz30`) written out.
- State that the simulation changes lives in attributes on a **predicted part**, never on the `Player`,
  which is not rolled back.
- What moves by itself (lifts, traffic, doors on a rhythm) is a function of `time()`, so both sides agree
  without a message.
- Only what is near the own character is predicted by itself. A car that has left its character behind, and
  anything anchored that moves, needs `RunService:SetPredictionMode(part, Enum.PredictionMode.On)` on the
  client.
  `GetPredictionStatus(part)` tells whether it worked.
- Predict everything the own body can bump into, but no more. In a racer with 24 cars at 150 ms the own car
  jumped up to 9.7 studs when only it was predicted, and 2 when all were. The price is processor time on
  phones: look at Resim Steps in the Server Authority Visualizer (Ctrl+Shift+F6, in Studio and in the
  Roblox app on a weak computer). When they reach the maximum, input is delayed.

## A predicted car, complete

Tried in Studio: position on server and client equal to 0.0001 studs after a drive.

```lua
--!strict
-- ModuleScript ReplicatedStorage.Simulation. A server Script and a LocalScript both call Start().
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local SPEED, TURN = 60, 2.5 -- studs and radians in a second

local Simulation = {}

-- Played again after every correction: read input, attributes and parts, and never wait.
local function step()
	for _, player in Players:GetPlayers() do
		local car = workspace:FindFirstChild(`Car_{player.UserId}`) :: Part?
		local drive = player:FindFirstChild("Drive", true) :: InputAction?
		if not car or not drive then
			continue -- has not arrived yet
		end
		local stick = drive:GetState() :: Vector2
		if not (math.isfinite(stick.X) and math.isfinite(stick.Y)) then
			stick = Vector2.zero
		end
		stick = Vector2.new(math.clamp(stick.X, -1, 1), math.clamp(stick.Y, -1, 1))
		local ahead = car.CFrame.LookVector * stick.Y * SPEED
		car.AssemblyLinearVelocity = Vector3.new(ahead.X, car.AssemblyLinearVelocity.Y, ahead.Z)
		car.AssemblyAngularVelocity = Vector3.new(0, -stick.X * TURN, 0)
	end
end

function Simulation.Start()
	RunService:BindToSimulation(step, Enum.StepFrequency.Hz60)
end

return Simulation
```

```lua
-- Server, for each player. An InputContext below the Player reaches both sides.
local context = Instance.new("InputContext")
local drive = Instance.new("InputAction")
drive.Name = "Drive"
drive.Type = Enum.InputActionType.Direction2D
drive.Parent = context
local keys = Instance.new("InputBinding")
keys.Up, keys.Down, keys.Left, keys.Right = Enum.KeyCode.W, Enum.KeyCode.S, Enum.KeyCode.A, Enum.KeyCode.D
keys.Parent = drive
local pad = Instance.new("InputBinding")
pad.KeyCode = Enum.KeyCode.Thumbstick1
pad.Parent = drive
context.Parent = player

-- Client, for every car one can bump into.
RunService:SetPredictionMode(car, Enum.PredictionMode.On)
```

Touch buttons are more `InputBinding`s with `UIButton`. Real cars need grip, slopes and a flight in the air:
write those as
plain functions of numbers and test them outside Studio.

## What goes wrong silently

| In a simulation step | Do instead |
|---|---|
| `os.clock()`, `tick()`, a stored `Random` | `time()`, and a new `Random` seeded from it in each step |
| Waiting, or a `WaitForChild` | Skip the step until the thing has arrived |
| Deleting or recolouring something | Write an attribute, act in `PostSimulation` or `RenderStepped` |
| Playing a sound or an effect directly | Draw it from state outside the simulation, so a wrong guess is undone |
| State in a Lua table | An attribute, or it is not rolled back |
| More than 64 attributes on one instance, more than 50 characters | Shorten, or move big ones to an instance that is not predicted |

A menu key bound through an `InputAction` can report Pressed again when actions are replayed. Ignore a second
press within 0.35 seconds for toggles.

## Smoothing

Never move the corrected body itself. Keep a drawn copy that glides from where it was seen to where it is
now, over 0.1 to 0.2 seconds, and jump only beyond a few studs. In the first seconds after joining, guesses
are not yet corrected: show an arrival scene until the own body is steady, with an upper limit so nobody is
stuck behind it.

## Security at the boundary

- One guard for all remotes: types, sizes, how often, and `math.isfinite` for every number. NaN passes
  comparisons with `<` and `>`.
- Values from thumbsticks come from the client too. Check them in the simulation.
- `ProximityPrompt.Triggered` checks distance, its other events do not. Check state on the server again.
- Pay out once, by an ID that is stored with the profile.

## Data stores

- `UpdateAsync` with the lock and the profile in one value, a lock that expires (300 seconds works), saving
  every two minutes and on leaving, and up to 27 seconds in `BindToClose`.
- Playing goes on when loading fails. Never save a profile that was not loaded.
- A new field has a default, an older server keeps fields it does not know, and a test keeps a profile of
  version 1 for ever.
- Hand `{ player.UserId }` over as user IDs, and return the old metadata from the update function.
- Boards: one ordered store per board with a fixed name, key `u_{UserId}`, period and score in one number.
  For "lower is better" store `period * R + R - 1 - value`, so sorting stays descending.
- One number for each player means that a daily board only knows the running day: whoever plays today leaves
  yesterday's list. Offer today, this week and ever as three stores.
- Studio reaches live stores only with a switch on the website. Leave it off and see saving for the first
  time in a published copy.
- Deletion templates: Standard Data Store, Standard Key and Ordered Key, case-sensitive `{UserId}`, default
  scope `global`. The Configs API can send them all as one JSON:
  `cloud-services/data-stores/right-to-be-forgotten`.

## Speed and memory

- Server: heartbeat 60, memory below half of 6.25 GiB plus 100 MiB for each player
  (`performance-optimization/identify`).
- Devices with 2 to 4 GB are the majority on Android. Graphics level 1 draws at least 500 studs, which is a
  floor that Roblox keeps changing, not a number to design around (DF/4977292).
- With streaming a device holds only what is near. Count parts within the streaming radius, not in the map.
- Parts of plain colour cost little and agents can write and change them. Meshes need an upload each.
- `Highlight`: 255 at most, disabled ones count too.

## Voice chat

- `voiceChatEnabled` of the experience switches it on (Studio, Experience Settings, Communication, or Open Cloud `universes/{id}`). Only
  players with a checked age of 13 or more in some countries can speak. At most 100 players in a server.
- **Without a Roblox character the default voice chat is silent**: its emitter hangs on `Player.Character`. Then set
  `VoiceChatService.UseAudioApi` to Enabled and `EnableDefaultVoice` to off in the place. The server makes an `AudioDeviceInput` with `Player`
  for each player, and each client wires it to an `AudioEmitter` where it draws that player, not for its own.
- Give voices an `AudioInteractionGroup` and a listener of their own, or the sounds of the game are heard twice.
- A streamer mode that promises "no chat" has to silence voices as well.
- Studio has no second voice. Put an `AudioPlayer` in the place of the microphone and measure with an
  `AudioAnalyzer`, then let two people talk in the Roblox app. Web Play has no voice.
