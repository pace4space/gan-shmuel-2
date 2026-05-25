import React from 'react';
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  Container,
  Paper,
  Avatar,
  IconButton,
  Tooltip,
  Divider,
  Tabs,
  Tab,
} from '@mui/material';
import {
  Factory,
  Settings,
  Notifications,
  AccountCircle,
  TrendingUp,
  Schedule,
  Scale,
  Receipt,
  Group,
  Storefront,
  BugReport,
} from '@mui/icons-material';
import { useLocation, useNavigate } from 'react-router-dom';
import ServiceHealthIndicator from './ServiceHealthIndicator';

interface MainLayoutProps {
  children: React.ReactNode;
}


const StatsBar: React.FC = () => {
  const currentTime = new Date().toLocaleTimeString('en-US', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
  });

  const currentDate = new Date().toLocaleDateString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });

  return (
    <Paper 
      elevation={0} 
      sx={{ 
        p: 2, 
        mb: 3, 
        background: 'linear-gradient(135deg, #1565c0 0%, #42a5f5 100%)',
        color: 'white',
        borderRadius: 2,
      }}
    >
      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 3 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Schedule fontSize="small" />
              <Typography variant="body2" sx={{ fontWeight: 500 }}>
                {currentDate} • {currentTime}
              </Typography>
            </Box>
            <Divider orientation="vertical" flexItem sx={{ borderColor: 'rgba(255,255,255,0.3)' }} />
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <TrendingUp fontSize="small" />
              <Typography variant="body2" sx={{ fontWeight: 500 }}>
                System Status: Operational
              </Typography>
            </Box>
          </Box>
        </Box>
        <ServiceHealthIndicator />
      </Box>
    </Paper>
  );
};

export const MainLayout: React.FC<MainLayoutProps> = ({ children }) => {
  const location = useLocation();
  const navigate = useNavigate();

  const getCurrentTab = (pathname: string) => {
    if (pathname === '/billing') return 1;
    if (pathname === '/shifts') return 2;
    if (pathname === '/marketplace') return 3;
    if (pathname === '/e2e') return 4;
    return 0;
  };

  const currentTab = getCurrentTab(location.pathname);

  const handleTabChange = (_: React.SyntheticEvent, newValue: number) => {
    const paths = ['/weight', '/billing', '/shifts', '/marketplace', '/e2e'];
    navigate(paths[newValue]);
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <AppBar 
        position="static" 
        elevation={0}
        sx={{ 
          background: 'linear-gradient(135deg, #0d47a1 0%, #1565c0 100%)',
          borderBottom: '1px solid rgba(255,255,255,0.1)',
        }}
      >
        <Toolbar sx={{ justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Avatar sx={{ bgcolor: 'rgba(255,255,255,0.15)' }}>
              <Factory />
            </Avatar>
            <Box>
              <Typography variant="h6" sx={{ fontWeight: 700, letterSpacing: '-0.5px' }}>
                Gan Shmuel
              </Typography>
              <Typography variant="caption" sx={{ opacity: 0.8, fontSize: '0.75rem' }}>
                Industrial Weight Management System
              </Typography>
            </Box>
          </Box>

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Tooltip title="Notifications">
              <IconButton color="inherit" sx={{ '&:hover': { bgcolor: 'rgba(255,255,255,0.1)' } }}>
                <Notifications />
              </IconButton>
            </Tooltip>
            <Tooltip title="Settings">
              <IconButton color="inherit" sx={{ '&:hover': { bgcolor: 'rgba(255,255,255,0.1)' } }}>
                <Settings />
              </IconButton>
            </Tooltip>
            <Tooltip title="Account">
              <IconButton color="inherit" sx={{ '&:hover': { bgcolor: 'rgba(255,255,255,0.1)' } }}>
                <AccountCircle />
              </IconButton>
            </Tooltip>
          </Box>
        </Toolbar>
        
        {/* Navigation Tabs */}
        <Box sx={{ borderTop: '1px solid rgba(255,255,255,0.1)' }}>
          <Container maxWidth="xl">
            <Tabs
              value={currentTab}
              onChange={handleTabChange}
              textColor="inherit"
              indicatorColor="secondary"
              sx={{
                '& .MuiTab-root': {
                  color: 'rgba(255,255,255,0.7)',
                  fontWeight: 600,
                  textTransform: 'none',
                  minHeight: 48,
                  '&.Mui-selected': {
                    color: 'white',
                  },
                  '&:hover': {
                    color: 'white',
                    bgcolor: 'rgba(255,255,255,0.1)',
                  },
                },
                '& .MuiTabs-indicator': {
                  backgroundColor: '#ff9800',
                  height: 3,
                },
              }}
            >
              <Tab 
                icon={<Scale />} 
                label="Weight Operations" 
                iconPosition="start"
                sx={{ gap: 1 }}
              />
              <Tab 
                icon={<Receipt />} 
                label="Billing & Finance" 
                iconPosition="start"
                sx={{ gap: 1 }}
              />
              <Tab
                icon={<Group />}
                label="Shift Management"
                iconPosition="start"
                sx={{ gap: 1 }}
              />
              <Tab
                icon={<Storefront />}
                label="Provider Marketplace"
                iconPosition="start"
                sx={{ gap: 1 }}
              />
              <Tab
                icon={<BugReport />}
                label="E2E Tests"
                iconPosition="start"
                sx={{ gap: 1 }}
              />
            </Tabs>
          </Container>
        </Box>
      </AppBar>

      <Box sx={{ flex: 1, bgcolor: 'background.default' }}>
        <Container maxWidth="xl" sx={{ py: 3 }}>
          <StatsBar />
          {children}
        </Container>
      </Box>

      <Box 
        component="footer" 
        sx={{ 
          py: 2, 
          px: 3, 
          bgcolor: 'background.paper',
          borderTop: '1px solid',
          borderColor: 'divider',
          mt: 'auto',
        }}
      >
        <Container maxWidth="xl">
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Typography variant="body2" color="text.secondary">
              © 2024 Gan Shmuel Industrial Solutions. All rights reserved.
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Version 2.0.0 • Built with React & TypeScript
            </Typography>
          </Box>
        </Container>
      </Box>
    </Box>
  );
};