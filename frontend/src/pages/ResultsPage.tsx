import React, { useEffect, useState } from 'react'
import axios from 'axios'
import { useParams } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts'

type Cluster = { merchant: string; count: number; avg: number; total: number }
type Insights = {
  period: { start?: string | null; end?: string | null }
  totals: { overall: number; small_total: number; small_pct: number }
  clusters: Cluster[]
  story: string
}

export default function ResultsPage() {
  const { datasetId } = useParams()
  const [insights, setInsights] = useState<Insights | null>(null)
  const [query, setQuery] = useState('How much on coffee this month?')
  const [nlqAnswer, setNlqAnswer] = useState<string>('')

  useEffect(() => {
    const run = async () => {
      const res = await axios.get(`/api/insights/${datasetId}`)
      setInsights(res.data)
    }
    run()
  }, [datasetId])

  const ask = async () => {
    const res = await axios.post(`/api/nlq/${datasetId}`, { query })
    setNlqAnswer(`${res.data.answer.toFixed(2)} ${res.data.unit} — ${res.data.explanation}`)
  }

  if (!insights) return <div className="container py-10">Loading…</div>

  const { totals, clusters, story } = insights

  return (
    <div className="container py-10 space-y-6">
      <h1 className="text-3xl font-bold">Results</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card">
          <div className="text-sm text-gray-500">Total Spend</div>
          <div className="text-2xl font-semibold">SGD {totals.overall.toFixed(2)}</div>
        </div>
        <div className="card">
          <div className="text-sm text-gray-500">Small Spend Total (SGD 2–15)</div>
          <div className="text-2xl font-semibold">SGD {totals.small_total.toFixed(2)}</div>
        </div>
        <div className="card">
          <div className="text-sm text-gray-500">% from Small Transactions</div>
          <div className="text-2xl font-semibold">{(totals.small_pct * 100).toFixed(0)}%</div>
        </div>
      </div>

      <div className="card space-y-4">
        <h2 className="text-xl font-semibold">Top Merchants by Small Transactions</h2>
        <div style={{ width: '100%', height: 300 }}>
          <ResponsiveContainer>
            <BarChart data={clusters}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="merchant" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card space-y-2">
        <h2 className="text-xl font-semibold">Leak Clusters</h2>
        <div className="overflow-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Merchant</th>
                <th>Count</th>
                <th>Avg (SGD)</th>
                <th>Total (SGD)</th>
              </tr>
            </thead>
            <tbody>
              {clusters.map((c, i) => (
                <tr key={i}>
                  <td className="pr-6">{c.merchant}</td>
                  <td>{c.count}</td>
                  <td>{c.avg.toFixed(2)}</td>
                  <td>{c.total.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <h2 className="text-xl font-semibold mb-1">GenAI Insight</h2>
        <p className="text-gray-800">{story}</p>
      </div>

      <div className="card space-y-2">
        <h2 className="text-xl font-semibold">Ask a quick question</h2>
        <div className="flex gap-2">
          <input className="input flex-1" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="e.g., How much on coffee this month?" />
          <button className="btn" onClick={ask}>Ask</button>
        </div>
        {nlqAnswer && <div className="text-sm text-gray-700">Answer: {nlqAnswer}</div>}
      </div>
    </div>
  )
}
