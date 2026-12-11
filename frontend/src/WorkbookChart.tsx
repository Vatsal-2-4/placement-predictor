import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

export default function WorkbookChart({ rows, labelKey, valueKey }: {
  rows: Record<string, string | number>[]
  labelKey: string
  valueKey: string
}) {
  const [order, setOrder] = useState('original')
  const [selected, setSelected] = useState('')
  const selection = rows.find(row => String(row[labelKey]) === selected)
  const sorted = order === 'original' ? rows : [...rows].sort((a, b) =>
    (Number(b[valueKey]) - Number(a[valueKey])) * (order === 'highest' ? 1 : -1))
  const data = selection ? [selection] : sorted

  return <figure className="m-0">
    <div className="chart-controls">
      <label className="compact-select">Sort
        <select value={order} onChange={event => setOrder(event.target.value)}>
          <option value="original">Default order</option>
          <option value="highest">Highest first</option>
          <option value="lowest">Lowest first</option>
        </select>
      </label>
      <label className="compact-select">Focus
        <select value={selection ? selected : ''} onChange={event => setSelected(event.target.value)}>
          <option value="">All categories</option>
          {rows.map(row => <option key={row[labelKey]} value={row[labelKey]}>{row[labelKey]}</option>)}
        </select>
      </label>
      {selection && <output>{selection[labelKey]} · {selection[valueKey]}%</output>}
    </div>
    <ResponsiveContainer width="100%" height={Math.max(180, data.length * 36)}>
      <BarChart data={data} layout="vertical" margin={{ left: 12, right: 16 }} accessibilityLayer>
        <CartesianGrid horizontal={false} stroke="#e1e5df" />
        <XAxis type="number" domain={[0, 100]} unit="%" tick={{ fontSize: 12 }} />
        <YAxis type="category" dataKey={labelKey} width={100} tick={{ fontSize: 12 }} />
        <Tooltip formatter={value => [`${value}%`, 'Share']} />
        <Bar dataKey={valueKey} fill="#27685f" radius={[0, 4, 4, 0]} barSize={16} isAnimationActive={false} />
      </BarChart>
    </ResponsiveContainer>
    <figcaption className="sr-only">
      {data.map(row => `${row[labelKey]}: ${row[valueKey]} percent`).join('. ')}
    </figcaption>
  </figure>
}
