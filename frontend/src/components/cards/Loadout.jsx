import { Text } from '@mantine/core'
import { itemIcon, portrait } from '../../lib/ddragon.js'

// one player: portrait (ringed in their team colour, name on hover), then level, items' worth and gold on one line
// and their items under it (two lines, so up to 7 items fit the sidebar)
function Loadout({ loadout: l, version, color, label }) {
  return (
    <div className="loadout">
      <img className="portrait" src={portrait(version, l.champion)} title={label} alt={label} style={{ borderColor: color }} />
      <div>
        <Text size="sm">
          {label} · lvl {l.level} · {l.items_worth.toLocaleString()} in items · {l.total_gold.toLocaleString()} gold
        </Text>
        <div className="items">
          {l.items.map((id, j) => <img key={j} src={itemIcon(version, id)} alt="" />)}
        </div>
      </div>
    </div>
  )
}

export default Loadout
