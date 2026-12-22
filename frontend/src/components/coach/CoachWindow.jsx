import { useState } from 'react'
import { ObjectiveIcon } from '../timeline/Timeline.jsx'

const ICONS = { death: '💀', tower: '🏰', spike: '💰' } // objectives use their own icon (baron, herald, ...)

// coaching saved before tips existed: use the explanation's first sentence instead
const firstSentence = (text) => text?.match(/^.*?[.!?](\s|$)/)?.[0].trim() ?? text

// A small window over the video: what to do at the key moment under the playhead.
// moment = {kind, time, objective} of the most specific active moment (death > tower > objective > spike), or undefined
function CoachWindow({ coaching, moment }) {
  const [open, setOpen] = useState(true) // – shrinks it to a tab
  const [why, setWhy] = useState(false) // show the longer explanation
  const note = moment && coaching?.moments?.find((m) => m.kind === moment.kind && m.game_time === moment.time)
  if (!note) return null
  if (!open) return <button className="coach-window tab" onClick={() => setOpen(true)}>Coach</button>
  return (
    <div className="coach-window">
      <div className="coach-head">
        <span className="coach-moment">
          {note.kind === 'objective' && moment.objective ? <ObjectiveIcon objective={moment.objective} /> : ICONS[note.kind]}
          {note.game_time}
        </span>
        <button onClick={() => setOpen(false)} title="Minimise">–</button>
      </div>
      <div className="coach-tip">{note.tip ?? firstSentence(note.coaching)}</div>
      {why && <div className="coach-why">{note.coaching}</div>}
      <button className="coach-link" onClick={() => setWhy(!why)}>{why ? 'less ▴' : 'why ▸'}</button>
    </div>
  )
}

export default CoachWindow
