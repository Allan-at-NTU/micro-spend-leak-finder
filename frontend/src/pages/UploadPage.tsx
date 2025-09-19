import React, { useState } from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'

type PreviewRow = Record<string, any>

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<PreviewRow[]>([])
  const [datasetId, setDatasetId] = useState<string | null>(null)
  const [columns, setColumns] = useState<string[]>([])
  const [amountCol, setAmountCol] = useState('amount')
  const [descriptionCol, setDescriptionCol] = useState('description')
  const [dateCol, setDateCol] = useState('')
  const [categoryCol, setCategoryCol] = useState('')

  const navigate = useNavigate()

  const handleUpload = async () => {
    if (!file) return
    const form = new FormData()
    form.append('file', file)
    const res = await axios.post('/api/upload_csv', form, { headers: { 'Content-Type': 'multipart/form-data' } })
    setPreview(res.data.preview)
    setDatasetId(res.data.dataset_id)
    const cols = Object.keys(res.data.preview?.[0] || {})
    setColumns(cols)
    if (cols.includes('amount')) setAmountCol('amount')
    if (cols.includes('description')) setDescriptionCol('description')
    if (cols.includes('date')) setDateCol('date')
    if (cols.includes('category')) setCategoryCol('category')
  }

  const handleAnalyze = async () => {
    if (!datasetId) return
    const payload = {
      amount_col: amountCol,
      description_col: descriptionCol,
      date_col: dateCol || null,
      category_col: categoryCol || null,
      small_min: 2.0,
      small_max: 15.0
    }
    await axios.post(`/api/analyze/${datasetId}`, payload)
    navigate(`/results/${datasetId}`)
  }

  return (
    <div className="container py-10 space-y-6">
      <h1 className="text-3xl font-bold">Micro-Spend Leak Finder</h1>
      <div className="card space-y-4">
        <input
          type="file"
          accept=".csv"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
        />
        <button className="btn" onClick={handleUpload} disabled={!file}>Upload CSV</button>
      </div>

      {preview.length > 0 && (
        <div className="card space-y-4">
          <h2 className="text-xl font-semibold">Map your columns</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm text-gray-600 mb-1">Amount column</label>
              <select className="input" value={amountCol} onChange={(e) => setAmountCol(e.target.value)}>
                {columns.map(c => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm text-gray-600 mb-1">Description column</label>
              <select className="input" value={descriptionCol} onChange={(e) => setDescriptionCol(e.target.value)}>
                {columns.map(c => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm text-gray-600 mb-1">Date column (optional)</label>
              <select className="input" value={dateCol} onChange={(e) => setDateCol(e.target.value)}>
                <option value="">(none)</option>
                {columns.map(c => <option key={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm text-gray-600 mb-1">Category column (optional)</label>
              <select className="input" value={categoryCol} onChange={(e) => setCategoryCol(e.target.value)}>
                <option value="">(none)</option>
                {columns.map(c => <option key={c}>{c}</option>)}
              </select>
            </div>
          </div>

          <button className="btn" onClick={handleAnalyze}>Analyze</button>

          <div className="overflow-auto">
            <table className="table mt-4">
              <thead>
                <tr>
                  {Object.keys(preview[0] || {}).map(k => <th key={k}>{k}</th>)}
                </tr>
              </thead>
              <tbody>
                {preview.map((row, i) => (
                  <tr key={i}>
                    {Object.keys(preview[0]).map(k => <td key={k} className="pr-6">{String(row[k])}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  )
}
