import { Paper, Stack, Text, Title } from '@mantine/core'
import { championName, prettify } from '../../lib/names.js'
import Loadout from './Loadout.jsx'
import RiftMap from './RiftMap.jsx'

// Riot's monster names -> what players call them
const NAMES = {
  AIR_DRAGON: 'Cloud Drake', FIRE_DRAGON: 'Infernal Drake', WATER_DRAGON: 'Ocean Drake', EARTH_DRAGON: 'Mountain Drake',
  HEXTECH_DRAGON: 'Hextech Drake', CHEMTECH_DRAGON: 'Chemtech Drake', ELDER_DRAGON: 'Elder Dragon',
  BARON_NASHOR: 'Baron', RIFTHERALD: 'Rift Herald',
}
const sum = (loadouts, key) => loadouts.reduce((n, l) => n + l[key], 0)

// one team's players in a box in the team colour, its total gold and items' worth on top
function Team({ name, loadouts, color, me, version }) {
  return (
    <div className="team" style={{ borderColor: color }}>
      <Text size="sm" fw={600}>
        {name}: {sum(loadouts, 'total_gold').toLocaleString()} gold · {sum(loadouts, 'items_worth').toLocaleString()} in items
      </Text>
      <Stack gap={6} mt={6}>
        {loadouts.map((l) => (
          <Loadout key={l.champion} loadout={l} version={version} color={color}
                   label={l.champion === me ? 'You' : championName(l.champion)} />
        ))}
      </Stack>
    </div>
  )
}

// An objective the enemy took: should your team have fought for it? Each team's gold and items at the take,
// and where everyone was 30 s before (when you'd decide whether to contest).
function LostObjectivePanel({ objective: o, me, ddragonVersion: v }) {
  if (!o) return null
  const ours = (o.loadouts ?? []).filter((l) => l.ours)
  const theirs = (o.loadouts ?? []).filter((l) => !l.ours)
  const d = o.dragons
  return (
    <Paper p="md" className="moment" style={{ '--accent': 'var(--mantine-color-red-7)' }}>
      <Title order={4}>{o.game_time}: Lost {NAMES[o.what] ?? prettify(o.what)}</Title>
      <Text size="sm" mt={4}>
        Taken by {championName(o.taken_by)}
        {o.kind === 'dragon' && ` · dragons: you ${d.yours}, enemy ${d.enemy}${d.enemy === 4 ? ' (their soul)' : ''}`}
      </Text>
      {o.before && (
        <>
          <Title order={6} mt="md" c="dimmed">30 s before</Title>
          <RiftMap s={o.before} me={me} version={v} />
        </>
      )}
      {ours.length > 0 && (
        <Stack gap="sm" mt="md">
          <Team name="Your team" loadouts={ours} color="var(--mantine-color-blue-5)" me={me} version={v} />
          <Team name="Enemy team" loadouts={theirs} color="var(--mantine-color-red-6)" me={me} version={v} />
        </Stack>
      )}
    </Paper>
  )
}

export default LostObjectivePanel
