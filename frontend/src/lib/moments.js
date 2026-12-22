// enemy objectives that get a "Lost ..." card (grubs don't: three camps per spawn)
export const LOST_KINDS = ['dragon', 'baron', 'herald']
export const isLost = (o) => !o.ours && LOST_KINDS.includes(o.kind)
