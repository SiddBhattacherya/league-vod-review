// a gold amount with its sign, and its colour: blue for your team gaining, red for losing
export const signed = (n) => `${n > 0 ? '+' : ''}${n.toLocaleString()}`
export const goldColor = (n) => (n >= 0 ? 'blue' : 'red')
