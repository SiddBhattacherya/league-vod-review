import { useElementSize } from '@mantine/hooks'
import { useState } from 'react'
import { isLost } from '../../lib/moments.js'
import { prettify } from '../../lib/names.js'

// Riot's dragon types -> icon file names (icons come from scripts/download_icons.py)
const DRAGONS = {
  FIRE_DRAGON: 'dragon_infernal', WATER_DRAGON: 'dragon_ocean', EARTH_DRAGON: 'dragon_mountain',
  AIR_DRAGON: 'dragon_cloud', HEXTECH_DRAGON: 'dragon_hextech', CHEMTECH_DRAGON: 'dragon_chemtech',
  ELDER_DRAGON: 'dragon_elder',
}
const ICONS = { baron: 'baron', herald: 'riftherald', grubs: 'grub', tower: 'tower', inhibitor: 'inhibitor' }
const STRUCTURES = new Set(['tower', 'inhibitor']) // grey icons: drawn in the team's colour instead
const iconFor = (o) => (o.kind === 'dragon' ? DRAGONS[o.what] : ICONS[o.kind])

// also used by <CoachWindow>
export function ObjectiveIcon({ objective }) {
  const file = iconFor(objective)
  if (!file) return '❔'
  const url = `/icons/${file}.png`
  if (STRUCTURES.has(objective.kind)) {
    // the icon's shape as a mask over the team colour (set by .ours / .theirs), with the icon itself multiplied
    // on top to keep its shading; the outer span draws the outline (a filter on the masked span gets masked away)
    return (
      <span className="outlined">
        <span className={`tinted ${objective.kind}`} style={{ maskImage: `url(${url})`, backgroundImage: `url(${url})` }} />
      </span>
    )
  }
  return <img src={url} alt={objective.kind} />
}


// the lines of text in a marker's hover popup
function deathText(d) {
  const assists = d.assists.length ? `assists: ${d.assists.join(', ')}` : 'solo'
  return [`${d.game_time}  ${d.killer ?? 'Minion/tower'} killed you`, assists]
}

function killText(k) {
  return [`${k.game_time}  You killed ${k.victim}`, k.assists.length ? `assists: ${k.assists.join(', ')}` : 'solo']
}

function objectiveText(o) {
  if (STRUCTURES.has(o.kind)) {
    return [`${o.game_time}  ${o.ours ? `Your team destroyed the enemy ${o.what}` : `Enemy team destroyed your ${o.what}`}`]
  }
  return [`${o.game_time}  ${o.ours ? 'Your team' : 'Enemy team'} took ${prettify(o.what)}`]
}

const FIGHT_ROW = 26, OBJECTIVE_ROW = 26 // px per row of markers
const GAP = 24 // px: markers closer than this would overlap, so the later one goes down a row

// which row each marker goes in: the first row where it's GAP px clear of the last marker placed there
// (rows[i] is the row of items[i])
function stackRows(items, x) {
  const lastX = [] // x of the right-most marker in each row so far
  const rows = []
  const byX = items.map((_, i) => i).sort((a, b) => x(items[a]) - x(items[b]))
  for (const i of byX) {
    let row = lastX.findIndex((last) => x(items[i]) - last >= GAP)
    if (row === -1) row = lastX.length // no room in any row: start a new one
    lastX[row] = x(items[i])
    rows[i] = row
  }
  return rows
}

// A bar under the video: skulls for your deaths, swords for your kills, icons for objectives,
// a white line at the current time. Click a marker to jump to just before it (paused), or anywhere else to seek there;
// a death, kill or lost objective also shows its card (onSelect), and is drawn bigger while its card is up.
// Markers that would overlap stack into extra rows, so each one can be clicked.
function Timeline({ deaths, kills, objectives, duration, time, leadS, activeDeath, activeKill, activeObjective, onSeek, onJump, onSelect }) {
  const [hover, setHover] = useState(null) // { left, lines } while the mouse is over a marker
  const { ref, width } = useElementSize() // the bar's width in px, to know which markers would overlap
  if (!duration) return null
  const pct = (s) => `${(100 * s) / duration}%`
  const px = (m) => (m.video_s / duration) * width

  // deaths and kills share rows (they bunch up in the same fights); objectives get their own rows below
  const fights = [...deaths.map((d) => ({ ...d, isDeath: true })), ...kills]
  const fightRows = stackRows(fights, px)
  const objectiveRows = stackRows(objectives, px)
  const fightHeight = FIGHT_ROW * (Math.max(-1, ...fightRows) + 1 || 1)
  const height = fightHeight + OBJECTIVE_ROW * (Math.max(-1, ...objectiveRows) + 1 || 1) + 4

  const seekToClick = (e) => {
    const box = e.currentTarget.getBoundingClientRect()
    onSeek(((e.clientX - box.left) / box.width) * duration)
  }
  const jump = (e, s) => {
    e.stopPropagation() // don't also trigger the bar's click
    onJump(s - leadS) // a moment: jump to just before it and pause
  }
  const select = (e, kind, gameTime) => {
    e.stopPropagation()
    onSelect(kind, gameTime) // jumps there too
  }

  return (
    <div className="timeline" ref={ref} style={{ height }} onClick={seekToClick}>
      {/* a thin line through the bar at each marker; drawn first so markers sit on top */}
      {deaths.map((d) => <div key={`d${d.video_s}`} className="tick death" style={{ left: pct(d.video_s) }} />)}
      {kills.map((k) => <div key={`k${k.video_s}`} className="tick kill" style={{ left: pct(k.video_s) }} />)}
      {objectives.map((o, i) => (
        <div key={`o${i}`} className={o.ours ? 'tick ours' : 'tick theirs'} style={{ left: pct(o.video_s) }} />
      ))}
      <div className="playhead" style={{ left: pct(time) }} />
      {fights.map((m, i) => (
        <button
          key={`${m.isDeath ? 'd' : 'k'}${m.video_s}`}
          className={`marker ${m.isDeath ? 'death' : 'kill'}${m.game_time === (m.isDeath ? activeDeath : activeKill) ? ' active' : ''}`}
          style={{ left: pct(m.video_s), top: 2 + FIGHT_ROW * fightRows[i] }}
          onClick={(e) => select(e, m.isDeath ? 'death' : 'kill', m.game_time)}
          onMouseEnter={() => setHover({ left: pct(m.video_s), lines: m.isDeath ? deathText(m) : killText(m) })}
          onMouseLeave={() => setHover(null)}
        >
          {m.isDeath ? '💀' : '⚔️'}
        </button>
      ))}
      {objectives.map((o, i) => (
        <button
          key={i}
          className={`marker objective ${o.ours ? 'ours' : 'theirs'}${isLost(o) && o.game_time === activeObjective ? ' active' : ''}`}
          style={{ left: pct(o.video_s), top: fightHeight + 4 + OBJECTIVE_ROW * objectiveRows[i] }}
          onClick={(e) => (isLost(o) ? select(e, 'objective', o.game_time) : jump(e, o.video_s))}
          onMouseEnter={() => setHover({ left: pct(o.video_s), lines: objectiveText(o) })}
          onMouseLeave={() => setHover(null)}
        >
          <ObjectiveIcon objective={o} />
        </button>
      ))}
      {hover && (
        <div className="popup" style={{ left: hover.left }}>
          {hover.lines.map((line, i) => <div key={i}>{line}</div>)}
        </div>
      )}
    </div>
  )
}

export default Timeline
