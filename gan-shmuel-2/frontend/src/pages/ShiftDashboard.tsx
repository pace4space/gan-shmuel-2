import React from 'react';
import {
  Box,
  Grid,
  Typography,
  Paper,
  Alert,
} from '@mui/material';
import {
  ShiftControl,
  CurrentShiftInfo,
  ShiftMetrics,
  OperatorManagement,
  HandoffInfo,
} from '@/components/shift';
import { useCurrentShift } from '@/hooks';

export const ShiftDashboard: React.FC = () => {
  const { data: currentShiftData, isLoading, error } = useCurrentShift();

  if (error) {
    return (
      <Alert severity="error" sx={{ mb: 3 }}>
        Failed to load shift data. Please check if the Shift Management Service is running.
      </Alert>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom sx={{ fontWeight: 700, color: 'text.primary' }}>
        Shift Management
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
        Manage operator shifts, track performance metrics, and handle shift transitions
      </Typography>

      <Grid container spacing={3}>
        {/* Current Shift and Controls */}
        <Grid item xs={12} lg={8}>
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Current Shift
            </Typography>
            <CurrentShiftInfo 
              currentShift={currentShiftData?.current_shift} 
              isLoading={isLoading} 
            />
          </Paper>

          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Shift Controls
            </Typography>
            <ShiftControl />
          </Paper>

          {currentShiftData?.shift_metrics && (
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" gutterBottom>
                Shift Performance
              </Typography>
              <ShiftMetrics metrics={currentShiftData.shift_metrics} />
            </Paper>
          )}
        </Grid>

        {/* Side Panel */}
        <Grid item xs={12} lg={4}>
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Operator Management
            </Typography>
            <OperatorManagement />
          </Paper>

          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Shift Handoff
            </Typography>
            <HandoffInfo />
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};