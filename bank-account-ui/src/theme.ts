import { createTheme } from '@mui/material/styles';

// Shared component overrides for both themes
const getComponentOverrides = (mode: 'light' | 'dark') => ({
  MuiCssBaseline: {
    styleOverrides: {
      body: {
        scrollbarColor: mode === 'light' ? '#c5c6d0 #f1f2f8' : '#4a4a5a #1a1a2e',
        '&::-webkit-scrollbar, & *::-webkit-scrollbar': {
          width: 8,
          height: 8,
        },
        '&::-webkit-scrollbar-thumb, & *::-webkit-scrollbar-thumb': {
          borderRadius: 8,
          backgroundColor: mode === 'light' ? '#c5c6d0' : '#4a4a5a',
        },
        '&::-webkit-scrollbar-track, & *::-webkit-scrollbar-track': {
          backgroundColor: 'transparent',
        },
      },
    },
  },
  MuiButton: {
    styleOverrides: {
      root: {
        borderRadius: 8,
        padding: '12px 24px',
        fontSize: '0.9375rem',
        fontWeight: 600,
      },
      contained: {
        boxShadow: 'none',
        '&:hover': {
          boxShadow: '0 2px 8px rgba(7, 112, 227, 0.25)',
        },
      },
      outlined: {
        borderWidth: 2,
        '&:hover': {
          borderWidth: 2,
        },
      },
    },
  },
  MuiCard: {
    styleOverrides: {
      root: {
        backgroundImage: 'none',
        borderRadius: 16,
        boxShadow: mode === 'light'
          ? '0 1px 3px rgba(17, 18, 54, 0.08)'
          : '0 1px 3px rgba(0, 0, 0, 0.3)',
        border: 'none',
      },
    },
  },
  MuiPaper: {
    styleOverrides: {
      root: {
        backgroundImage: 'none',
      },
      elevation1: {
        boxShadow: mode === 'light'
          ? '0 1px 3px rgba(17, 18, 54, 0.08)'
          : '0 1px 3px rgba(0, 0, 0, 0.3)',
      },
    },
  },
  MuiFab: {
    styleOverrides: {
      root: {
        boxShadow: '0 4px 12px rgba(7, 112, 227, 0.3)',
      },
    },
  },
  MuiChip: {
    styleOverrides: {
      root: {
        borderRadius: 6,
        fontWeight: 500,
      },
    },
  },
  MuiDialog: {
    styleOverrides: {
      paper: {
        borderRadius: 20,
        boxShadow: mode === 'light'
          ? '0 8px 32px rgba(17, 18, 54, 0.15)'
          : '0 8px 32px rgba(0, 0, 0, 0.4)',
      },
    },
  },
  MuiTextField: {
    styleOverrides: {
      root: {
        '& .MuiOutlinedInput-root': {
          borderRadius: 8,
          backgroundColor: mode === 'light' ? '#ffffff' : '#2a2a3e',
          '& fieldset': {
            borderColor: mode === 'light' ? 'rgba(17, 18, 54, 0.15)' : 'rgba(255, 255, 255, 0.15)',
            borderWidth: 1,
          },
          '&:hover fieldset': {
            borderColor: mode === 'light' ? 'rgba(17, 18, 54, 0.3)' : 'rgba(255, 255, 255, 0.3)',
          },
          '&.Mui-focused fieldset': {
            borderColor: '#0770e3',
            borderWidth: 2,
          },
        },
      },
    },
  },
  MuiSelect: {
    styleOverrides: {
      root: {
        borderRadius: 8,
      },
    },
  },
  MuiTab: {
    styleOverrides: {
      root: {
        textTransform: 'none' as const,
        fontWeight: 600,
        fontSize: '0.9375rem',
        minHeight: 44,
      },
    },
  },
  MuiTabs: {
    styleOverrides: {
      indicator: {
        height: 3,
        borderRadius: 2,
      },
    },
  },
  MuiAppBar: {
    styleOverrides: {
      root: {
        backgroundImage: 'none',
        boxShadow: mode === 'light'
          ? '0 1px 0 rgba(17, 18, 54, 0.08)'
          : '0 1px 0 rgba(255, 255, 255, 0.08)',
      },
    },
  },
  MuiAlert: {
    styleOverrides: {
      root: {
        borderRadius: 12,
      },
    },
  },
  MuiSkeleton: {
    styleOverrides: {
      root: {
        backgroundColor: mode === 'light' ? 'rgba(17, 18, 54, 0.06)' : 'rgba(255, 255, 255, 0.1)',
      },
    },
  },
});

