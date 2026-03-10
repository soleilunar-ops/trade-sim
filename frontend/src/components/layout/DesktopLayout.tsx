'use client'

import { DesktopLayoutData } from '@/types/layout'
import { getPanel } from './PanelRegistry'

interface DesktopLayoutProps {
  layout: DesktopLayoutData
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

export default function DesktopLayout({ layout, panelProps }: DesktopLayoutProps) {
  const columns = [layout.left, layout.center, layout.right].filter(Boolean) as {
    panel: string
    width: string
  }[]

  return (
    <div className="flex flex-col h-full">
      {/* Top */}
      {layout.top && (
        <div className="shrink-0">
          <RenderPanel name={layout.top} props={panelProps[layout.top]} />
        </div>
      )}

      {/* Main: left / center / right */}
      {columns.length > 0 && (
        <div className="flex flex-1 min-h-0 gap-2 py-2">
          {columns.map((col) => (
            <div
              key={col.panel}
              className="overflow-y-auto border border-gray-200 rounded-lg bg-white"
              style={{ width: col.width, flexShrink: 0 }}
            >
              <RenderPanel name={col.panel} props={panelProps[col.panel]} />
            </div>
          ))}
        </div>
      )}

      {/* Bottom */}
      {layout.bottom && (
        <div className="shrink-0 pt-2">
          <RenderPanel name={layout.bottom} props={panelProps[layout.bottom]} />
        </div>
      )}
    </div>
  )
}
