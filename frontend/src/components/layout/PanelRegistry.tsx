'use client'

import dynamic from 'next/dynamic'
import type { ComponentType } from 'react'

// 구현 완료된 패널
const FormPanel = dynamic(() => import('@/components/panels/FormPanel'))
const DocViewerPanel = dynamic(() => import('@/components/panels/DocViewerPanel'))
const GuidePanel = dynamic(() => import('@/components/panels/GuidePanel'))
const FeedbackPanel = dynamic(() => import('@/components/panels/FeedbackPanel'))
const ScenarioBar = dynamic(() => import('@/components/panels/ScenarioBar'))
const ComparePanel = dynamic(() => import('@/components/panels/ComparePanel'))
const CalcPanel = dynamic(() => import('@/components/panels/CalcPanel'))
const TreePanel = dynamic(() => import('@/components/panels/TreePanel'))
const EmailEditorPanel = dynamic(() => import('@/components/panels/EmailEditorPanel'))
const ChatPanel = dynamic(() => import('@/components/panels/ChatPanel'))

// 미구현 패널용 Placeholder
function createPlaceholder(name: string): ComponentType<any> {
  function Placeholder() {
    return (
      <div className="flex items-center justify-center h-full min-h-[120px] border-2 border-dashed border-gray-300 rounded-lg bg-gray-50">
        <span className="text-sm text-gray-400">{name} — 준비 중</span>
      </div>
    )
  }
  Placeholder.displayName = name
  return Placeholder
}

const PANEL_REGISTRY: Record<string, ComponentType<any>> = {
  FormPanel,
  DocViewerPanel,
  GuidePanel,
  FeedbackPanel,
  ScenarioBar,
  ComparePanel,
  CalcPanel,
  TreePanel,
  EmailEditorPanel,
  ChatPanel,
  // 미구현 — Placeholder
  ChartPanel: createPlaceholder('ChartPanel'),
  ReportPanel: createPlaceholder('ReportPanel'),
  EventBar: createPlaceholder('EventBar'),
}

export function getPanel(name: string): ComponentType<any> | null {
  return PANEL_REGISTRY[name] || null
}

export default PANEL_REGISTRY
