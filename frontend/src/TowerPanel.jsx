import { Badge, Group, Paper, Text, Title } from '@mantine/core'
import { CoachNote } from './Coaching.jsx'

// One of your towers or inhibitors going down: who took it, and whether an enemy was spiking. The rest is in <Situation>.
function TowerPanel({ tower: t, coach }) {
  if (!t) return null
  const spike = t.enemy_gold_spike
  return (
    <Paper p="md" className="moment" style={{ '--accent': 'var(--mantine-color-orange-7)' }}>
      <Title order={4}>{t.game_time}: lost {t.structure}</Title>
      <Group gap="xs" mt="xs">
        <Badge color="red" variant="light">{t.taken_by}{t.helpers.length ? '' : ' (alone)'}</Badge>
        {t.helpers.map((h) => <Badge key={h} color="red" variant="outline">{h}</Badge>)}
      </Group>
      {spike && <Text size="sm" mt="xs">During {spike.champion}'s gold spike ({spike.from}–{spike.to})</Text>}
      <CoachNote text={coach} />
    </Paper>
  )
}

export default TowerPanel
