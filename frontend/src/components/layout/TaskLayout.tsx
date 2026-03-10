'use client'

import { useState, useEffect } from 'react'
import { TaskLayoutData } from '@/types/layout'
import DesktopLayout from './DesktopLayout'
import MobileLayout from './MobileLayout'

interface TaskLayoutProps {
  layoutData: TaskLayoutData
  panelProps: Record<string, any>
}

function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(false)

  useEffect(() => {
    const mql = window.matchMedia(query)
    setMatches(mql.matches)
    const handler = (e: MediaQueryListEvent) => setMatches(e.matches)
    mql.addEventListener('change', handler)
    return () => mql.removeEventListener('change', handler)
  }, [query])

  return matches
}

export default function TaskLayout({ layoutData, panelProps }: TaskLayoutProps) {
  const isDesktop = useMediaQuery('(min-width: 1024px)')

  if (isDesktop) {
    return (
      <DesktopLayout
        layout={layoutData.layout_desktop}
        panelProps={panelProps}
      />
    )
  }

  return (
    <MobileLayout
      layout={layoutData.layout_mobile}
      panelProps={panelProps}
    />
  )
}
