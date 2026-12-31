---
name: roblox-games
description: Plans, builds, tests, publishes, and grows Roblox games with a coding agent, in Luau and Roblox Studio or from files on disk. Use when writing Luau that touches the engine, setting up server authority and client prediction, fixing a character or vehicle that jerks or desyncs, starting rounds and tutorials, saving profiles and leaderboards in data stores, testing with several clients and network delay, driving Studio through its MCP server, publishing a .rbxl or .rbxlx place, opening a game to players under 16, reading Creator Hub analytics, getting recommended on Home, running ads, or selling avatar items on the Marketplace.
compatibility: Agent Skills format. Facts checked on 2026-12-25 against create.roblox.com/docs and the DevForum, engine version 0.751. Roblox changes weekly, so check the state of a feature before building on it.
---

# Roblox games

An operating model for agent-built Roblox games: where to look things up, which defaults to start
from, what Roblox demands that an agent does not guess, and how to prove a change works. It assumes
Luau and game development and leaves out what the documentation explains well.

## Look it up first

The platform is newer than any training data. Before planning a system or writing engine code:

1. `https://create.roblox.com/docs/best-practices.json`: what to build on, what it replaces, stable or beta.
2. `https://create.roblox.com/docs/api/search?q=...` (percent-encoded) finds the page. Every docs URL also
   answers with Markdown when `.md` is appended. Never guess a path.
3. `https://create.roblox.com/docs/updates/pending.md`: what is about to change under a live game.
4. With the Studio MCP server connected: `list_roblox_skills`, `get_roblox_skill`, `get_best_practices`.
   Load `rbx-server-authority` before any networked movement.

Read the state of a feature as well as its name. Only **live** features work in a published game.
Studio beta, early access and alpha do not, and the docs page can lag behind the announcement. When two sources
disagree, measure in Studio for ten seconds instead of choosing one.

## Defaults

| Concern | Start with | Not |
|---|---|---|
| Movement, vehicles, anything competitive | Server authority: `Workspace.AuthorityMode`, `RunService:BindToSimulation` with a named frequency | `SetNetworkOwner` plus speed checks |
| Input | Input Action System: `InputContext`, `InputAction`, `InputBinding`; prompts by `UserInputService.PreferredInput` | `ContextActionService`, `TouchEnabled` |
| Start of play | `Player.Presence == Enum.PlayerPresence.Connected` | `PlayerAdded`, a "loaded" remote |
| Sound | `AudioPlayer`, `AudioEmitter`, `Wire` | `Sound` |
| Avatar joints | `AnimationConstraint` or `Motor6D`, found by class, changed only through `Transform` | Edits of `C0` and `C1` |
| Rules, scoring, progress | Plain Luau modules without engine calls, tested outside Studio | Rules inside services and controllers |
| Tuning and unfinished work | One table of switches; remote switches through configs | Commented-out code |

Source files on disk are the truth and Studio is a window onto them: a script writes them into the
place file, so agents can work in parallel git worktrees and every version can be rebuilt.

## What Roblox demands and agents get wrong

**1. A player who joined may still be watching an advert.** Free games show some mobile players a
skippable video while the game loads. No game can opt out. Rounds, waiting lists, tutorials, timers and the
first analytics step begin at `Connected`. Loading the profile earlier is fine.

```lua
-- Server. Calls begin(player) once, when the player can really see the game.
local function whenHere(player: Player, begin: (player: Player) -> ())
	if player.Presence == Enum.PlayerPresence.Connected then
		begin(player)
		return
	end
	local connection: RBXScriptConnection
	connection = player:GetPropertyChangedSignal("Presence"):Connect(function()
		if player.Presence == Enum.PlayerPresence.Connected then
			connection:Disconnect()
			begin(player)
		end
	end)
end
```

**2. Fixed store names, the user ID in the key, the date in the value.** Roblox deletes a person's data
on request by templates with the token `{UserId}`, 100 at most. A store or scope named after the day
(`DailyTop_20270105`) can never be entered. Use one ordered store with the key `u_{UserId}` and the value
`day * 1e8 + score` (score below 1e8). With `local from = day * 1e8` a day is read by
`GetSortedAsync(false, 50, from, from + 1e8 - 1)`. Enter each store in Creator Hub, Data stores manager,
RTBF Deletion, before anything is saved in it.

**3. No web address anywhere in the game or its description.** Community Standards allow addresses only in
the Social Links of the page. Credits and licences are named in words.

