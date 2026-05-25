import React from 'react';
import { Box, Typography } from '@mui/material';
import { BugReport } from '@mui/icons-material';
import E2ETestRunner from '@/components/e2e/E2ETestRunner';

export const E2EDashboard: React.FC = () => {
  return (
    <Box>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 3 }}>
        <BugReport sx={{ fontSize: 32, color: 'primary.main' }} />
        <Box>
          <Typography variant="h4">E2E Test Suite</Typography>
          <Typography variant="body2" color="text.secondary">
            Live Playwright test execution — results stream as each test runs
          </Typography>
        </Box>
      </Box>
      <E2ETestRunner />
    </Box>
  );
};
