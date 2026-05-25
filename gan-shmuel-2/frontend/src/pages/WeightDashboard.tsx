import React from 'react';
import { Grid, Typography, Box, alpha } from '@mui/material';
import { Scale, Insights, TrendingUp, Assessment } from '@mui/icons-material';
import { WeightForm, ContainerUpload, UnknownContainers, TransactionList } from '@/components/weight';

const DashboardSection: React.FC<{
  title: string;
  subtitle?: string;
  icon: React.ReactNode;
  children: React.ReactNode;
}> = ({ title, subtitle, icon, children }) => (
  <Box sx={{ mb: 4 }}>
    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 2 }}>
      <Box
        sx={{
          p: 1,
          borderRadius: 2,
          bgcolor: (theme) => alpha(theme.palette.primary.main, 0.1),
          color: 'primary.main',
        }}
      >
        {icon}
      </Box>
      <Box>
        <Typography variant="h5" sx={{ fontWeight: 600, color: 'text.primary' }}>
          {title}
        </Typography>
        {subtitle && (
          <Typography variant="body2" color="text.secondary">
            {subtitle}
          </Typography>
        )}
      </Box>
    </Box>
    {children}
  </Box>
);

export const WeightDashboard: React.FC = () => {
  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Typography 
          variant="h3" 
          sx={{ 
            fontWeight: 700, 
            color: 'text.primary',
            mb: 1,
          }}
        >
          Weight Operations
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Industrial weighing and container management system
        </Typography>
      </Box>

      <Grid container spacing={3}>
        <Grid item xs={12} xl={8}>
          <DashboardSection
            title="Record Weighing"
            subtitle="Capture truck and container weights with precision"
            icon={<Scale />}
          >
            <WeightForm />
          </DashboardSection>
        </Grid>
        
        <Grid item xs={12} xl={4}>
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <DashboardSection
                title="Container Management"
                subtitle="Batch upload and weight tracking"
                icon={<TrendingUp />}
              >
                <ContainerUpload />
              </DashboardSection>
            </Grid>
            <Grid item xs={12}>
              <DashboardSection
                title="System Alerts"
                subtitle="Missing tara weights and issues"
                icon={<Assessment />}
              >
                <UnknownContainers />
              </DashboardSection>
            </Grid>
          </Grid>
        </Grid>

        <Grid item xs={12}>
          <DashboardSection
            title="Transaction History"
            subtitle="Complete audit trail of all weighing operations"
            icon={<Insights />}
          >
            <TransactionList />
          </DashboardSection>
        </Grid>
      </Grid>
    </Box>
  );
};