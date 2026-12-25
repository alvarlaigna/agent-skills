# Reach, rules, earning

Links are relative to `https://create.roblox.com/docs/`; `DF/n` is `https://devforum.roblox.com/t/n`.

- [How Home chooses](#how-home-chooses)
- [The page of the game](#the-page-of-the-game)
- [The first two weeks](#the-first-two-weeks)
- [Outside Roblox](#outside-roblox)
- [Ads](#ads)
- [Ages and ratings](#ages-and-ratings)
- [Earning in the game](#earning-in-the-game)
- [Avatar items](#avatar-items)

## How Home chooses

`discovery` is Roblox's own account. For players that Home has sent it measures play-through rate, leaving
early,
play days, playtime (60 minutes a day at most), days played together with friends, and spending. All are
averages per
player, so a small game is not punished for being small. Ads, friends and links bring players but no ranking.

## The page of the game

- At least one custom thumbnail, or no recommendations. Two to five active on the **Home Page** tab let
  Roblox choose for each player. Leave them until a large update, unless play-through is low.
- Thumbnail 1920 x 1080, under 3 MB, nothing important at the bottom, only what is really in the game.
- A gameplay video plays on Home. No trailer, voice, lyrics or promotional text. Three uploads a month for
  the whole account. Stay on the page until it says "Video under review".
- Promotional text and update notes are short: 60 characters for an update, one every three days.
- The genre is fixed for a month after a change. Choose it with care.

## The first two weeks

A suggestion from experience, not a rule of Roblox.

1. Day one: thumbnails on the Home Page tab, gameplay video, promotional text, a share link for each channel.
2. Days one to three: friends and family on every device, errors to zero.
3. Then people of 16 and older from one's own channels, or a small ad with the goal "Roblox Kids and Select".
4. Every day: Error Report and sessions. Shorten whatever comes before the first fun.
5. End of week two: one update with what the sessions showed, and an event with a date.

## Outside Roblox

- One share link for each channel (`production/promotion/share-links`): it is counted and can credit new
  players.
- No web address inside the game, in its description or on signs. "Follow us" may point to the Social Links
  of the page, which only age-checked players of 16 and older see.
- A link between one's own games goes through Roblox's own window (`TeleportService` experience details).
  Showing pictures of other games
  is declared as cross-experience content and changes the audience.
- Promoting a brand or goods outside Roblox is advertising and has to be registered first
  (`production/promotion/ad-integrations`).

## Ads

An advert is a playtest, not discovery. First a version without errors. Goals: "All plays", "Only longer plays"
(beta, mostly 18 and older), "Earnings", "Roblox Kids and Select" (for the 100 plays, stops by itself).
Ad credit bought with Robux cannot be turned back. Numbers lag by up to two days.

Pre-roll adverts at the start of a free game come by themselves and pay 70 %. A player who leaves during one
does not count against the game on Home.

## Ages and ratings

- `production/publishing/kids-and-select` has the conditions for players under 16. An expedited review for
  50,000 Robux
  skips only the waiting.
- Answer the questionnaire truthfully, and again when an update changes an answer. Repeated mild violence, even
  with snowballs, is Mild and still open to all ages.
- Drawing for others to see and sharing media are 16+. Putting together given pieces is a different thing,
  but the page does not say so explicitly.
- Voice and camera are on in a new game. Turn them off for a game for children.

## Earning in the game

- Passes: ask for ownership each time and store nothing from it. Managed pricing changes the price by
  country, so never
  write a price into the interface.
- Private servers can be offered in the game with `MarketplaceService:PromptVIPServerPurchase()`. Changing
  the price
  cancels all subscriptions.
- Creator Rewards pay for active spenders who play ten minutes or more, without enrolment.
- Paid random items need shown odds and a check with `PolicyService`, and are not allowed everywhere. A game for
  children is better without them.

## Avatar items

- Selling needs a verified government ID and an active Plus or Premium 1000 membership, as long as items are
  on sale.
- Upload 80 Robux each, 200 for a background, not returned. The publishing advance comes back out of Roblox's
  share: classic clothes 10, sweater 600, most accessories and makeup 1,000, emote 1,500, background 2,000, a full
  body 2,500. Seen on 25 December 2026; look at the pricing calculator in the Creator Hub before every upload.
- The maker gets 30 % at the price floor, 50 % at twice the floor, 70 % from six times the floor. Inside a
  game the
  maker gets 30 % and the owner of the game 40 %.
- Classic shirts and trousers are 585 x 559 images. Look at them on a slim and on a blocky body before paying.
- Rigid accessories: one closed mesh, one texture, the size limits of every body scale it should fit.
- "Validation Succeeded" says nothing about looks. Put every piece on a blocky and a slim body, in motion, and look
  before you pay.
- Own designs only. No logos, no characters or people that belong to others.

What the upload in Studio trips over (checked in Studio on 25 December 2026):

| Piece | Do this |
|---|---|
| Rigid accessory | The attachment in the `Handle` gets a position and no rotation, or the piece lies on its side |
| Layered clothing | `WrapLayer.AutoSkin` to `EnabledPreserve` or `EnabledOverride`, `Massless` false. Studio stretches it over the body only after some seconds; until then it hides inside |
| Body | **No clothing and no accessories on a body**, also not painted on: Marketplace policy. A human-like body needs an opaque modesty layer; one that looks like a child needs it over chest, stomach and hips. Hair goes along in the same upload when the accessory is named exactly `HairAccessory`. Arm and hand cages must not cut through themselves (limit 20 %). Faces wound inwards are holes in Studio: render proofs with back faces hidden |
| Shoes | Two accessories named `LeftShoeAccessory` and `RightShoeAccessory`, grouped as one Model. The figure is not lifted: `HipHeight` stays, and whatever lies below the bare sole (heel, blade, platform) sinks into the floor. Build the shoe upwards from the level of the bare sole |
| Emote | The `CurveAnimation` needs exactly one `AnimationRigData`. No script method fills it: clone the one from a Roblox R15 animation (`AnimationClipProvider:GetAnimationClipAsync("rbxassetid://507771019")`). First save the animation, then an `Animation` object with its id as Avatar Item, Emote. It cannot be changed afterwards |
| Face makeup | Try the plain default head, not only Roblox's realistic one: its cage slopes at the mouth and bends straight lines. Just below the eyes it is almost level |
| Background | 2560 x 1440 without alpha, uploaded on the website. The middle is hidden by the avatar |

- The upload window has "Data sharing" switched on every time. Off means that Roblox does not train AI with the piece.
- The upload window may refuse a description in another language than English. Nothing is charged then.
- Do not write that earnings go to a good cause. The Community Standards ("Soliciting Donations") forbid telling users
  that a share of the sales goes to one.
- Dances: steps of a folk dance may be free, the arrangement of a known choreographer may not be. Make your own order.
