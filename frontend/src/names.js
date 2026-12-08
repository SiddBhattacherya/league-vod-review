// "HEXTECH_DRAGON" -> "Hextech Dragon", with a few names Riot spells differently
const NAMES = { HORDE: 'Void Grubs', RIFTHERALD: 'Rift Herald' }

export const prettify = (what) =>
  NAMES[what] ?? what.toLowerCase().split('_').map((w) => w[0].toUpperCase() + w.slice(1)).join(' ')

// Riot's championName -> how the game writes it: "MasterYi" -> "Master Yi", with the ones that aren't just spaces
const CHAMPIONS = {
  KogMaw: "Kog'Maw", Chogath: "Cho'Gath", Khazix: "Kha'Zix", Kaisa: "Kai'Sa", Velkoz: "Vel'Koz", RekSai: "Rek'Sai",
  KSante: "K'Sante", Belveth: "Bel'Veth", MonkeyKing: 'Wukong', Nunu: 'Nunu & Willump', Renata: 'Renata Glasc',
}
export const championName = (c) => CHAMPIONS[c] ?? c.replace(/([a-z])([A-Z])/g, '$1 $2')
