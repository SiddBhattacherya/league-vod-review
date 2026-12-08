import { Paper, Stack, Text, Title } from '@mantine/core'
import { itemIcon, portrait } from './ddragon.js'
import { championName } from './names.js'
import RiftMap from './RiftMap.jsx'

// one player: portrait (ringed in their team colour, name on hover), then level, items' worth and gold on one line
// and their items under it (two lines, so up to 7 items fit the sidebar)
export function Loadout({ loadout: l, version, color, label }) {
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

// One death: who was in on it (killer + assists, from Riot) and everyone's items, level and gold then:
// you first in blue, a gap, then the enemies in red; then where everyone was when you died.
function DeathPanel({ death, me, ddragonVersion }) {
  if (!death) return null
  const enemies = [death.killer, ...death.assists].filter(Boolean)
  const [you, ...them] = death.loadouts ?? []
  return (
    <Paper p="md" className="moment" style={{ '--accent': 'var(--mantine-color-red-7)' }}>
      <Title order={4}>{death.game_time}: killed by {death.killer ? championName(death.killer) : 'minion/tower'}</Title>
      {enemies.length > 0 && <Text fw={600} size="lg" mt={4}>1v{enemies.length}: {enemies.map(championName).join(', ')}</Text>}
      {you && (
        <Stack gap={6} mt="xs">
          <Loadout loadout={you} version={ddragonVersion} color="var(--mantine-color-blue-5)" label="You" />
          <div className="loadout-gap" />
          {them.map((l) => (
            <Loadout key={l.champion} loadout={l} version={ddragonVersion} color="var(--mantine-color-red-6)"
                     label={championName(l.champion)} />
          ))}
        </Stack>
      )}
      <RiftMap s={death.situation} me={me} version={ddragonVersion} />
    </Paper>
  )
}

export default DeathPanel
