import { Group, Paper, Stack, Text, Title } from '@mantine/core'
import JumpButton from '../timeline/JumpButton.jsx'

// Left column, under the summary: what the coach says to work on next game, each with the moments that show it.
// Coaching saved before focus items existed has none: re-run the coach.
function FocusCard({ coaching, onJump }) {
  if (coaching.raw) return <Paper p="md"><Text size="sm" style={{ whiteSpace: 'pre-wrap' }}>{coaching.raw}</Text></Paper>
  return (
    <Paper p="md">
      <Title order={5}>Focus next game</Title>
      {coaching.focus?.length ? (
        <Stack gap="sm" mt="xs">
          {coaching.focus.map((f) => (
            <div key={f.text}>
              <Text size="sm">{f.text}</Text>
              <Group gap={4} mt={2}>
                {f.moments.map((ref) => {
                  const [kind, time] = ref.split(' ') // "death 11:51"
                  return <JumpButton key={ref} kind={kind} time={time} onJump={onJump} />
                })}
              </Group>
            </div>
          ))}
        </Stack>
      ) : <Text size="sm" c="dimmed" mt="xs">Re-run the coach for focus items.</Text>}
    </Paper>
  )
}

export default FocusCard