// Shared typography
const typography = {
  fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
  h1: {
    fontSize: '2rem',
    fontWeight: 700,
    letterSpacing: '-0.02em',
  },
  h2: {
    fontSize: '1.75rem',
    fontWeight: 700,
    letterSpacing: '-0.01em',
  },
  h3: {
    fontSize: '1.5rem',
    fontWeight: 600,
  },
  h4: {
    fontSize: '1.25rem',
    fontWeight: 600,
  },
  h5: {
    fontSize: '1rem',
    fontWeight: 600,
  },
  h6: {
    fontSize: '0.875rem',
    fontWeight: 600,
  },
  body1: {
    fontSize: '1rem',
    lineHeight: 1.6,
  },
  body2: {
    fontSize: '0.875rem',
    lineHeight: 1.5,
  },
  button: {
    textTransform: 'none' as const,
    fontWeight: 600,
  },
};

// Shared shape
const shape = {
  borderRadius: 12,
};

// Light theme
export const lightTheme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#0770e3',
      light: '#4a9ff5',
      dark: '#0557b0',
      contrastText: '#ffffff',
    },
    secondary: {
      main: '#00a698',
      light: '#33b8ac',
      dark: '#008577',
      contrastText: '#ffffff',
    },
    background: {
      default: '#f1f2f8',
      paper: '#ffffff',
    },
    text: {
      primary: '#111236',
      secondary: '#545860',
    },
    success: {
      main: '#00a698',
      light: '#33b8ac',
      dark: '#008577',
    },
    error: {
      main: '#d1435b',
      light: '#db6b7d',
      dark: '#a73548',
    },
    warning: {
      main: '#ffb54d',
      light: '#ffc670',
      dark: '#cc913d',
    },
    info: {
      main: '#0770e3',
      light: '#4a9ff5',
      dark: '#0557b0',
    },
    divider: 'rgba(17, 18, 54, 0.08)',
  },
  typography,
  shape,
  components: getComponentOverrides('light'),
});

// Dark theme
export const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#4a9ff5',
      light: '#7bb8f8',
      dark: '#0770e3',
      contrastText: '#ffffff',
    },
    secondary: {
      main: '#33b8ac',
      light: '#66ccc3',
      dark: '#00a698',
      contrastText: '#ffffff',
    },
    background: {
      default: '#0f0f1a',
      paper: '#1a1a2e',
    },
    text: {
      primary: '#f1f2f8',
      secondary: '#a0a4b8',
    },
    success: {
      main: '#33b8ac',
      light: '#66ccc3',
      dark: '#00a698',
    },
    error: {
      main: '#db6b7d',
      light: '#e5919f',
      dark: '#d1435b',
    },
    warning: {
      main: '#ffc670',
      light: '#ffd899',
      dark: '#ffb54d',
    },
    info: {
      main: '#4a9ff5',
      light: '#7bb8f8',
      dark: '#0770e3',
    },
    divider: 'rgba(255, 255, 255, 0.08)',
  },
  typography,
  shape,
  components: getComponentOverrides('dark'),
});

// Simple, clean color constants for account cards
export const accountColors = {
  bank: '#0770e3',
  savings: '#00a698',
  accent: '#d1435b',
  warning: '#ffb54d',
};

// Default export for backwards compatibility
export default lightTheme;
