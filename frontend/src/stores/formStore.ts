import { create } from 'zustand'

interface FormState {
  currentFieldKey: string | null
  setCurrentFieldKey: (key: string | null) => void
  formData: Record<string, any>
  setFormData: (data: Record<string, any>) => void
}

export const useFormStore = create<FormState>((set) => ({
  currentFieldKey: null,
  setCurrentFieldKey: (key) => set({ currentFieldKey: key }),
  formData: {},
  setFormData: (data) => set({ formData: data }),
}))
