import { portrait, riftMap } from '../../lib/ddragon.js'
import { championName } from '../../lib/names.js'

const MAP_SIZE = 14870 // map coordinates run 0 to ~14870 on both axes; your blue base is bottom-left

// Everyone's portrait on the map at one moment (s = a situation block from the report): your team ringed blue,
// enemies red, you a bit bigger and on top, greyed out if they died in the last 60 s, a dashed ring if the
// position is Riot's once-a-minute one (not seen on your minimap then).
function RiftMap({ s, me, version }) {
  if (!s?.map_positions) return null // reports analysed before the map existed
  const fromMinimap = new Set(s.positions_from_minimap ?? [])
  const hasTrack = Object.keys(s.enemy_last_seen_s ?? {}).length > 0
  const guessed = (c) => hasTrack && !fromMinimap.has(c)
  // hover text: "Sett (dead 17s)", "Garen (you)"
  const label = (c) =>
    `${championName(c)}${c === me ? ' (you)' : ''}${c in s.died_last_60s ? ` (dead ${s.died_last_60s[c]}s)` : ''}` +
    `${guessed(c) ? " (from Riot's minute)" : ''}`
  return (
    <div className="rift">
      <img className="rift-map" src={riftMap(version)} alt="Summoner's Rift" />
      {Object.entries(s.map_positions).map(([c, [x, y]]) => {
        const classes = ['rift-champ', c in s.your_team_positions ? 'ours' : 'theirs', c === me && 'me',
                         c in s.died_last_60s && 'dead', guessed(c) && 'guess'].filter(Boolean).join(' ')
        // map y grows upwards, screen y downwards: flip it
        return <img key={c} className={classes} src={portrait(version, c)} title={label(c)} alt={label(c)}
                    style={{ left: `${(x / MAP_SIZE) * 100}%`, top: `${(1 - y / MAP_SIZE) * 100}%` }} />
      })}
    </div>
  )
}

export default RiftMap
