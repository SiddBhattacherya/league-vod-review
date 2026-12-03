// the coach's note on one moment, looked up by kind ('death', 'tower', 'objective', 'spike') and game time
export function coachingFor(coaching, kind, gameTime) {
  return coaching?.moments?.find((m) => m.kind === kind && m.game_time === gameTime)?.coaching
}
