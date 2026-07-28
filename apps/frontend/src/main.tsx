import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import { RuntimeStoreProvider } from './state/store'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <RuntimeStoreProvider>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </RuntimeStoreProvider>
  </StrictMode>,
)
