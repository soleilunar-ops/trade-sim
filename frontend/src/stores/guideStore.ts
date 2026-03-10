import { create } from 'zustand'

interface GuideState {
  guideEnabled: boolean
  toggleGuide: () => void
  guideLevels: Record<string, number>  // field_key → 현재 guide_level
  setGuideLevels: (levels: Record<string, number>) => void
}

export const useGuideStore = create<GuideState>((set) => ({
  guideEnabled: true,
  toggleGuide: () => set((s) => ({ guideEnabled: !s.guideEnabled })),
  guideLevels: {},
  setGuideLevels: (levels) => set({ guideLevels: levels }),
}))
