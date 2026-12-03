import { List, Paper, Text, Title } from '@mantine/core'

// the "Coach" section at the bottom of a moment card (nothing when there's no note for it)
export function CoachNote({ text }) {
  if (!text) return null
  return (
    <>
      <Title order={6} mt="md" c="dimmed">Coach</Title>
      <Text size="sm">{text}</Text>
    </>
  )
}

// shown when no moment is active: the game-wide patterns, or the raw answer if the model didn't give JSON
export function PatternsCard({ coaching }) {
  if (!coaching) return null
  return (
    <Paper p="md">
      <Title order={5}>Game patterns</Title>
      {coaching.patterns?.length
        ? <List size="sm" mt="xs">{coaching.patterns.map((p, i) => <List.Item key={i}>{p}</List.Item>)}</List>
        : <Text size="sm" mt="xs" style={{ whiteSpace: 'pre-wrap' }}>{coaching.raw}</Text>}
    </Paper>
  )
}
