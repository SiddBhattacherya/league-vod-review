import { AreaChart } from '@mantine/charts'
import { Group, Paper, Text, Title } from '@mantine/core'

const BLUE = '#4a90e2', RED = '#e04848' // same as the timeline: your team / enemy team

const k = (v) => `${(v / 1000).toFixed(1)}k`
const signedK = (v) => `${v > 0 ? '+' : ''}${k(v)}`
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

// Your team's gold lead minute by minute. Above zero (blue) you're ahead, below (red) behind.
// Click anywhere to jump the video to that minute.
function GoldChart({ points, deaths, duration, time, onSeek }) {
  if (!points?.length || !duration) return null
  const offset = points[0].game_s - points[0].video_s // game clock = video time + offset
  // axis ticks every 5 minutes of game time (0:00, 5:00, ...), placed at their video second
  const ticks = []
  for (let game = 0; game - offset <= duration; game += 300) if (game - offset >= 0) ticks.push(game - offset)
  // the latest per-minute snapshot at or before the playhead (Riot only records gold once a minute)
  const now = points.findLast((p) => p.video_s <= time) ?? points[0]
  return (
    <Paper p="md" mt="sm">
      <Group justify="space-between" mb="xs">
        <Title order={6} c="dimmed">Team gold lead</Title>
        <Text size="sm">
          <Text span c={BLUE}>Your team {k(now.ours)}</Text> · <Text span c={RED}>Enemy {k(now.theirs)}</Text>
          {' · '}{signedK(now.lead)} <Text span c="dimmed">(as of {mmss(now.game_s)})</Text>
        </Text>
      </Group>
      <AreaChart
        h={160}
        data={points}
        dataKey="video_s"
        series={[{ name: 'lead', label: 'Team gold lead', color: BLUE }]} // color is required; the fill uses splitColors
        type="split"
        splitColors={[BLUE, RED]}
        fillOpacity={0.45}
        curveType="linear"
        withDots={false}
        valueFormatter={signedK}
        xAxisProps={{ type: 'number', domain: [0, duration], ticks, tickFormatter: (v) => mmss(v + offset) }}
        referenceLines={[
          { y: 0, color: 'gray.6' },
          ...deaths.map((d) => ({ x: d.video_s, color: RED, label: '💀' })),
          { x: time, color: 'white' },
        ]}
        areaChartProps={{
          // activeLabel = the video_s of the minute under the mouse
          onClick: (state) => state?.activeLabel != null && onSeek(Number(state.activeLabel)),
          style: { cursor: 'pointer' },
        }}
      />
    </Paper>
  )
}

export default GoldChart
