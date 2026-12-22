// `npm run build:demo` makes a page with no Python server behind it: the report and video are plain
// files next to it (uploaded to /demo/). The normal build talks to `python -m vodreview serve`.
const DEMO = import.meta.env.MODE === 'demo'
export const urls = {
  reports: DEMO ? '/demo/reports.json' : '/api/reports',
  report: (id) => (DEMO ? `/demo/${id}.json` : `/api/reports/${id}`),
  video: (id) => (DEMO ? `/demo/${id}.mp4` : `/api/reports/${id}/video`),
}
