import React, { createContext, useContext, useState, useMemo, useEffect } from 'react'
import { ThemeProvider as MuiThemeProvider, createTheme, Theme } from '@mui/material'

type ThemeMode = 'light' | 'dark' | 'high-contrast' | 'colorblind'

interface ThemeContextType {
  mode: ThemeMode
  setMode: (mode: ThemeMode) => void
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined)

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [mode, setMode] = useState<ThemeMode>('light')

  useEffect(() => {
    // Load theme from localStorage
    const savedTheme = localStorage.getItem('theme') as ThemeMode
    if (savedTheme) {
      setMode(savedTheme)
    }
  }, [])

  const theme = useMemo(() => {
    const getThemeConfig = () => {
      switch (mode) {
        case 'dark':
          return {
            palette: {
              mode: 'dark' as const,
              primary: { main: '#00A3E0' },
              secondary: { main: '#FF6900' },
            },
          }
        case 'high-contrast':
          return {
            palette: {
              mode: 'dark' as const,
              primary: { main: '#FFFFFF' },
              secondary: { main: '#FFFF00' },
              background: {
                default: '#000000',
                paper: '#000000',
              },
              text: {
                primary: '#FFFFFF',
                secondary: '#FFFF00',
              },
            },
          }
        case 'colorblind':
          return {
            palette: {
              mode: 'light' as const,
              primary: { main: '#0072B2' },
              secondary: { main: '#D55E00' },
              success: { main: '#009E73' },
              error: { main: '#CC79A7' },
            },
          }
        default:
          return {
            palette: {
              mode: 'light' as const,
              primary: { main: '#00A3E0' },
              secondary: { main: '#FF6900' },
            },
          }
      }
    }

    return createTheme(getThemeConfig())
  }, [mode])

  const handleSetMode = (newMode: ThemeMode) => {
    setMode(newMode)
    localStorage.setItem('theme', newMode)
  }

  return (
    <ThemeContext.Provider value={{ mode, setMode: handleSetMode }}>
      <MuiThemeProvider theme={theme}>{children}</MuiThemeProvider>
    </ThemeContext.Provider>
  )
}

export function useTheme() {
  const context = useContext(ThemeContext)
  if (context === undefined) {
    throw new Error('useTheme must be used within a ThemeProvider')
  }
  return context
}
