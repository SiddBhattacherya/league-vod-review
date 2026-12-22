import { Group, Paper, Stack, Text, Title } from '@mantine/core'
import { goldColor, signed } from '../../lib/gold.js'
import JumpButton from '../timeline/JumpButton.jsx'

// a count with a button per moment
function Row({ label, kind, times, onJump }) {
  return (
    <div>
      <Text size="sm">{label}: <b>{times.length}</b></Text>
      <Group gap={4} mt={2}>{times.map((t) => <JumpButton key={t} kind={kind} time={t} onJump={onJump} />)}</Group>
    </div>
  )
}

// one ranked moment: its button, your team's gold change over the next 90 s, and what was lost or taken
function Ranked({ kind, m, label, things, verb, onJump }) {
  return (
    <Group gap="xs" wrap="nowrap" align="baseline">
      <JumpButton kind={kind} time={m.game_time} onJump={onJump} />
      <Text size="sm">
        {label && `${label} · `}<Text span c={goldColor(m.gold)}>{signed(m.gold)}</Text> gold in 90 s
        {things.length > 0 && ` · ${verb} ${things.join(', ')}`}
      </Text>
    </Group>
  )
}

// Left column: the game in numbers (summary.py, no LLM) and its key moments, biggest first
function Summary({ summary: s, onJump }) {
  const phases = s.deaths_by_phase
  return (
    <Paper p="md">
      <Title order={5}>Game summary</Title>
      {/* three bordered sections: the numbers, costliest deaths, best kills */}
      <Stack gap="sm" mt="xs" className="section">
        <Text size="sm">
          Deaths <b>{Object.values(phases).flat().length}</b>: laning {phases.laning.length} · mid {phases.mid.length} · late {phases.late.length}
        </Text>
        {Object.entries(s.died_with_ready).map(([slot, times]) =>
          times.length > 0 && <Row key={slot} label={`Died with ${slot} ready`} kind="death" times={times} onJump={onJump} />)}
        <Text size="sm">
          Team gold lead:{' '}
          {Object.entries(s.gold_lead_at).map(([min, lead]) => (
            <span key={min}>{min} min <Text span c={goldColor(lead)}>{signed(lead)}</Text>{'   '}</span>
          ))}
        </Text>
        {s.enemy_objectives.length > 0 && (
          <Row label={`Enemy objectives you were near (of ${s.enemy_objectives.length})`} kind="objective"
               times={s.near_enemy_objectives} onJump={onJump} />
        )}
      </Stack>
      <div className="section">
        <Title order={6} c="dimmed">Costliest deaths</Title>
        <Text size="xs" c="dimmed">
          How much your team's gold lead changed in the 90 s after each death (your bounty, plus anything the enemy
          got off it), and what your team lost in that time.
        </Text>
        <Stack gap={6} mt={4}>
          {s.costliest_deaths.slice(0, 5).map((d) =>
            <Ranked key={d.game_time} kind="death" m={d} things={d.lost} verb="lost" onJump={onJump} />)}
        </Stack>
      </div>
      <div className="section">
        <Title order={6} c="dimmed">Best kills</Title>
        <Text size="xs" c="dimmed">The same for your kills: what your team gained in the 90 s after.</Text>
        <Stack gap={6} mt={4}>
          {s.best_kills.map((k) =>
            <Ranked key={k.game_time} kind="kill" m={k} label={k.victim} things={k.took} verb="took" onJump={onJump} />)}
        </Stack>
      </div>
    </Paper>
  )
}

export default Summary
