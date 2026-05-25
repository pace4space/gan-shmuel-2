import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { CssBaseline } from '@mui/material';
import { QueryProvider } from '@/contexts';
import { MainLayout } from '@/components/layout/MainLayout';
import { WeightDashboard } from '@/pages/WeightDashboard';
import { BillingDashboard } from '@/pages/BillingDashboard';
import { ShiftDashboard } from '@/pages/ShiftDashboard';
import { MarketplaceDashboard } from '@/pages/MarketplaceDashboard';
import { E2EDashboard } from '@/pages/E2EDashboard';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1565c0', // Professional blue
      dark: '#0d47a1',
      light: '#42a5f5',
    },
    secondary: {
      main: '#ef6c00', // Industrial orange
      dark: '#bf360c',
      light: '#ff9800',
    },
    background: {
      default: '#f5f7fa',
      paper: '#ffffff',
    },
    text: {
      primary: '#1a1a1a',
      secondary: '#6b7280',
    },
    success: {
      main: '#2e7d32',
    },
    warning: {
      main: '#ed6c02',
    },
    error: {
      main: '#d32f2f',
    },
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica", "Arial", sans-serif',
    h3: {
      fontWeight: 700,
      fontSize: '2.125rem',
      letterSpacing: '-0.01em',
    },
    h4: {
      fontWeight: 600,
      fontSize: '1.75rem',
      letterSpacing: '-0.005em',
    },
    h5: {
      fontWeight: 600,
      fontSize: '1.5rem',
    },
    h6: {
      fontWeight: 600,
      fontSize: '1.25rem',
    },
    subtitle1: {
      fontWeight: 500,
      fontSize: '1.125rem',
    },
    body1: {
      fontSize: '0.875rem',
      lineHeight: 1.5,
    },
    body2: {
      fontSize: '0.8125rem',
      lineHeight: 1.4,
    },
    button: {
      fontWeight: 600,
      textTransform: 'none',
      fontSize: '0.875rem',
    },
  },
  shape: {
    borderRadius: 12,
  },
  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          boxShadow: '0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1)',
          border: '1px solid rgb(226 232 240)',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          padding: '10px 24px',
          fontSize: '0.875rem',
          fontWeight: 600,
        },
        contained: {
          boxShadow: '0 1px 2px 0 rgb(0 0 0 / 0.05)',
          '&:hover': {
            boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1)',
          },
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 8,
          },
        },
      },
    },
    MuiSelect: {
      styleOverrides: {
        select: {
          borderRadius: 8,
        },
      },
    },
    MuiTableHead: {
      styleOverrides: {
        root: {
          '& .MuiTableCell-head': {
            backgroundColor: '#f8fafc',
            fontWeight: 600,
            fontSize: '0.75rem',
            textTransform: 'uppercase',
            letterSpacing: '0.05em',
            color: '#374151',
            borderBottom: '1px solid #e5e7eb',
          },
        },
      },
    },
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <QueryProvider>
        <Router>
          <MainLayout>
            <Routes>
              <Route path="/weight" element={<WeightDashboard />} />
              <Route path="/billing" element={<BillingDashboard />} />
              <Route path="/shifts" element={<ShiftDashboard />} />
              <Route path="/marketplace" element={<MarketplaceDashboard />} />
              <Route path="/e2e" element={<E2EDashboard />} />
              <Route path="/" element={<Navigate to="/weight" replace />} />
            </Routes>
          </MainLayout>
        </Router>
      </QueryProvider>
    </ThemeProvider>
  );
}

export default App;