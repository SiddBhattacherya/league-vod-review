import { useState } from 'react'

// Riot's dragon types -> icon file names (icons come from scripts/download_icons.py)
const DRAGONS = {
  FIRE_DRAGON: 'dragon_infernal', WATER_DRAGON: 'dragon_ocean', EARTH_DRAGON: 'dragon_mountain',
  AIR_DRAGON: 'dragon_cloud', HEXTECH_DRAGON: 'dragon_hextech', CHEMTECH_DRAGON: 'dragon_chemtech',
  ELDER_DRAGON: 'dragon_elder',
}
const ICONS = { baron: 'baron', herald: 'riftherald', grubs: 'grub', tower: 'tower', inhibitor: 'inhibitor' }
const STRUCTURES = new Set(['tower', 'inhibitor']) // grey icons: drawn in the team's colour instead
const iconFor = (o) => (o.kind === 'dragon' ? DRAGONS[o.what] : ICONS[o.kind])

function ObjectiveIcon({ objective }) {
  const file = iconFor(objective)
  if (!file) return '❔'
  const url = `/icons/${file}.png`
  if (STRUCTURES.has(objective.kind)) {
    // the icon's shape as a mask over a block of the team colour (set by .ours / .theirs)
    return <span className={`tinted ${objective.kind}`} style={{ maskImage: `url(${url})` }} />
  }
  return <img src={url} alt={objective.kind} />
}

// "HEXTECH_DRAGON" -> "Hextech Dragon", with a few names Riot spells differently
const NAMES = { HORDE: 'Void Grubs', RIFTHERALD: 'Rift Herald' }
const prettify = (what) =>
  NAMES[what] ?? what.toLowerCase().split('_').map((w) => w[0].toUpperCase() + w.slice(1)).join(' ')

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

// A bar under the video: skulls for your deaths, swords for your kills, icons for objectives,
// a white line at the current time. Click a marker to jump to just before it, or anywhere else to seek there.
function Timeline({ deaths, kills, objectives, duration, time, leadS, active, activeObjective, onSeek }) {
  const [hover, setHover] = useState(null) // { left, lines } while the mouse is over a marker
  if (!duration) return null
  const pct = (s) => `${(100 * s) / duration}%`

  const seekToClick = (e) => {
    const box = e.currentTarget.getBoundingClientRect()
    onSeek(((e.clientX - box.left) / box.width) * duration)
  }
  const jump = (e, s) => {
    e.stopPropagation() // don't also trigger the bar's click
    onSeek(s - leadS)
  }

  return (
    <div className="timeline" onClick={seekToClick}>
      {/* a thin line through the bar at each marker; drawn first so markers sit on top */}
      {deaths.map((d) => <div key={`d${d.video_s}`} className="tick death" style={{ left: pct(d.video_s) }} />)}
      {kills.map((k) => <div key={`k${k.video_s}`} className="tick kill" style={{ left: pct(k.video_s) }} />)}
      {objectives.map((o, i) => (
        <div key={`o${i}`} className={o.ours ? 'tick ours' : 'tick theirs'} style={{ left: pct(o.video_s) }} />
      ))}
      <div className="playhead" style={{ left: pct(time) }} />
      {deaths.map((d) => (
        <button
          key={d.video_s}
          className={d === active ? 'marker death active' : 'marker death'}
          style={{ left: pct(d.video_s) }}
          onClick={(e) => jump(e, d.video_s)}
          onMouseEnter={() => setHover({ left: pct(d.video_s), lines: deathText(d) })}
          onMouseLeave={() => setHover(null)}
        >
          💀
        </button>
      ))}
      {kills.map((k) => (
        <button
          key={`k${k.video_s}`}
          className="marker kill"
          style={{ left: pct(k.video_s) }}
          onClick={(e) => jump(e, k.video_s)}
          onMouseEnter={() => setHover({ left: pct(k.video_s), lines: killText(k) })}
          onMouseLeave={() => setHover(null)}
        >
          ⚔️
        </button>
      ))}
      {objectives.map((o, i) => (
        <button
          key={i}
          className={`marker objective ${o.ours ? 'ours' : 'theirs'}${o === activeObjective ? ' active' : ''}`}
          style={{ left: pct(o.video_s) }}
          onClick={(e) => jump(e, o.video_s)}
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
