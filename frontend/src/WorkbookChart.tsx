import { useState } from 'react'
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import './workbook-chart.css'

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
  const maximum = unit === '%' ? 100 : Math.max(1, ...rows.map(row => Number(row[valueKey])))

  return <figure className="workbook-chart m-0">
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
      {trend && selection && <output>{formatValue(selection[valueKey])}</output>}
    </div>
    {data.length === 0 ? <p className="muted">No data to display.</p> : trend ?
      <ResponsiveContainer width="100%" height={230}>
        <LineChart data={data} margin={{ top: 16, right: 22, bottom: 4, left: 0 }} accessibilityLayer>
          <CartesianGrid vertical={false} stroke="#dfdfd6" strokeDasharray="3 5" />
          <XAxis dataKey={labelKey} axisLine={false} tickLine={false} tickMargin={10} tick={{ fontSize: 12, fill: '#5e665b' }} />
          <YAxis domain={[...axis]} unit={unit} width={48} axisLine={false} tickLine={false} tick={{ fontSize: 12, fill: '#5e665b' }} />
          <Tooltip formatter={tooltip} contentStyle={{ background: '#fffefa', border: '1px solid #dfdfd6', borderRadius: 6 }} />
          <Line dataKey={valueKey} name={valueLabel} stroke="#315b40" strokeWidth={2} dot={{ r: 4, fill: '#fffefa', strokeWidth: 2 }} activeDot={{ r: 6 }} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer> :
      <ul className="workbook-chart-rows" aria-label={valueLabel}>
        {data.map(row => (
          <li key={row[labelKey]}>
            <button type="button" aria-pressed={selection === row} onClick={() => setSelected(selection === row ? '' : String(row[labelKey]))}>
              <span>{row[labelKey]}</span>
              <span className="workbook-chart-track" aria-hidden="true">
                <span style={{ width: `${Number(row[valueKey]) / maximum * 100}%` }} />
              </span>
              <strong>{formatValue(row[valueKey])}</strong>
            </button>
          </li>
        ))}
      </ul>}
    {trend && <figcaption className="sr-only">
      {data.map(row => `${row[labelKey]}: ${formatValue(row[valueKey])}`).join('. ')}
    </figcaption>}
  </figure>
}
