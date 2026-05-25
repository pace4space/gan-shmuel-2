import React from 'react';
import { Grid, Typography, Box, alpha, Alert, CircularProgress } from '@mui/material';
import { Business, LocalShipping, Receipt, Calculate } from '@mui/icons-material';
import { useBillingServiceHealth } from '@/hooks';

// Import components individually to isolate any issues
const ProviderManagement = React.lazy(() => 
  import('@/components/billing/ProviderManagement').then(module => ({ default: module.ProviderManagement }))
);
const TruckManagement = React.lazy(() => 
  import('@/components/billing/TruckManagement').then(module => ({ default: module.TruckManagement }))
);
const RateManagement = React.lazy(() => 
  import('@/components/billing/RateManagement').then(module => ({ default: module.RateManagement }))
);
const BillGeneration = React.lazy(() => 
  import('@/components/billing/BillGeneration').then(module => ({ default: module.BillGeneration }))
);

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
          bgcolor: (theme) => alpha(theme.palette.secondary.main, 0.1),
          color: 'secondary.main',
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
    <React.Suspense fallback={
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
        <CircularProgress />
      </Box>
    }>
      {children}
    </React.Suspense>
  </Box>
);

export const BillingDashboard: React.FC = () => {
  const { isError: healthError } = useBillingServiceHealth();

  if (healthError) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography variant="h3" gutterBottom>
          Billing & Finance
        </Typography>
        <Alert severity="error" sx={{ mt: 2 }}>
          <Typography variant="h6" gutterBottom>
            Billing Service Unavailable
          </Typography>
          <Typography variant="body2">
            The billing service is not responding. Please ensure:
          </Typography>
          <ul>
            <li>Billing service is running on port 5002</li>
            <li>Database connections are working</li>
            <li>Network connectivity is available</li>
          </ul>
          <Typography variant="body2" sx={{ mt: 1 }}>
            Try: <code>curl http://localhost:5002/health</code>
          </Typography>
        </Alert>
      </Box>
    );
  }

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
          Billing & Finance
        </Typography>
        <Typography variant="subtitle1" color="text.secondary">
          Provider management, rate setting, and invoice generation
        </Typography>
      </Box>

      <Grid container spacing={3}>
        <Grid item xs={12} lg={6}>
          <DashboardSection
            title="Provider Management"
            subtitle="Register and manage agricultural providers"
            icon={<Business />}
          >
            <ProviderManagement />
          </DashboardSection>
        </Grid>
        
        <Grid item xs={12} lg={6}>
          <DashboardSection
            title="Truck Registration"
            subtitle="Associate trucks with providers"
            icon={<LocalShipping />}
          >
            <TruckManagement />
          </DashboardSection>
        </Grid>

        <Grid item xs={12} lg={6}>
          <DashboardSection
            title="Rate Configuration"
            subtitle="Upload and manage product pricing"
            icon={<Receipt />}
          >
            <RateManagement />
          </DashboardSection>
        </Grid>

        <Grid item xs={12} lg={6}>
          <DashboardSection
            title="Bill Generation"
            subtitle="Create invoices and billing statements"
            icon={<Calculate />}
          >
            <BillGeneration />
          </DashboardSection>
        </Grid>
      </Grid>
    </Box>
  );
};