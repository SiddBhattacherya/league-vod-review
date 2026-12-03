import { AreaChart } from '@mantine/charts'
import { Group, Paper, Text, Title } from '@mantine/core'
import { ReferenceArea } from 'recharts' // Mantine's charts are built on recharts, so its pieces can go inside

const BLUE = '#4a90e2', RED = '#e04848' // same as the timeline: your team / enemy team

const k = (v) => `${(v / 1000).toFixed(1)}k`
const signedK = (v) => `${v > 0 ? '+' : ''}${k(v)}`
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

// Your team's gold lead minute by minute. Above zero (blue) you're ahead, below (red) behind.
// Red bands mark an enemy out-earning the lobby (details in the side panel). Click anywhere to jump there.
function GoldChart({ points, spikes, activeSpike, onHoverSpike, duration, time, onSeek }) {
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
        referenceLines={[{ y: 0, color: 'gray.6' }, { x: time, color: 'white' }]}
        areaChartProps={{
          // activeLabel = the video_s of the minute under the mouse
          onClick: (state) => state?.activeLabel != null && onSeek(Number(state.activeLabel)),
          style: { cursor: 'pointer' },
        }}
      >
        {spikes.map((s) => (
          <ReferenceArea
            key={s.start_s}
            x1={s.video_s}
            x2={s.video_end_s}
            fill={RED}
            fillOpacity={s === activeSpike ? 0.3 : 0.15} // the band the side panel is describing
            label={{ value: s.champion, position: 'insideTop', fill: RED, fontSize: 11 }}
            onMouseEnter={() => onHoverSpike(s)}
            onMouseLeave={() => onHoverSpike(null)}
            onClick={() => onSeek(s.video_s)} // watch from the start of the spike
            style={{ cursor: 'pointer' }}
          />
        ))}
      </AreaChart>
      <Text size="xs" c="dimmed" mt={4}>Red bands: an enemy out-earning the lobby</Text>
    </Paper>
  )
}

export default GoldChart
