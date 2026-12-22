import { AreaChart } from '@mantine/charts'
import { Group, Paper, Text, Title } from '@mantine/core'
import { useState } from 'react'
import { ReferenceArea } from 'recharts' // Mantine's charts are built on recharts, so its pieces can go inside
import { portrait } from '../../lib/ddragon.js'
import { championName } from '../../lib/names.js'

const BLUE = '#4a90e2', RED = '#e04848' // same as the timeline: your team / enemy team

const k = (v) => `${(v / 1000).toFixed(1)}k`
const signedK = (v) => `${v > 0 ? '+' : ''}${k(v)}`
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

// where an enemy's gold came from during a spike, one line each (Riot gives a gold figure for kills only)
function sources(s) {
  const n = (count, one, many) => `${count} ${count === 1 ? one : many}`
  return [
    s.kills.length > 0 && `${n(s.kills.length, 'kill', 'kills')} (${s.kills.map(championName).join(', ')}): ${s.kill_gold.toLocaleString()} gold`,
    s.assists > 0 && n(s.assists, 'assist', 'assists'),
    s.cs > 0 && `${s.cs} CS`,
    s.structures.length > 0 && s.structures.join(', '),
    s.plates > 0 && n(s.plates, 'tower plate', 'tower plates'),
    s.monsters.length > 0 && s.monsters.join(', '),
  ].filter(Boolean)
}

// the card next to the mouse over a red band: who spiked, by how much, and how
function SpikeCard({ spike: s, version, x, flip }) {
  return (
    <div className={`spike-card${flip ? ' flip' : ''}`} style={{ left: x }}>
      <Group gap="xs" wrap="nowrap">
        <img className="portrait" src={portrait(version, s.champion)} alt="" style={{ borderColor: RED }} />
        <div>
          <Text size="sm" fw={600}>{championName(s.champion)} +{s.gold.toLocaleString()} gold</Text>
          <Text size="xs" c="dimmed">{s.from}–{s.to} · lobby median +{Math.round(s.lobby_median_gold).toLocaleString()}</Text>
        </div>
      </Group>
      {sources(s).map((line) => <Text key={line} size="xs" mt={2}>{line}</Text>)}
    </div>
  )
}

// Your team's gold lead minute by minute. Above zero (blue) you're ahead, below (red) behind.
// Red bands mark an enemy out-earning the lobby (hover one for how). Click anywhere to jump there.
function GoldChart({ points, spikes, activeSpike, onHoverSpike, duration, time, onSeek, onJump, ddragonVersion }) {
  const [hover, setHover] = useState(null) // { spike, x }: the band under the mouse, and the mouse's x in the chart box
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
      {/* the box works out which band the mouse is over itself, by checking each band's place on screen
          (the chart's own enter/leave events on bands are unreliable: moving band to band can leave a card stuck) */}
      <div
        className="gold-chart"
        onMouseMove={(e) => {
          const box = e.currentTarget.getBoundingClientRect()
          const i = [...e.currentTarget.querySelectorAll('.spike-band')].findIndex((band) => {
            const r = band.getBoundingClientRect()
            return e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom
          })
          const spike = spikes[i] ?? null // the bands are drawn in the same order as `spikes`
          if (spike !== hover?.spike) onHoverSpike(spike)
          setHover(spike && { spike, x: e.clientX - box.left })
        }}
        onMouseLeave={() => {
          onHoverSpike(null)
          setHover(null)
        }}
      >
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
            className="spike-band"
            x1={s.video_s}
            x2={s.video_end_s}
            fill={RED}
            fillOpacity={s === activeSpike ? 0.3 : 0.15} // the band under the mouse, or the one the video is in
            label={{ value: s.champion, position: 'insideTop', fill: RED, fontSize: 11 }}
            onClick={() => onJump(s.video_s)} // the start of the spike, paused
            style={{ cursor: 'pointer' }}
          />
        ))}
      </AreaChart>
      {hover && <SpikeCard spike={hover.spike} version={ddragonVersion} x={hover.x} flip={hover.spike.video_s > duration / 2} />}
      </div>
      <Text size="xs" c="dimmed" mt={4}>Red bands: an enemy out-earning the lobby</Text>
    </Paper>
  )
}

export default GoldChart
