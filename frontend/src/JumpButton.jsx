import { Button } from '@mantine/core'

// a moment's game time as a small button: click to jump the video to it
function JumpButton({ kind, time, onJump }) {
  return (
    // flexShrink 0: next to long text in a row, keep the whole time visible instead of squeezing the button
    <Button size="compact-xs" variant="light" color={kind === 'kill' ? 'blue' : 'red'} style={{ flexShrink: 0 }}
            onClick={() => onJump(kind, time)}>
      {time}
    </Button>
  )
}

export default JumpButton
