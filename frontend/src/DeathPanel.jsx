import { Badge, Group, List, Paper, Table, Title } from '@mantine/core'

// One death: who killed you, you vs your lane opponent, your HP before. The rest is in <Situation>.
function DeathPanel({ death }) {
  if (!death) return null
  const you = death.situation.you
  const opp = death.lane_opponent
  return (
    <Paper p="md" className="moment" style={{ '--accent': 'var(--mantine-color-red-7)' }}>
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
      <Title order={6} mt="md" c="dimmed">Your HP before</Title>
      <List size="sm">{death.your_hp_before.map((h, i) => <List.Item key={i}>{h}</List.Item>)}</List>
    </Paper>
  )
}

export default DeathPanel
