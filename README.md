# League VOD Review Assistant

A local web app for reviewing your own League of Legends games. You give it a recording of the game and
the match ID. It marks your deaths, lost towers, objectives and enemy gold spikes on the video, shows what
the game looked like at each of those moments, and asks an LLM for coaching on them.

<!-- demo video goes here: on github.com, edit this file and drag media/demo.mp4 onto this line.
     GitHub uploads it and puts a link here that plays as a video. -->

![Reviewing a game: coach tip over the video, timeline, and the facts for the current moment](media/review.png)

## Features

- **Key Moment Timeline** with your deaths, your kills, objectives and towers. Click a marker to
  jump to 15 seconds before it.
- **Key Moment Summaries** next to the video:
  - for a death: who killed you, your abilities and summoners 5 s and 1 s before (ready, on cooldown, or
    crowd-controlled, read from the HUD), and your HP over the 20 s before
  - for a lost tower or an objective: who took it, and how far your teammates were from it a minute or two
    before
  - for everything: where all 10 players were, how long each enemy had been missing from your minimap,
    who had just died, and the gold difference
- **Gold Chart** of your team's lead over the game, with red bands where an enemy earned far more than
  the rest of the lobby, and what that gold came from (kills, towers, plates, farm).
- **AI Coach**: a short tip over the video at each key moment, and the patterns that cost you the most
  across the game. It works with any OpenAI-compatible API (including OpenRouter's free models) or
  Anthropic's.

![A split push: Master Yi takes a tower alone while both teams fight mid](media/split-push.png)

![An enemy baron: how far each teammate was from the pit beforehand](media/baron.png)

## How it works

- **Riot API.** The match timeline gives every kill, objective and tower, plus each player's gold and
  position once a minute.
- **Syncing the video to the game.** The in-game timer is read every 30 s, so a game time can be found in
  the video even across pauses.
- **Reading the HUD.** HP and cooldown numbers are read by template matching against digit images cut from
  real frames. Whether an ability is ready, crowd-controlled or greyed out comes from the icon's colour.
- **Tracking the minimap.** Champion icons are found by their blue or red ring. Riot's once-a-minute
  positions are used to learn, for each game, what every champion's icon looks like (so skins don't matter)
  and how minimap pixels map to the game map. Then every champion is tracked once a second.
- **The coach** only gets the facts as JSON, never video frames. Abilities are described to it from Riot's
  Data Dragon, so it knows what each one does.

## Limitations

- It only works on recordings like mine: 1920x1080, from the player's view, with my HUD settings.
  The HUD and minimap positions are fixed pixel boxes.
- Riot only records positions once a minute, and the minimap misses champions hidden under other icons, so
  some positions are up to 30 s old (the UI marks these).
- The coach can still get details wrong. The facts it was given are shown next to its tips, so you can
  check.

## Setup

Python 3.12+ and Node.js.

```
pip install -e ".[dev]"
cd frontend && npm install && npm run build && cd ..
python scripts/download_icons.py   # objective icons for the timeline (Riot art, not committed)
```

Create a `.env` file in the repo root (it's gitignored):

```
RIOT_API_KEY=...        # from developer.riotgames.com (development keys expire every 24 hours)
RIOT_ID=Name#TAG        # your Riot ID, to find you in the match

# for the coach, either Anthropic:
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=...
# or any OpenAI-compatible API, e.g. OpenRouter:
LLM_PROVIDER=openai
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_API_KEY=...
LLM_MODEL=...           # a model id from openrouter.ai/models (ids ending in :free cost nothing)
```

## Usage

```
python -m vodreview analyze path/to/recording.mp4 NA1_1234567890   # about 4 minutes for a 45 minute game
python -m vodreview coach NA1_1234567890                           # one LLM request, 1-2 minutes
python -m vodreview serve                                          # then open http://localhost:8000
```

`analyze` writes `data/reports/<match_id>.json` (and a Markdown summary). `coach` adds the coaching to the
same file, so it can be re-run without re-analysing.

Tests: `pytest`.

## Disclaimer

LeagueVodReviewAssistant isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games
or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated
properties are trademarks or registered trademarks of Riot Games, Inc.
