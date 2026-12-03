import { Badge, Group, List, Paper, Table, Text, Title } from '@mantine/core'

const ZONES = ['top', 'mid', 'bot', 'jungle', 'base']

// champions in one zone, from a {champion: zone} map
const inZone = (positions, zone) => Object.keys(positions).filter((c) => positions[c] === zone)

// One of your towers or inhibitors going down: who took it, where all 10 players were, how the game stood.
function TowerPanel({ tower: t, me }) {
  if (!t) return null
  const spike = t.enemy_gold_spike
  return (
    <Paper p="md">
      <Title order={4}>{t.game_time}: lost {t.structure}</Title>
      <Group gap="xs" my="xs">
        <Badge color="red" variant="light">{t.taken_by}{t.helpers.length ? '' : ' (alone)'}</Badge>
        {t.helpers.map((h) => <Badge key={h} color="red" variant="outline">{h}</Badge>)}
      </Group>
      {/* where everyone was, at the nearest per-minute snapshot; only zones with someone in them */}
      <Table>
        <Table.Thead>
          <Table.Tr><Table.Th /><Table.Th>Enemy</Table.Th><Table.Th>Your team</Table.Th></Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {ZONES.filter((z) => inZone(t.enemy_positions, z).length || inZone(t.your_team_positions, z).length).map((z) => (
            <Table.Tr key={z}>
              <Table.Td>{z}</Table.Td>
              <Table.Td>{inZone(t.enemy_positions, z).join(', ')}</Table.Td>
              <Table.Td>{inZone(t.your_team_positions, z).map((c) => (c === me ? `${c} (you)` : c)).join(', ')}</Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
      <Text size="xs" c="dimmed">Positions from the nearest minute (Riot records them once a minute)</Text>
      {t.in_base_5_min.length > 0 && (
        <Text size="sm" mt="xs">In base for 5+ min: <Text span c="red">{t.in_base_5_min.join(', ')}</Text></Text>
      )}
      <Text size="sm" mt="xs">
        You: level {t.you.level}, {t.you.cs} CS, {t.you.total_gold} gold · Team gold {t.team_gold.yours} vs {t.team_gold.enemy}
      </Text>
      {spike && <Text size="sm" mt="xs">During {spike.champion}'s gold spike ({spike.from}–{spike.to})</Text>}
      <Title order={6} mt="md" c="dimmed">Nearby events</Title>
      <List size="sm">{t.nearby_events.map((e, i) => <List.Item key={i}>{e}</List.Item>)}</List>
    </Paper>
  )
}

export default TowerPanel
