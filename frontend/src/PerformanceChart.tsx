import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

interface ChartData {
  name: string
  faithfulness: number
  relevancy: number
  precision: number
  recall: number
}

interface PerformanceChartProps {
  data: ChartData[]
}

function formatScore(value: number) {
  return `${(value * 100).toFixed(1)}%`
}

export default function PerformanceChart({
  data,
}: PerformanceChartProps) {
  return (
    <div className="chart-container">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <CartesianGrid
            stroke="#253247"
            strokeDasharray="3 3"
          />
          <XAxis
            dataKey="name"
            stroke="#8391a8"
            tickLine={false}
          />
          <YAxis
            domain={[0, 1]}
            stroke="#8391a8"
            tickFormatter={(value) =>
              `${Math.round(value * 100)}%`
            }
          />
          <Tooltip
            contentStyle={{
              background: '#151f30',
              border: '1px solid #334155',
              borderRadius: '10px',
            }}
            formatter={(value) =>
              formatScore(Number(value))
            }
          />
          <Line
            type="monotone"
            dataKey="faithfulness"
            stroke="#8b7cff"
            strokeWidth={2.5}
            dot={{ r: 4 }}
          />
          <Line
            type="monotone"
            dataKey="relevancy"
            stroke="#31c6a5"
            strokeWidth={2.5}
            dot={{ r: 4 }}
          />
          <Line
            type="monotone"
            dataKey="precision"
            stroke="#f5b85c"
            strokeWidth={2.5}
            dot={{ r: 4 }}
          />
          <Line
            type="monotone"
            dataKey="recall"
            stroke="#4c9cff"
            strokeWidth={2.5}
            dot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}