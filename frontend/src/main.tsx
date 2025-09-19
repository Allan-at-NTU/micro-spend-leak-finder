import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import './index.css'
import UploadPage from './pages/UploadPage'
import ResultsPage from './pages/ResultsPage'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<UploadPage />} />
        <Route path="/results/:datasetId" element={<ResultsPage />} />
      </Routes>
    </BrowserRouter>
  </React.StrictMode>,
)
