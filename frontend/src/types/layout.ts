export interface DesktopLayoutData {
  top?: string
  left?: { panel: string; width: string }
  center?: { panel: string; width: string }
  right?: { panel: string; width: string }
  bottom?: string
}

export interface MobileTab {
  name: string
  panel: string
}

export interface MobileLayoutData {
  tabs: MobileTab[]
  default_tab: string
  bottom_fixed?: string
}

export interface TaskLayoutData {
  task_id: string
  layout_desktop: DesktopLayoutData
  layout_mobile: MobileLayoutData
  panel_config: Record<string, any>
}
