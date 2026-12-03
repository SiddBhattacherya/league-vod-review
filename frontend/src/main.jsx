import '@mantine/core/styles.css'
import '@mantine/charts/styles.css'
import { createTheme, MantineProvider, Paper } from '@mantine/core'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

// every card (Mantine "Paper"): a border and one shade lighter than the page, so it stands out
const theme = createTheme({
  components: {
    Paper: Paper.extend({ defaultProps: { withBorder: true, bg: 'dark.6', radius: 'md' } }),
  },
})

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <MantineProvider theme={theme} defaultColorScheme="dark">
      <App />
    </MantineProvider>
  </StrictMode>,
)
