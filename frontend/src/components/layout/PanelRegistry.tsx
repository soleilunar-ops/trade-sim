'use client'

import dynamic from 'next/dynamic'
import type { ComponentType } from 'react'

// 구현 완료된 패널 (13개 전체)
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
const ChartPanel = dynamic(() => import('@/components/panels/ChartPanel'))
const ReportPanel = dynamic(() => import('@/components/panels/ReportPanel'))
const EventBar = dynamic(() => import('@/components/panels/EventBar'))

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
  ChartPanel,
  ReportPanel,
  EventBar,
}

export function getPanel(name: string): ComponentType<any> | null {
  return PANEL_REGISTRY[name] || null
}

export default PANEL_REGISTRY
