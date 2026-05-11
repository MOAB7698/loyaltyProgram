import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface UIState {
  darkMode: boolean
  rtl: boolean
  language: 'en' | 'fa'
  toggleDarkMode: () => void
  toggleRTL: () => void
  setLanguage: (lang: 'en' | 'fa') => void
}

export const useUIStore = create<UIState>()(
  persist(
    (set) => ({
      darkMode: false,
      rtl: true,
      language: 'fa',
      toggleDarkMode: () => set((state) => ({ darkMode: !state.darkMode })),
      toggleRTL: () => set((state) => ({ rtl: !state.rtl })),
      setLanguage: (language) => set({ language }),
    }),
    {
      name: 'ui-storage',
    }
  )
)