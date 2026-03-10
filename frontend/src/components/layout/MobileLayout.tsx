'use client'

import { useState } from 'react'
import { MobileLayoutData } from '@/types/layout'
import { getPanel } from './PanelRegistry'

interface MobileLayoutProps {
  layout: MobileLayoutData
  panelProps: Record<string, any>
}

function RenderPanel({ name, props }: { name: string; props: any }) {
  const Panel = getPanel(name)
  if (!Panel) {
    return (
      <div className="flex items-center justify-center h-full text-sm text-red-400 border border-red-200 rounded">
        알 수 없는 패널: {name}
      </div>
    )
  }
  return <Panel {...(props || {})} />
}

export default function MobileLayout({ layout, panelProps }: MobileLayoutProps) {
  const [activeTab, setActiveTab] = useState(
    layout.default_tab || layout.tabs[0]?.name || ''
  )

  return (
    <div className="flex flex-col h-full">
      {/* 탭 버튼 */}
      <div className="flex border-b border-gray-200 bg-white shrink-0 overflow-x-auto">
        {layout.tabs.map((tab) => (
          <button
            key={tab.name}
            onClick={() => setActiveTab(tab.name)}
            className={`px-4 py-2 text-sm font-medium whitespace-nowrap transition-colors ${
              activeTab === tab.name
                ? 'border-b-2 border-blue-500 text-blue-600'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            {tab.name}
          </button>
        ))}
      </div>

      {/* 탭 콘텐츠: display:none으로 숨김 (unmount 방지 — 폼 데이터 유지) */}
      <div className="flex-1 min-h-0 relative">
        {layout.tabs.map((tab) => (
          <div
            key={tab.name}
            className="absolute inset-0 overflow-y-auto"
            style={{ display: activeTab === tab.name ? 'block' : 'none' }}
          >
            <RenderPanel name={tab.panel} props={panelProps[tab.panel]} />
          </div>
        ))}
      </div>

      {/* 하단 고정 */}
      {layout.bottom_fixed && (
        <div className="shrink-0 border-t border-gray-200 bg-white p-2">
          <RenderPanel name={layout.bottom_fixed} props={panelProps[layout.bottom_fixed]} />
        </div>
      )}
    </div>
  )
}