**4. A game starts at 16+.** There is no setting such as "14+". It opens to everybody younger at once, after:
a verified owner with 2-step verification, the whole content questionnaire, 100 plays by highly engaged
players of 16 and older within 60 days, and a refundable 1,000 Robux fee or a Plus or Premium subscription
that is at least two months old. Roblox judges "highly engaged" by the age of the account, its play and its
spending, and Creator Hub, Manage audience, shows the count. Until then a younger player gets in only as a
Trusted Friend.

**5. Home needs a custom thumbnail.** Without one a game gets no recommendations at all. Home then
measures play-through, leaving within 60 seconds and within 61 to 180 seconds, play days, playtime and
playing with friends, for players that Home itself has sent. Ads never count.

**6. A funnel step that is skipped counts as done.** Logging step 4 completes 1 to 3. Use funnels only
for what everybody passes in order, custom events or journeys for the rest.

**7. Attributes have silent limits under server authority.** The first 64 on an instance, 50 characters for a
name, 50 for a text. Beyond that they do not arrive, and nothing tells you.

## Prove it works

| Step | What it finds |
|---|---|
| Types and unit tests outside Studio | Rules, layouts on many screen sizes, content that cannot be finished |
| One client with 150 ms delay (75 ms each way), then with jitter and loss | Wrong predictions. Without delay the worst faults do not show |
| One start with "Show Preroll Ad" on in the Player Emulator, then off again | Rounds and hints that begin too early. Web Play has no video ads |
| Four, then eight clients with bots that use the same input as a player | Collisions, errors on the server **and on every client** |
| A new profile, an old profile, joining late, leaving in the middle | What only the second visit shows |
| Phone, tablet, television with a gamepad, graphics level 1 | Reach, size, draw distance |
| A person plays the joined build from start to end | Faults between two parts that were both tested |

Say in the report what was not tried. Details, jerk hunting and tools:
[testing and publishing](references/testing-and-publishing.md).

## Publish

1. The file that was tested is the file that is published. Keep it under its version with its checksum.
2. The owner decides. Publishing, spending Robux, the questionnaire and "public" need a clear yes.
3. In Studio choose **Update existing experience** and then **Overwrite** on the right place. "Create" and
   "Add as a new place" make something else. By API: `PATCH assets/v1/assets/{placeId}` with
   `published: true`, except for places with unions, `SurfaceAppearance` or editable meshes that changed.
4. Check Version History, then join in the Roblox app or on a phone, play one round, leave and come back to see the save.
5. Running servers keep the old version. Restart them only when it matters, with a delay, or the servers get no
   warning.

## The first weeks

Under about 50 players, percentages mean nothing: 20 players give plus or minus 22 points. Read single
sessions in Monitoring, Observability, Sessions (length, device, last event, client errors) and the comments
in Audience, Feedback. Retention charts need more than 10 daily players and 10 play hours on 7 days in a row.
Change one thing at a time and give it a week. The order of pages and what to change for which result:
[players and analytics](references/players-and-analytics.md).

## Fair for children

Points are earned and never bought, nothing by chance for money, no advantage for money. No countdown on an
offer, no punishment for a missed day. Text from players passes the filter or is chosen from lists. Settings
for less movement and for text size are obeyed. These also keep the content rating low.

## Gotchas

- Something only drawn is solid. The predicted car crashes into its own driver, on one device, only with
  delay. Put everything drawn into a collision group that touches nothing.
- One key press fires twice, because actions are replayed after a correction. Ignore a second press of a menu
  key within 0.35 seconds; leave steering alone.
- "No errors" was the server log. Collect the log of each client.
- `BindToSimulation` without a frequency depends on a default that Roblox is changing. Name it.
- Baked textures (`SurfaceAppearance`) can be fine in Studio and grey in the published game. Look at a
  published copy, or use `TextureID` and plain colours.
- A rescue puts the player back into the trap. The third time in a row, go farther back.
- Frame rates measured in Studio depend on which window is in front and whether the screen is awake. Measure
  twice, then on a real phone.
- Leaving the page during a video upload loses the video and uses up one of three uploads a month.

## References

| Read | When |
|---|---|
| [engine.md](references/engine.md) | Prediction, simulation, input, data stores, security, speed |
| [testing-and-publishing.md](references/testing-and-publishing.md) | Test runs, Studio MCP, simulators, publishing by hand or API |
| [players-and-analytics.md](references/players-and-analytics.md) | First minutes, events to log, the review after a week |
| [reach-rules-earning.md](references/reach-rules-earning.md) | Home, thumbnails, ads, ratings, passes, avatar items |
| [models.md](references/models.md) | Meshes and textures from Blender: upload, budget, faults |
| [craft.md](references/craft.md) | Screens, gamepad, television, sound, camera, accessibility |
| [dated-facts.md](references/dated-facts.md) | What is beta, what changes on which day. Check it first when it is older than a month |
