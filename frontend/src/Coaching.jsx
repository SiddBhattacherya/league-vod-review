import { List, Paper, Text, Title } from '@mantine/core'

// Left column: the coach's game-wide patterns (the per-moment tips are in the window over the video),
// or its raw answer if the model didn't reply in JSON.
function PatternsCard({ coaching }) {
  return (
    <Paper p="md">
      <Title order={5}>Game patterns</Title>
      {coaching.patterns?.length
        ? <List size="sm" mt="xs">{coaching.patterns.map((p, i) => <List.Item key={i}>{p}</List.Item>)}</List>
        : <Text size="sm" mt="xs" style={{ whiteSpace: 'pre-wrap' }}>{coaching.raw}</Text>}
    </Paper>
  )
}

export default PatternsCard
