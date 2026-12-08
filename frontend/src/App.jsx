import { AppShell, Button, Chip, Group, Paper, ScrollArea, Select, Stack, Text, Title } from '@mantine/core'
import { useHotkeys } from '@mantine/hooks'
import { useEffect, useRef, useState } from 'react'
import CoachWindow from './CoachWindow.jsx'
import FocusCard from './Coaching.jsx'
import DeathPanel from './DeathPanel.jsx'
import GoldChart from './GoldChart.jsx'
import LostObjectivePanel from './LostObjectivePanel.jsx'
import Summary from './Summary.jsx'
import { isLost } from './moments.js'
import { championName } from './names.js'
import Timeline from './Timeline.jsx'

// `npm run build:demo` makes a page with no Python server behind it: the report and video are plain
// files next to it (uploaded to /demo/). The normal build talks to `python -m vodreview serve`.
const DEMO = import.meta.env.MODE === 'demo'
const urls = {
  reports: DEMO ? '/demo/reports.json' : '/api/reports',
  report: (id) => (DEMO ? `/demo/${id}.json` : `/api/reports/${id}`),
  video: (id) => (DEMO ? `/demo/${id}.mp4` : `/api/reports/${id}/video`),
}

// where each kind of moment lives in the report (the names the summary and coach use)
const LISTS = { death: 'deaths', kill: 'kills', tower: 'towers_lost', objective: 'objective_moments', spike: 'enemy_gold_spikes' }

const LEAD_S = 15// jump this far before a death, to watch the lead-up
const WINDOW_BEFORE_S = 30, WINDOW_AFTER_S = 15 // a marker is "active" from 30 s before to 15 s after it

// the marker being reviewed (or undefined): the playhead is inside its window,
// and of those, it's the one a click would have jumped to most recently
function activeMarker(markers, time) {
  const distance = (m) => Math.abs(m.video_s - LEAD_S - time)
  return markers
    .filter((m) => time >= m.video_s - WINDOW_BEFORE_S && time <= m.video_s + WINDOW_AFTER_S)
    .sort((a, b) => distance(a) - distance(b))[0]
}

