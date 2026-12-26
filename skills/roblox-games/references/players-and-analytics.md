# Players and analytics

Links are relative to `https://create.roblox.com/docs/`; `DF/n` is `https://devforum.roblox.com/t/n`.

- [The first three minutes](#the-first-three-minutes)
- [What to log](#what-to-log)
- [The review after a week](#the-review-after-a-week)
- [Keeping players](#keeping-players)

## The first three minutes

- Home counts leaving within 60 seconds and within 61 to 180 seconds against a game. Fun has to come first and
  the menu later: no "ready" button, one steps on a mat or runs over an edge.
- It has to be complete for one person. The first players come one at a time: computer opponents, a ghost of
  the best lap, a world without rounds.
- Teach by a sign in the world, then by a hint at the moment it is needed, and a late hint only for those
  who are stuck (`production/game-design/onboarding-techniques`).
- Nobody waits. Whoever comes late takes over a computer opponent or plays alone until the next start.
- Something for the last one too, so that losing is worth a second round.

## What to log

- From the server of a published game, with `AnalyticsService`. A visit begins at `Presence` Connected.
- One onboarding funnel (`LogOnboardingFunnelStepEvent`) of five or six steps that everybody passes in this
  order. Never change the meaning of a step.
- Optional actions are custom events (`LogCustomEvent`). A path with branches is a journey
  (`production/analytics/journey-events`).
- A step that is logged late completes all steps before it, so a latecomer in a round looks as if they had
  been there from the start. Log only for those who were.
- Limits: 120 events a minute plus 20 for each player, 100 event names, 10 funnels, three custom fields.
  No names and no personal data in fields.
- No comma, double quote or apostrophe in a custom field: Roblox throws the whole event away. Only the Error
  Report says so, nothing in the game does. Look there on the first day.
- Funnels are there after a few hours, the other charts a day later.

## The review after a week

A share near one half has this uncertainty: 20 players 22 points, 50 players 14, 100 players 10, 400 players 5.

| # | Creator Hub | Look at | Counts from | If it is bad, change |
|---|---|---|---|---|
| 1 | Overview | Notice about reduced exposure, analytics terms accepted | 1 player | Title, pictures, description |
| 2 | Monitoring, Error Report | New errors, server and client | 1 error | Fix first |
| 3 | Monitoring, Observability, Sessions | Length of each, then device, frame rate, last event | 1 session; read all while under 100 | The step at which they stop |
| 4 | Audience, Feedback | Every comment | 1 | What repeats |
| 5 | Analytics, Funnel, by platform | The largest drop | about 50 on that platform | Only phones: buttons. All: waiting time, first success |
| 6 | Analytics, Acquisition, Home Recommendations | Play-through, bounce, playtime | When Home has sent players | Play-through: icon, thumbnail, video. Bounce: first minute |
| 7 | Analytics, Retention, Engagement | Day 1, session length | More than 10 daily players and 10 hours, 7 days running | Day 1: core loop. Day 7: goals. Day 30: content, friends |

The dashboard compares with similar games from the 50th to the 90th percentile. There is no fixed "good" number.
Experiments give little below 1,000 daily players. Change numbers through configs, without publishing.

## Keeping players

- Playing with friends is a ranking signal: an invite button where one waits (`CanSendGameInviteAsync`, then
  `PromptGameInvite`). Decide with care about rewards for inviting in a game for children.
- `SocialService:PromptFeedbackSubmissionAsync()` opens Roblox's own rating window. Ask after a good moment.
  Not in Studio, and not
  for the owner.
- Notifications need 100 visits, a player of 13 or older who opted in, and something that concerns that
  player. One a day at most, no time pressure.
- Small updates every two to four weeks on mechanics that exist, large ones every two to three months.
- An event is a reason to come on a certain day. Compare the weeks before, during and after.
