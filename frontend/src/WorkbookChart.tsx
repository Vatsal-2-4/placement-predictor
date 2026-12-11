import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

export default function WorkbookChart({ rows, labelKey, valueKey }: {
  rows: Record<string, string | number>[]
  labelKey: string
  valueKey: string
}) {
  return <figure className="m-0">
    <ResponsiveContainer width="100%" height={Math.max(224, rows.length * 36)}>
      <BarChart data={rows} layout="vertical" margin={{ left: 12, right: 16 }}>
        <CartesianGrid horizontal={false} stroke="#e1e5df" />
        <XAxis type="number" domain={[0, 100]} unit="%" tick={{ fontSize: 12 }} />
        <YAxis type="category" dataKey={labelKey} width={100} tick={{ fontSize: 12 }} />
        <Tooltip formatter={(value) => [`${value}%`, 'Share']} />
        <Bar dataKey={valueKey} fill="#27685f" radius={[0, 4, 4, 0]} barSize={16} isAnimationActive={false} />
      </BarChart>
    </ResponsiveContainer>
    <figcaption className="sr-only">
      {rows.map(row => `${row[labelKey]}: ${row[valueKey]} percent`).join('. ')}
    </figcaption>
  </figure>
}
