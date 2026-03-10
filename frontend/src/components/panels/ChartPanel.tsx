'use client'

import { useMemo } from 'react'

/* ---------- types ---------- */

interface DataPoint {
  label: string
  value: number
  value2?: number
}

interface ChartPanelProps {
  panelConfig: Record<string, any>
}

/* ---------- simple SVG bar/line chart ---------- */

function BarChart({ data, title, unit }: { data: DataPoint[]; title: string; unit?: string }) {
  const maxVal = Math.max(...data.map((d) => d.value), 1)

  return (
    <div className="space-y-2">
      <h4 className="text-xs font-medium text-gray-500">{title}</h4>
      <div className="space-y-1.5">
        {data.map((d, i) => (
          <div key={i} className="flex items-center gap-2 text-sm">
            <span className="w-20 text-xs text-gray-500 text-right truncate">{d.label}</span>
            <div className="flex-1 bg-gray-100 rounded-full h-5 overflow-hidden">
              <div
                className="h-full bg-blue-500 rounded-full transition-all duration-500"
                style={{ width: `${(d.value / maxVal) * 100}%` }}
              />
            </div>
            <span className="w-16 text-xs text-gray-600 text-right">
              {d.value.toLocaleString()}{unit && ` ${unit}`}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

function LineChart({ data, title, unit }: { data: DataPoint[]; title: string; unit?: string }) {
  const W = 400
  const H = 160
  const PAD = 30
  const plotW = W - PAD * 2
  const plotH = H - PAD * 2

  const vals = data.map((d) => d.value)
  const minV = Math.min(...vals) * 0.98
  const maxV = Math.max(...vals) * 1.02
  const range = maxV - minV || 1

  const points = data.map((d, i) => ({
    x: PAD + (i / Math.max(data.length - 1, 1)) * plotW,
    y: PAD + plotH - ((d.value - minV) / range) * plotH,
  }))

  const pathD = points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')

  return (
    <div className="space-y-2">
      <h4 className="text-xs font-medium text-gray-500">{title}</h4>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" style={{ maxHeight: '200px' }}>
        {/* grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map((r) => {
          const y = PAD + plotH - r * plotH
          return (
            <g key={r}>
              <line x1={PAD} y1={y} x2={W - PAD} y2={y} stroke="#e5e7eb" strokeWidth={1} />
              <text x={PAD - 4} y={y + 3} textAnchor="end" fontSize={8} fill="#9ca3af">
                {Math.round(minV + r * range).toLocaleString()}
              </text>
            </g>
          )
        })}
        {/* line */}
        <path d={pathD} fill="none" stroke="#3b82f6" strokeWidth={2} />
        {/* dots */}
        {points.map((p, i) => (
          <circle key={i} cx={p.x} cy={p.y} r={3} fill="#3b82f6" />
        ))}
        {/* x labels */}
        {data.map((d, i) => (
          <text
            key={i}
            x={points[i].x}
            y={H - 4}
            textAnchor="middle"
            fontSize={8}
            fill="#9ca3af"
          >
            {d.label}
          </text>
        ))}
      </svg>
      {unit && <p className="text-xs text-gray-400 text-right">단위: {unit}</p>}
    </div>
  )
}

/* ---------- component ---------- */

export default function ChartPanel({ panelConfig }: ChartPanelProps) {
  const chartType = (panelConfig?.chart_type as string) || 'line'
  const chartTitle = (panelConfig?.title as string) || '차트'
  const chartUnit = panelConfig?.unit as string | undefined
  const chartData = (panelConfig?.data as DataPoint[]) || []

  // sample data if none provided
  const data = useMemo(() => {
    if (chartData.length > 0) return chartData
    return [
      { label: '1월', value: 1320 },
      { label: '2월', value: 1335 },
      { label: '3월', value: 1350 },
      { label: '4월', value: 1340 },
      { label: '5월', value: 1365 },
      { label: '6월', value: 1380 },
    ]
  }, [chartData])

  if (data.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
        차트 데이터가 없습니다
      </div>
    )
  }

  return (
    <div className="p-3 space-y-3">
      <h3 className="text-sm font-semibold text-gray-700">{chartTitle}</h3>
      {chartType === 'bar' ? (
        <BarChart data={data} title="" unit={chartUnit} />
      ) : (
        <LineChart data={data} title="" unit={chartUnit} />
      )}
    </div>
  )
}
