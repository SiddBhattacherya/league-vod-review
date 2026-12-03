import { Badge, Group, List, Paper, Table, Text, Title } from '@mantine/core'

// One death: who killed you, how the game stood, your HP before, and what happened nearby.
function DeathPanel({ death }) {
  if (!death) return <Paper p="md" c="dimmed">Click a 💀 on the timeline to review a death.</Paper>
  const { you, lane_opponent: opp } = death
  const lead = death.team_gold_lead
  return (
    <Paper p="md">
      <Title order={4}>{death.game_time}: killed by {death.killer ?? 'minion/tower'}</Title>
      <Group gap="xs" my="xs">
        {death.assists.length
          ? death.assists.map((a) => <Badge key={a} color="red" variant="light">{a}</Badge>)
          : <Badge color="red" variant="light">solo kill</Badge>}
      </Group>
      <Table>
        <Table.Thead>
          <Table.Tr><Table.Th /><Table.Th>Level</Table.Th><Table.Th>Gold</Table.Th></Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          <Table.Tr><Table.Td>You</Table.Td><Table.Td>{you.level}</Table.Td><Table.Td>{you.total_gold}</Table.Td></Table.Tr>
          <Table.Tr><Table.Td>{opp.champion}</Table.Td><Table.Td>{opp.level}</Table.Td><Table.Td>{opp.total_gold}</Table.Td></Table.Tr>
        </Table.Tbody>
      </Table>
      <Text size="sm" mt="xs">
        Unspent gold: {you.unspent_gold} · Team gold lead:{' '}
        <Text span c={lead >= 0 ? 'blue' : 'red'}>{lead > 0 ? '+' : ''}{lead}</Text>
      </Text>
      <Title order={6} mt="md" c="dimmed">Your HP before</Title>
      <List size="sm">{death.your_hp_before.map((h, i) => <List.Item key={i}>{h}</List.Item>)}</List>
      <Title order={6} mt="md" c="dimmed">Nearby events</Title>
      <List size="sm">{death.nearby_events.map((e, i) => <List.Item key={i}>{e}</List.Item>)}</List>
    </Paper>
  )
}

export default DeathPanel
