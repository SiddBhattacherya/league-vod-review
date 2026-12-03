import { Badge, Paper, Table, Text, Title } from '@mantine/core'
import { CoachNote } from './Coaching.jsx'
import { prettify } from './names.js'

// One dragon/baron/herald/grubs: who took it, the dragon count, and for the enemy's, how far your team was.
function ObjectivePanel({ objective: o, coach }) {
  if (!o) return null
  const d = o.dragons
  return (
    <Paper p="md" className="moment" style={{ '--accent': 'var(--mantine-color-violet-6)' }}>
      <Title order={4}>{o.game_time}: {o.ours ? 'your team' : 'enemy'} took {prettify(o.what)}</Title>
      <Badge color={o.ours ? 'blue' : 'red'} variant="light" mt="xs">{o.taken_by}</Badge>
      {o.kind === 'dragon' && (
        <Text size="sm" mt="xs">
          Dragons: you {d.yours} · enemy {d.enemy}{(d.yours === 3 || d.enemy === 3) ? ' (soul point)' : ''}
        </Text>
      )}
      {o.your_team_distance && (
        <>
          <Title order={6} mt="md" c="dimmed">Your team's distance to the pit (straight line)</Title>
          <Table>
            <Table.Thead>
              <Table.Tr><Table.Th /><Table.Th>2 min before</Table.Th><Table.Th>1 min before</Table.Th></Table.Tr>
            </Table.Thead>
            <Table.Tbody>
              {Object.entries(o.your_team_distance).map(([champ, rows]) => (
                <Table.Tr key={champ}>
                  <Table.Td>{champ}</Table.Td>
                  {rows.map((r) => (
                    <Table.Td key={r.minutes_before}>
                      {r.distance} (~{r.travel_s}s){r.source === 'minute' ? '*' : ''}
                    </Table.Td>
                  ))}
                </Table.Tr>
              ))}
            </Table.Tbody>
          </Table>
          <Text size="xs" c="dimmed">From the minimap; * = not on it then (dead or hidden), so Riot's nearest minute</Text>
        </>
      )}
      <CoachNote text={coach} />
    </Paper>
  )
}

export default ObjectivePanel