function App() {
  const [matchIds, setMatchIds] = useState(null) // null = still loading
  const [matchId, setMatchId] = useState(null)
  const [report, setReport] = useState(null)
  const [duration, setDuration] = useState(0)
  const [time, setTime] = useState(0)
  const [hoveredSpike, setHoveredSpike] = useState(null) // the band under the mouse on the gold chart
  const [selected, setSelected] = useState(null) // {kind: 'death' | 'objective' | 'kill', game_time} of the last moment picked
  const [shown, setShown] = useState(['death', 'kill', 'objective']) // which markers the timeline shows
  const video = useRef(null)
  const player = useRef(null) // video + timeline: the box that goes fullscreen

  // on page load: which games have been analysed?
  useEffect(() => {
    fetch(urls.reports)
      .then((r) => r.json())
      .then((ids) => {
        setMatchIds(ids)
        setMatchId(ids[0] ?? null)
      })
  }, [])

  // whenever the chosen game changes: load its report
  useEffect(() => {
    if (!matchId) return
    fetch(urls.report(matchId)).then((r) => r.json()).then(setReport)
  }, [matchId])

  // move the playhead, keeping it playing or paused as it was (clicking an empty spot on the timeline or chart)
  const seek = (s) => {
    video.current.currentTime = Math.max(0, s)
  }
  // a moment (marker, time button, spike band): stop there so you can read its cards, then press play
  const goTo = (s) => {
    seek(s)
    video.current.pause()
  }

  // a moment named by kind + game time (a marker, the summary, the coach, ⏮ / ⏭): jump to just before it,
  // and make it the card on the right
  const jump = (kind, gameTime) => {
    const m = report?.[LISTS[kind]]?.find((x) => (x.game_time ?? x.from) === gameTime)
    if (!m) return
    goTo(m.video_s - LEAD_S)
    setSelected({ kind, game_time: gameTime })
  }

  // the moments with a card: your deaths and the objectives the enemy took
  const deaths = report?.deaths ?? []
  const lost = (report?.objective_moments ?? []).filter(isLost)
  // ...in video order: what ⏮ / ⏭ step through
  // (only the kinds shown on the timeline)
  const steps = [...(shown.includes('death') ? deaths : []).map((m) => ({ kind: 'death', m })),
                 ...(shown.includes('objective') ? lost : []).map((m) => ({ kind: 'objective', m }))]
    .map(({ kind, m }) => ({ kind, time: m.game_time, at: m.video_s - LEAD_S }))
    .sort((a, b) => a.at - b.at)
  // 1 s of slack: right after a jump the playhead sits on that moment, so ⏮ goes to the one before it
  const next = steps.find((m) => m.at > time + 1)
  const prev = steps.findLast((m) => m.at < time - 1)
  const step = (m) => m && jump(m.kind, m.time)
  useHotkeys([['n', () => step(next)], ['p', () => step(prev)]]) // ignored while typing

  const toggleFullscreen = () =>
    document.fullscreenElement ? document.exitFullscreen() : player.current.requestFullscreen()

  // the card on the right (and the coach tip over the video): the moment you picked, while the playhead is
  // still at it; otherwise the one the video is playing through (a death before an objective)
  const near = (m) => m && time >= m.video_s - WINDOW_BEFORE_S && time <= m.video_s + WINDOW_AFTER_S
  // a picked kill counts too, so a death close by doesn't take over the card
  const picked = selected && { death: deaths, objective: lost, kill: report?.kills ?? [] }[selected.kind]
    .find((m) => m.game_time === selected.game_time)
  const playingDeath = activeMarker(deaths, time), playingLost = activeMarker(lost, time)
  const playing = playingDeath ? { kind: 'death', m: playingDeath } : playingLost ? { kind: 'objective', m: playingLost } : null
  const card = near(picked) ? { kind: selected.kind, m: picked } : playing
  const spikes = report?.enemy_gold_spikes ?? []
  // the spike band to highlight on the chart: the one under the mouse, else the one the video is playing through
  const activeSpike = hoveredSpike ?? spikes.find((s) => time >= s.video_s && time <= s.video_end_s)
  const coaching = report?.coaching // from `python -m vodreview coach`, if it's been run

  if (matchIds === null) return null
  if (!matchId) return <p>No reports yet: run <code>python -m vodreview analyze</code> first.</p>
  return (
    // header: game picker | left: summary + focus | middle: video, timeline, gold chart | right: the moment under
    // the playhead. The two sidebars scroll on their own, so the video never moves.
    <AppShell header={{ height: 56 }} padding="md"
              navbar={{ width: 340, breakpoint: 'sm', collapsed: { mobile: true } }}
              aside={{ width: 360, breakpoint: 'sm', collapsed: { mobile: true } }}>
      <AppShell.Header>
        <Group h="100%" px="md">
          <Select
            data={matchIds}
            value={matchId}
            allowDeselect={false}
            onChange={(id) => {
              setReport(null) // hide the old game's markers until the new report arrives
              setMatchId(id)
            }}
          />
          {report && <Text>{report.player.champion} {report.player.role.toLowerCase()}, {report.player.result}</Text>}
        </Group>
      </AppShell.Header>
      <AppShell.Navbar p="md">
        <AppShell.Section grow component={ScrollArea}>
          <Stack>
            {report?.summary && <Summary summary={report.summary} onJump={jump} />}
            {coaching
              ? <FocusCard coaching={coaching} onJump={jump} />
              : <Paper p="md" c="dimmed">No coaching yet: run <code>python -m vodreview coach {matchId}</code></Paper>}
          </Stack>
        </AppShell.Section>
      </AppShell.Navbar>
      <AppShell.Main>
        <div className="player" ref={player}>
          <video
            ref={video}
            src={urls.video(matchId)}
            controls
            controlsList="nofullscreen" // its fullscreen would hide the timeline: the ⛶ button below instead
            onDoubleClick={toggleFullscreen}
            onLoadedMetadata={(e) => setDuration(e.target.duration)}
            onTimeUpdate={(e) => setTime(e.target.currentTime)}
          />
          <CoachWindow coaching={coaching}
                       moment={card && { kind: card.kind, time: card.m.game_time, objective: card.kind === 'objective' ? card.m : undefined }} />
          <button className="fullscreen-btn" onClick={toggleFullscreen} title="Fullscreen (or double-click the video)">⛶</button>
          {report && (
            <Timeline
              deaths={shown.includes('death') ? report.deaths : []}
              kills={shown.includes('kill') ? report.kills ?? [] : []}
              objectives={shown.includes('objective') ? report.objectives ?? [] : []}
              duration={duration}
              time={time}
              leadS={LEAD_S}
              activeDeath={card?.kind === 'death' ? card.m.game_time : undefined}
              activeKill={card?.kind === 'kill' ? card.m.game_time : undefined}
              activeObjective={card?.kind === 'objective' ? card.m.game_time : undefined}
              onSeek={seek}
              onJump={goTo}
              onSelect={jump}
            />
          )}
          {/* under the timeline, inside .player so it shows in fullscreen too */}
          <Group justify="center" gap="xs" mt={6}>
            {/* which markers the timeline shows (⏮ / ⏭ skip the hidden ones too) */}
            <Chip.Group multiple value={shown} onChange={setShown}>
              <Chip size="xs" value="death">💀 Deaths</Chip>
              <Chip size="xs" value="kill">⚔️ Kills</Chip>
              <Chip size="xs" value="objective">Objectives</Chip>
            </Chip.Group>
            <Button size="compact-sm" variant="default" disabled={!prev} onClick={() => step(prev)} title="Previous moment (P)">
              ⏮
            </Button>
            <Button size="compact-sm" variant="default" disabled={!next} onClick={() => step(next)} title="Next moment (N)">
              ⏭
            </Button>
          </Group>
        </div>
        {report && (
          <GoldChart
            points={report.gold_lead}
            spikes={spikes}
            activeSpike={activeSpike}
            onHoverSpike={setHoveredSpike}
            ddragonVersion={report.ddragon_version}
            duration={duration}
            time={time}
            onSeek={seek}
            onJump={goTo}
          />
        )}
      </AppShell.Main>
      <AppShell.Aside p="md">
        <AppShell.Section grow component={ScrollArea}>
          <Stack>
            {/* one card: why the bad thing happened (your death, or an objective the enemy took) */}
            {card?.kind === 'death' && <DeathPanel death={card.m} me={report.player.champion} ddragonVersion={report.ddragon_version} />}
            {card?.kind === 'objective' && (
              <LostObjectivePanel objective={card.m} me={report.player.champion} ddragonVersion={report.ddragon_version} />
            )}
            {card?.kind === 'kill' && (
              <Paper p="md" className="moment" style={{ '--accent': 'var(--mantine-color-blue-6)' }}>
                <Title order={4}>{card.m.game_time}: you killed {championName(card.m.victim)}</Title>
                <Text size="sm" mt={4}>{card.m.assists.length ? `Assists: ${card.m.assists.map(championName).join(', ')}` : 'Solo'}</Text>
              </Paper>
            )}
            {!card && <Paper p="md" c="dimmed">Click a 💀 or a red objective on the timeline to see why it happened.</Paper>}
          </Stack>
        </AppShell.Section>
      </AppShell.Aside>
    </AppShell>
  )
}

export default App
