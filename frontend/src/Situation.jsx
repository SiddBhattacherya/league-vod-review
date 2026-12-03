import { List, Paper, Table, Text, Title } from '@mantine/core'

const ZONES = ['top', 'mid', 'bot', 'jungle', 'base']

// champions in one zone, from a {champion: zone} map
const inZone = (positions, zone) => Object.keys(positions).filter((c) => positions[c] === zone)

// The state of the game at the moment being reviewed: shared by deaths, lost towers and gold spikes.
function Situation({ situation: s, me }) {
  const fromMinimap = new Set(s.positions_from_minimap ?? [])
  const hasTrack = s.positions_from_minimap !== undefined && Object.keys(s.enemy_last_seen_s ?? {}).length > 0
  // "Sett (dead 17s)", "Garen (you)"; with a minimap track, * marks a position from Riot's nearest minute instead
  const label = (c) =>
    `${c}${c === me ? ' (you)' : ''}${c in s.died_last_60s ? ` (dead ${s.died_last_60s[c]}s)` : ''}` +
    `${hasTrack && !fromMinimap.has(c) ? '*' : ''}`
  // enemies not on your minimap right now, and how long since they were: "MasterYi 51s", "Camille never"
  const unseen = Object.entries(s.enemy_last_seen_s ?? {}).filter(([, ago]) => ago === null || ago > 3)
  const zones = ZONES.filter((z) => inZone(s.enemy_positions, z).length || inZone(s.your_team_positions, z).length)
  const lead = s.team_gold.yours - s.team_gold.enemy
  return (
    <Paper p="md">
      <Title order={5}>Situation at {s.game_time}</Title>
      {/* where everyone was (minimap, or Riot's nearest minute); only zones with someone in them */}
      <Table mt="xs">
        <Table.Thead>
          <Table.Tr><Table.Th /><Table.Th>Enemy</Table.Th><Table.Th>Your team</Table.Th></Table.Tr>
        </Table.Thead>
        <Table.Tbody>
          {zones.map((z) => (
            <Table.Tr key={z}>
              <Table.Td>{z}</Table.Td>
              <Table.Td>{inZone(s.enemy_positions, z).map(label).join(', ')}</Table.Td>
              <Table.Td>{inZone(s.your_team_positions, z).map(label).join(', ')}</Table.Td>
            </Table.Tr>
          ))}
        </Table.Tbody>
      </Table>
      <Text size="xs" c="dimmed">
        {hasTrack
          ? 'Positions from the minimap within 3 s; * = not on the minimap then, so Riot\'s nearest minute'
          : 'Positions from the nearest minute (Riot records them once a minute)'}
      </Text>
      {unseen.length > 0 && (
        <Text size="sm" mt="xs">
          Not on your minimap: {unseen.map(([c, ago]) => `${c} ${ago === null ? '(not seen yet)' : `${ago}s`}`).join(', ')}
        </Text>
      )}
      {s.in_base_5_min.length > 0 && (
        <Text size="sm" mt="xs">In base for 5+ min: <Text span c="red">{s.in_base_5_min.join(', ')}</Text></Text>
      )}
      <Text size="sm" mt="xs">
        You: level {s.you.level}, {s.you.cs} CS, {s.you.total_gold} gold ({s.you.unspent_gold} unspent)
      </Text>
      <Text size="sm">
        Team gold {s.team_gold.yours} vs {s.team_gold.enemy}{' '}
        <Text span c={lead >= 0 ? 'blue' : 'red'}>({lead > 0 ? '+' : ''}{lead})</Text>
      </Text>
      <Title order={6} mt="md" c="dimmed">Nearby events</Title>
      <List size="sm">{s.nearby_events.map((e, i) => <List.Item key={i}>{e}</List.Item>)}</List>
    </Paper>
  )
}

export default Situation
