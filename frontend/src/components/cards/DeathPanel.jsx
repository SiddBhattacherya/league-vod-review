import { Paper, Stack, Text, Title } from '@mantine/core'
import { championName } from '../../lib/names.js'
import Loadout from './Loadout.jsx'
import RiftMap from './RiftMap.jsx'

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
