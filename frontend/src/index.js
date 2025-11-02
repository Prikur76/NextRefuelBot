import React from 'react';
import ReactDOM from 'react-dom/client';
import { createTheme, ThemeProvider, CssBaseline } from '@mui/material';
import App from './App';

function getStoredTheme() {
  return localStorage.getItem('theme') || 'light';
}

const getTheme = (mode) =>
  createTheme({
    palette: {
      mode,
      primary: { 
        main: '#1976d2',
        light: '#42a5f5',
        dark: '#1565c0'
      },
      secondary: { 
        main: '#9c27b0',
        light: '#ba68c8',
        dark: '#7b1fa2'
      },
    },
    typography: {
      fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    },
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            textTransform: 'none',
            borderRadius: 8,
          },
        },
      },
      MuiPaper: {
        styleOverrides: {
          root: {
            borderRadius: 12,
          },
        },
      },
    },
  });

function ThemedApp() {
  const [mode, setMode] = React.useState(getStoredTheme());

  const toggleTheme = () => {
    const newMode = mode === 'light' ? 'dark' : 'light';
    setMode(newMode);
    localStorage.setItem('theme', newMode);
  };

  const theme = React.useMemo(() => getTheme(mode), [mode]);

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <App toggleTheme={toggleTheme} currentTheme={mode} />
    </ThemeProvider>
  );
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<ThemedApp />);
