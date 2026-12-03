// "HEXTECH_DRAGON" -> "Hextech Dragon", with a few names Riot spells differently
const NAMES = { HORDE: 'Void Grubs', RIFTHERALD: 'Rift Herald' }

export const prettify = (what) =>
  NAMES[what] ?? what.toLowerCase().split('_').map((w) => w[0].toUpperCase() + w.slice(1)).join(' ')
