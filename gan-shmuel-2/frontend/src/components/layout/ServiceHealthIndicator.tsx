import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Collapse,
  IconButton,
  Skeleton,
  Tooltip,
  Typography,
  useTheme,
} from '@mui/material';
import {
  CheckCircle,
  Error,
  ExpandMore,
  ExpandLess,
  Warning,
  Info,
} from '@mui/icons-material';
import { useWeightServiceHealth, useBillingServiceHealth, useShiftServiceHealth, useRegistrationServiceHealth } from '@/hooks';
import type { WeightHealthResponse, BillingHealthResponse, ShiftHealthResponse, RegistrationHealthResponse } from '@/types';

interface ServiceStatus {
  name: string;
  data?: WeightHealthResponse | BillingHealthResponse | ShiftHealthResponse | RegistrationHealthResponse;
  isLoading: boolean;
  isError: boolean;
  error?: Error;
}

interface ServiceCardProps {
  service: ServiceStatus;
}

const ServiceCard: React.FC<ServiceCardProps> = ({ service }) => {
  const [expanded, setExpanded] = useState(false);
  const theme = useTheme();

  const getStatusColor = () => {
    if (service.isLoading) return theme.palette.grey[500];
    if (service.isError) return theme.palette.error.main;
    if (service.data?.status === 'healthy') return theme.palette.success.main;
    return theme.palette.warning.main;
  };

  const getStatusIcon = () => {
    if (service.isLoading) {
      return <CircularProgress size={16} />;
    }
    if (service.isError) {
      return <Error fontSize="small" />;
    }
    if (service.data?.status === 'healthy') {
      return <CheckCircle fontSize="small" />;
    }
    return <Warning fontSize="small" />;
  };

  const getDisplayName = () => {
    if (service.data?.service) {
      return service.data.service.charAt(0).toUpperCase() + service.data.service.slice(1);
    }
    return service.name;
  };

  const getStatusText = () => {
    if (service.isLoading) return 'Checking...';
    if (service.isError) return 'Unavailable';
    if (service.data?.status === 'healthy') return 'Healthy';
    return service.data?.status || 'Unknown';
  };

  return (
    <Card 
      sx={{ 
        minWidth: 200,
        border: `1px solid ${getStatusColor()}`,
        transition: 'all 0.2s ease-in-out',
        '&:hover': {
          transform: 'translateY(-2px)',
          boxShadow: theme.shadows[4],
        }
      }}
    >
      <CardContent sx={{ pb: 1, '&:last-child': { pb: 1 } }}>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Box sx={{ color: getStatusColor() }}>
              {getStatusIcon()}
            </Box>
            <Typography variant="body2" fontWeight={600}>
              {getDisplayName()}
            </Typography>
          </Box>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <Chip
              label={getStatusText()}
              size="small"
              sx={{
                bgcolor: getStatusColor(),
                color: 'white',
                fontWeight: 500,
                fontSize: '0.75rem',
                height: 20,
              }}
            />
            {service.data?.version && (
              <Tooltip title={`Click to ${expanded ? 'hide' : 'show'} details`}>
                <IconButton
                  size="small"
                  onClick={() => setExpanded(!expanded)}
                  sx={{ ml: 0.5 }}
                >
                  {expanded ? <ExpandLess fontSize="small" /> : <ExpandMore fontSize="small" />}
                </IconButton>
              </Tooltip>
            )}
          </Box>
        </Box>

        <Collapse in={expanded}>
          <Box sx={{ mt: 1, pt: 1, borderTop: `1px solid ${theme.palette.divider}` }}>
            {service.data?.version && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                <Info fontSize="small" color="action" />
                <Typography variant="caption" color="text.secondary">
                  Version: {service.data.version}
                </Typography>
              </Box>
            )}
            {service.data && 'database' in service.data && service.data.database && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Info fontSize="small" color="action" />
                <Typography variant="caption" color="text.secondary">
                  Database: {service.data.database}
                </Typography>
              </Box>
            )}
            {service.isError && service.error && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Error fontSize="small" color="error" />
                <Typography variant="caption" color="error">
                  {service.error.message}
                </Typography>
              </Box>
            )}
          </Box>
        </Collapse>
      </CardContent>
    </Card>
  );
};

const ServiceHealthIndicator: React.FC = () => {
  const { data: weightHealth, isLoading: weightLoading, isError: weightError, error: weightErrorObj } = useWeightServiceHealth();
  const { data: billingHealth, isLoading: billingLoading, isError: billingError, error: billingErrorObj } = useBillingServiceHealth();
  const { data: shiftHealth, isLoading: shiftLoading, isError: shiftError, error: shiftErrorObj } = useShiftServiceHealth();
  const { data: registrationHealth, isLoading: registrationLoading, isError: registrationError, error: registrationErrorObj } = useRegistrationServiceHealth();

  const services: ServiceStatus[] = [
    {
      name: 'Weight Service',
      data: weightHealth,
      isLoading: weightLoading,
      isError: weightError,
      error: weightErrorObj as Error,
    },
    {
      name: 'Billing Service',
      data: billingHealth,
      isLoading: billingLoading,
      isError: billingError,
      error: billingErrorObj as Error,
    },
    {
      name: 'Shift Service',
      data: shiftHealth,
      isLoading: shiftLoading,
      isError: shiftError,
      error: shiftErrorObj as Error,
    },
    {
      name: 'Provider Registration',
      data: registrationHealth,
      isLoading: registrationLoading,
      isError: registrationError,
      error: registrationErrorObj as Error,
    },
  ];

  const allLoading = services.every(service => service.isLoading);
  const hasErrors = services.some(service => service.isError);
  const allHealthy = services.every(service => 
    !service.isLoading && !service.isError && service.data?.status === 'healthy'
  );

  if (allLoading) {
    return (
      <Box sx={{ display: 'flex', gap: 2 }}>
        {[1, 2, 3, 4].map((i) => (
          <Skeleton key={i} variant="rounded" width={200} height={60} />
        ))}
      </Box>
    );
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
        <Typography variant="caption" fontWeight={600} color="text.secondary">
          System Services
        </Typography>
        <Chip
          label={allHealthy ? 'All Operational' : hasErrors ? 'Issues Detected' : 'Checking...'}
          size="small"
          color={allHealthy ? 'success' : hasErrors ? 'error' : 'default'}
          sx={{ fontSize: '0.7rem', height: 18 }}
        />
      </Box>
      <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
        {services.map((service, index) => (
          <ServiceCard key={index} service={service} />
        ))}
      </Box>
    </Box>
  );
};

export default ServiceHealthIndicator;