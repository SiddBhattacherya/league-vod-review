import { List, Paper, Text, Title } from '@mantine/core'
import { CoachNote } from './Coaching.jsx'

// One enemy gold spike: how far they out-earned the lobby, and where the gold came from.
function SpikePanel({ spike: s, coach }) {
  if (!s) return null
  return (
    <Paper p="md" className="moment" style={{ '--accent': 'var(--mantine-color-yellow-6)' }}>
      <Title order={4}>{s.from}–{s.to}: {s.champion} gold spike</Title>
      <Text size="sm" my="xs">
        +{s.gold} gold (lobby median +{Math.round(s.lobby_median_gold)}) and +{s.xp} XP
      </Text>
      <Title order={6} c="dimmed">Where it came from</Title>
      <List size="sm">
        <List.Item>{s.kills.length ? `Killed ${s.kills.join(', ')} (+${s.kill_gold} gold)` : 'No kills'}</List.Item>
        {s.assists > 0 && <List.Item>{s.assists} assists</List.Item>}
        {s.structures.map((b, i) => <List.Item key={i}>Took {b}</List.Item>)}
        {s.plates > 0 && <List.Item>{s.plates} tower plates</List.Item>}
        {s.monsters.map((m, i) => <List.Item key={`m${i}`}>{m.toLowerCase().replaceAll('_', ' ')}</List.Item>)}
        <List.Item>{s.cs} CS</List.Item>
      </List>
      <CoachNote text={coach} />
    </Paper>
  )
}

export default SpikePanel
