import { ReferenceLine, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis, ZAxis } from 'recharts'

export interface CalibrationReport {
  brier: number
  baseline_brier: number
  bins: { lower: number; upper: number; count: number; predicted: number; observed: number }[]
}

export default function CalibrationPlot({ report }: { report: CalibrationReport }) {
  return <section className="panel mt-4">
    <h3>Placement probability calibration</h3>
    <p className="small-copy muted">Each dot compares the average prediction with the actual placement rate in that score range on the supplied test set. The dashed line represents agreement.</p>
    <p className="small-copy">Brier score <strong>{report.brier.toFixed(3)}</strong> · Constant-rate baseline <strong>{report.baseline_brier.toFixed(3)}</strong> · Lower is better</p>
    <ResponsiveContainer width="100%" height={260}>
      <ScatterChart margin={{ right: 20, bottom: 20 }}>
        <XAxis type="number" dataKey="predicted" name="Avg. prediction" domain={[0, 100]} unit="%" label={{ value: 'Avg. prediction', position: 'insideBottom', offset: -12 }} />
        <YAxis type="number" dataKey="observed" name="Observed rate" domain={[0, 100]} unit="%" width={72} label={{ value: 'Observed rate', angle: -90, position: 'insideLeft' }} />
        <ZAxis type="number" dataKey="count" name="Students" range={[48, 120]} />
        <ReferenceLine segment={[{ x: 0, y: 0 }, { x: 100, y: 100 }]} stroke="#747b70" strokeDasharray="4 4" />
        <Tooltip formatter={(value) => typeof value === 'number' ? Number(value.toFixed(1)) : value} />
        <Scatter data={report.bins} fill="#315b40" isAnimationActive={false} />
      </ScatterChart>
    </ResponsiveContainer>
    <details>
      <summary className="text-sm">View calibration values</summary>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead><tr><th scope="col">Score range</th><th scope="col">Students</th><th scope="col">Avg. prediction</th><th scope="col">Observed rate</th></tr></thead>
          <tbody>{report.bins.map(bin => <tr key={bin.lower}>
            <th scope="row">{bin.lower}–{bin.upper}%</th><td>{bin.count}</td>
            <td>{bin.predicted.toFixed(1)}%</td><td>{bin.observed.toFixed(1)}%</td>
          </tr>)}</tbody>
        </table>
      </div>
    </details>
  </section>
}
