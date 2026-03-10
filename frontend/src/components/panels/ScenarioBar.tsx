'use client'

import { useState } from 'react'

interface ScenarioBarProps {
  scenario_text: string
  scenario_name: string
  situation_from: string | null
  time_pressure: boolean
}

export default function ScenarioBar({
  scenario_text,
  scenario_name,
  situation_from,
  time_pressure,
}: ScenarioBarProps) {
  const [expanded, setExpanded] = useState(false)
  const isLong = scenario_text.length > 150

  return (
    <div className="bg-amber-50 border border-amber-200 rounded-lg">
      {/* 헤더 */}
      <div className="flex items-center justify-between px-4 py-2">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold text-amber-800">{scenario_name}</span>
          {time_pressure && (
            <span className="text-xs bg-red-500 text-white px-2 py-0.5 rounded-full font-medium animate-pulse">
              긴급
            </span>
          )}
        </div>
        {isLong && (
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-xs text-amber-600 hover:text-amber-800 transition"
          >
            {expanded ? '접기' : '펼치기'}
          </button>
        )}
      </div>

      {/* 본문 */}
      <div className="px-4 pb-3">
        {situation_from && (
          <p className="text-xs text-amber-600 mb-1">{situation_from}</p>
        )}
        <p className={`text-sm text-gray-700 leading-relaxed ${
          !expanded && isLong ? 'line-clamp-3' : ''
        }`}>
          {scenario_text}
        </p>
      </div>
    </div>
  )
}
