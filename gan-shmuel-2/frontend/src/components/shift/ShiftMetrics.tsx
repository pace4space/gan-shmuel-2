import React from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Avatar,
} from '@mui/material';
import {
  TrendingUp,
  Scale,
  LocalShipping,
  Error,
  Timer,
} from '@mui/icons-material';
import { ShiftMetrics as ShiftMetricsType } from '@/types';

interface ShiftMetricsProps {
  metrics: ShiftMetricsType;
}

interface MetricCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  color: string;
  subtitle?: string;
}

const MetricCard: React.FC<MetricCardProps> = ({ title, value, icon, color, subtitle }) => (
  <Card variant="outlined" sx={{ height: '100%' }}>
    <CardContent>
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
        <Avatar sx={{ bgcolor: `${color}.main`, mr: 2, width: 40, height: 40 }}>
          {icon}
        </Avatar>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700, color: 'text.primary' }}>
            {value}
          </Typography>
        </Box>
      </Box>
      <Typography variant="body2" color="text.primary" sx={{ fontWeight: 500 }}>
        {title}
      </Typography>
      {subtitle && (
        <Typography variant="caption" color="text.secondary">
          {subtitle}
        </Typography>
      )}
    </CardContent>
  </Card>
);

export const ShiftMetrics: React.FC<ShiftMetricsProps> = ({ metrics }) => {
  const formatWeight = (kg: number) => {
    if (kg >= 1000) {
      return `${(kg / 1000).toFixed(1)}t`;
    }
    return `${kg.toFixed(0)}kg`;
  };

  const formatTime = (seconds: number) => {
    if (seconds < 60) return `${seconds}s`;
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}m ${remainingSeconds}s`;
  };

  return (
    <Grid container spacing={3}>
      <Grid item xs={12} sm={6} md={2.4}>
        <MetricCard
          title="Transactions"
          value={metrics.transactions_count}
          icon={<TrendingUp />}
          color="primary"
          subtitle="Total processed"
        />
      </Grid>
      
      <Grid item xs={12} sm={6} md={2.4}>
        <MetricCard
          title="Total Weight"
          value={formatWeight(metrics.total_weight_kg)}
          icon={<Scale />}
          color="success"
          subtitle="Net fruit weight"
        />
      </Grid>
      
      <Grid item xs={12} sm={6} md={2.4}>
        <MetricCard
          title="Trucks"
          value={metrics.trucks_processed}
          icon={<LocalShipping />}
          color="info"
          subtitle="Vehicles processed"
        />
      </Grid>
      
      <Grid item xs={12} sm={6} md={2.4}>
        <MetricCard
          title="Errors"
          value={metrics.errors_count}
          icon={<Error />}
          color="error"
          subtitle="Issues encountered"
        />
      </Grid>
      
      <Grid item xs={12} sm={6} md={2.4}>
        <MetricCard
          title="Avg Time"
          value={formatTime(metrics.avg_processing_time_sec)}
          icon={<Timer />}
          color="warning"
          subtitle="Per transaction"
        />
      </Grid>
    </Grid>
  );
};