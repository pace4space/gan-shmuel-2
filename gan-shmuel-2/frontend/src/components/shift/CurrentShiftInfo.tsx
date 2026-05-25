import React from 'react';
import {
  Box,
  Typography,
  Chip,
  Card,
  CardContent,
  Skeleton,
  Stack,
} from '@mui/material';
import {
  Person,
  Schedule,
  PlayArrow,
  Stop,
} from '@mui/icons-material';
import { Shift } from '@/types';

interface CurrentShiftInfoProps {
  currentShift: Shift | null | undefined;
  isLoading: boolean;
}

export const CurrentShiftInfo: React.FC<CurrentShiftInfoProps> = ({
  currentShift,
  isLoading,
}) => {
  if (isLoading) {
    return (
      <Card variant="outlined">
        <CardContent>
          <Skeleton variant="text" width="40%" height={28} />
          <Skeleton variant="text" width="60%" height={20} sx={{ mt: 1 }} />
          <Stack direction="row" spacing={1} sx={{ mt: 2 }}>
            <Skeleton variant="rounded" width={80} height={24} />
            <Skeleton variant="rounded" width={120} height={24} />
          </Stack>
        </CardContent>
      </Card>
    );
  }

  if (!currentShift) {
    return (
      <Card variant="outlined" sx={{ bgcolor: 'grey.50' }}>
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <Stop sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary">
            No Active Shift
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Start a new shift to begin tracking operations
          </Typography>
        </CardContent>
      </Card>
    );
  }

  const formatDuration = (hours?: number) => {
    if (!hours) return 'Just started';
    const h = Math.floor(hours);
    const m = Math.floor((hours - h) * 60);
    return `${h}h ${m}m`;
  };

  const getShiftTypeColor = (type?: string | null) => {
    switch (type) {
      case 'morning': return 'success';
      case 'afternoon': return 'warning';
      case 'night': return 'info';
      default: return 'default';
    }
  };

  return (
    <Card variant="outlined" sx={{ bgcolor: 'primary.50', borderColor: 'primary.200' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <PlayArrow sx={{ color: 'success.main', mr: 1 }} />
          <Typography variant="h6" sx={{ fontWeight: 600 }}>
            Shift Active
          </Typography>
        </Box>

        <Stack spacing={2}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Person sx={{ fontSize: 20, color: 'text.secondary' }} />
            <Typography variant="body1" sx={{ fontWeight: 500 }}>
              {currentShift.operator_name}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              ({currentShift.operator_id})
            </Typography>
          </Box>

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Schedule sx={{ fontSize: 20, color: 'text.secondary' }} />
            <Typography variant="body2">
              Started: {new Date(currentShift.start_time).toLocaleString()}
            </Typography>
          </Box>

          <Stack direction="row" spacing={1}>
            <Chip
              label={currentShift.shift_type || 'Unspecified'}
              color={getShiftTypeColor(currentShift.shift_type)}
              size="small"
            />
            <Chip
              label={`Duration: ${formatDuration(currentShift.duration_hours)}`}
              variant="outlined"
              size="small"
            />
            <Chip
              label={currentShift.status.toUpperCase()}
              color={currentShift.status === 'active' ? 'success' : 'default'}
              size="small"
            />
          </Stack>

          {currentShift.notes && (
            <Typography variant="body2" color="text.secondary" sx={{ fontStyle: 'italic' }}>
              Notes: {currentShift.notes}
            </Typography>
          )}
        </Stack>
      </CardContent>
    </Card>
  );
};