import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

export default function WorkbookChart({ rows, labelKey, valueKey, unit = '%', valueLabel = 'Share', trend = false }: {
  rows: Record<string, string | number>[]
  labelKey: string
  valueKey: string
  unit?: string
  valueLabel?: string
  trend?: boolean
}) {
  const [order, setOrder] = useState('original')
  const [selected, setSelected] = useState('')
  const selection = rows.find(row => String(row[labelKey]) === selected)
  const sorted = order === 'original' ? rows : [...rows].sort((a, b) =>
    (Number(b[valueKey]) - Number(a[valueKey])) * (order === 'highest' ? 1 : -1))
  const data = selection ? [selection] : sorted
  const formatValue = (value: unknown) => `${Number(value).toLocaleString(undefined, { maximumFractionDigits: 2 })}${unit}`
  const tooltip = (value: unknown) => formatValue(value)
  const axis = unit === '%' ? [0, 100] as const : [0, 'auto'] as const

  return <figure className="m-0">
    <div className="chart-controls flex flex-wrap items-center gap-3 pb-3">
      {!trend && <label className="compact-select">Sort
        <select value={order} onChange={event => setOrder(event.target.value)}>
          <option value="original">Default order</option>
          <option value="highest">Highest first</option>
          <option value="lowest">Lowest first</option>
        </select>
      </label>}
      <label className="compact-select">Focus
        <select value={selection ? selected : ''} onChange={event => setSelected(event.target.value)}>
          <option value="">All categories</option>
          {rows.map(row => <option key={row[labelKey]} value={row[labelKey]}>{row[labelKey]}</option>)}
        </select>
      </label>
      {selection && <output>{selection[labelKey]} · {formatValue(selection[valueKey])}</output>}
    </div>
    <ResponsiveContainer width="100%" height={trend ? 240 : Math.max(180, data.length * 36)}>
      {trend ? <LineChart data={data} margin={{ top: 12, right: 16, bottom: 4 }} accessibilityLayer>
        <CartesianGrid vertical={false} stroke="#e1e5df" />
        <XAxis dataKey={labelKey} tick={{ fontSize: 12 }} />
        <YAxis domain={[...axis]} unit={unit} tick={{ fontSize: 12 }} />
        <Tooltip formatter={tooltip} />
        <Line dataKey={valueKey} name={valueLabel} stroke="#27685f" strokeWidth={2} dot={{ r: 4 }} isAnimationActive={false} />
      </LineChart> :
      <BarChart data={data} layout="vertical" margin={{ left: 12, right: 16 }} accessibilityLayer>
        <CartesianGrid horizontal={false} stroke="#e1e5df" />
        <XAxis type="number" domain={[...axis]} unit={unit} tick={{ fontSize: 12 }} />
        <YAxis type="category" dataKey={labelKey} width={100} tick={{ fontSize: 12 }} />
        <Tooltip formatter={tooltip} />
        <Bar dataKey={valueKey} name={valueLabel} fill="#27685f" radius={[0, 4, 4, 0]} barSize={16} isAnimationActive={false} />
      </BarChart>}
    </ResponsiveContainer>
    <figcaption className="sr-only">
      {data.map(row => `${row[labelKey]}: ${formatValue(row[valueKey])}`).join('. ')}
    </figcaption>
  </figure>
}
