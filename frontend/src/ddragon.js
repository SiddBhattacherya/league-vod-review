// pictures straight from Riot's Data Dragon CDN, for the match's patch (report.ddragon_version)
const CDN = 'https://ddragon.leagueoflegends.com/cdn'
export const itemIcon = (version, id) => `${CDN}/${version}/img/item/${id}.png`
export const portrait = (version, champion) => `${CDN}/${version}/img/champion/${champion}.png`
export const riftMap = (version) => `${CDN}/${version}/img/map/map11.png`
