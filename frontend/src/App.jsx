import { Group, Paper, Select, Text } from '@mantine/core'
import { useEffect, useRef, useState } from 'react'
import CoachWindow from './CoachWindow.jsx'
import PatternsCard from './Coaching.jsx'
import DeathPanel from './DeathPanel.jsx'
import GoldChart from './GoldChart.jsx'
import ObjectivePanel from './ObjectivePanel.jsx'
import Situation from './Situation.jsx'
import SpikePanel from './SpikePanel.jsx'
import TowerPanel from './TowerPanel.jsx'
import Timeline from './Timeline.jsx'

// `npm run build:demo` makes a page with no Python server behind it: the report and video are plain
// files next to it (uploaded to /demo/). The normal build talks to `python -m vodreview serve`.
const DEMO = import.meta.env.MODE === 'demo'
const urls = {
  reports: DEMO ? '/demo/reports.json' : '/api/reports',
  report: (id) => (DEMO ? `/demo/${id}.json` : `/api/reports/${id}`),
  video: (id) => (DEMO ? `/demo/${id}.mp4` : `/api/reports/${id}/video`),
}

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

  const seek = (s) => {
    video.current.currentTime = Math.max(0, s)
    video.current.play()
  }

  const toggleFullscreen = () =>
    document.fullscreenElement ? document.exitFullscreen() : player.current.requestFullscreen()

  // worked out from the playhead on every redraw, so no extra state
  const active = report && activeMarker(report.deaths, time)
  const activeObjective = report && activeMarker(report.objectives ?? [], time)
  const activeTower = report && activeMarker(report.towers_lost ?? [], time)
  const spikes = report?.enemy_gold_spikes ?? []
  // the spike under the mouse, else the one the video is playing through
  const activeSpike = hoveredSpike ?? spikes.find((s) => time >= s.video_s && time <= s.video_end_s)
  const activeMonster = report && activeMarker(report.objective_moments ?? [], time)
  // the most specific active moment (a death, a tower, an objective, else a spike): its situation block
  // goes on the right, its coach tip in the window over the video
  const moment = active ?? activeTower ?? activeMonster ?? activeSpike
  const momentKind = active ? 'death' : activeTower ? 'tower' : activeMonster ? 'objective' : 'spike'
  const coaching = report?.coaching // from `python -m vodreview coach`, if it's been run

  if (matchIds === null) return null
  if (!matchId) return <p>No reports yet: run <code>python -m vodreview analyze</code> first.</p>
  return (
    <main>
      <div className="review">
        <div className="coach-col">
          {coaching
            ? <PatternsCard coaching={coaching} />
            : <Paper p="md" c="dimmed">No coaching yet: run <code>python -m vodreview coach {matchId}</code></Paper>}
        </div>
        <div className="center">
          <Group mb="sm">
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
            <CoachWindow coaching={coaching} moment={moment && { kind: momentKind, time: moment.game_time ?? moment.from }} />
            <button className="fullscreen-btn" onClick={toggleFullscreen} title="Fullscreen (or double-click the video)">⛶</button>
            {report && (
              <Timeline
                deaths={report.deaths}
                kills={report.kills ?? []}
                objectives={report.objectives ?? []}
                duration={duration}
                time={time}
                leadS={LEAD_S}
                active={active}
                activeObjective={activeObjective}
                onSeek={seek}
              />
            )}
          </div>
          {report && (
            <GoldChart
              points={report.gold_lead}
              spikes={spikes}
              activeSpike={activeSpike}
              onHoverSpike={setHoveredSpike}
              duration={duration}
              time={time}
              onSeek={seek}
            />
          )}
        </div>
        <div className="side">
          <DeathPanel death={active} />
          <TowerPanel tower={activeTower} />
          <ObjectivePanel objective={activeMonster} />
          <SpikePanel spike={activeSpike} />
          {moment
            ? <Situation situation={moment.situation} me={report?.player.champion} />
            : <Paper p="md" c="dimmed">Click a 💀 or a tower on the timeline, or a red band on the gold chart.</Paper>}
        </div>
      </div>
    </main>
  )
}

export default App
