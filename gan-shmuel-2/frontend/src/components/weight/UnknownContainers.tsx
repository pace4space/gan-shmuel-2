import React from 'react';
import {
  Card,
  CardContent,
  Button,
  Alert,
  Chip,
  Box,
  Typography,
  CircularProgress,
} from '@mui/material';
import { Refresh } from '@mui/icons-material';
import { useUnknownContainers } from '@/hooks';

export const UnknownContainers: React.FC = () => {
  const { data: unknownContainers, isLoading, isError, error, refetch } = useUnknownContainers();

  return (
    <Card sx={{ height: 'fit-content' }}>
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
          <Box>
            <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
              Container Alerts
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Containers missing tara weight data
            </Typography>
          </Box>
          <Button
            onClick={() => refetch()}
            disabled={isLoading}
            startIcon={isLoading ? <CircularProgress size={16} /> : <Refresh />}
            size="small"
            sx={{ textTransform: 'none' }}
          >
            Refresh
          </Button>
        </Box>

        {isLoading && (
          <Box display="flex" justifyContent="center" alignItems="center" p={3}>
            <CircularProgress size={24} />
            <Typography variant="body2" color="text.secondary" sx={{ ml: 2 }}>
              Checking containers...
            </Typography>
          </Box>
        )}

        {isError && (
          <Alert 
            severity="error"
            sx={{ 
              borderRadius: 2,
              '& .MuiAlert-message': { fontWeight: 500 }
            }}
          >
            <Typography variant="subtitle2" gutterBottom>
              Failed to load container status
            </Typography>
            <Typography variant="body2">
              {error?.message || 'Please try refreshing the data'}
            </Typography>
          </Alert>
        )}

        {unknownContainers && unknownContainers.length === 0 && (
          <Alert 
            severity="success"
            sx={{ 
              borderRadius: 2,
              '& .MuiAlert-message': { fontWeight: 500 }
            }}
          >
            <Typography variant="subtitle2">
              ✅ All containers are properly registered
            </Typography>
            <Typography variant="body2">
              No missing tara weights detected
            </Typography>
          </Alert>
        )}

        {unknownContainers && unknownContainers.length > 0 && (
          <>
            <Alert 
              severity="warning" 
              sx={{ 
                mb: 2,
                borderRadius: 2,
                '& .MuiAlert-message': { fontWeight: 500 }
              }}
            >
              <Typography variant="subtitle2" gutterBottom>
                ⚠️ {unknownContainers.length} Container{unknownContainers.length > 1 ? 's' : ''} Need Attention
              </Typography>
              <Typography variant="body2">
                These containers require tara weight registration before they can be used
              </Typography>
            </Alert>
            
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
              {unknownContainers.map((containerId) => (
                <Chip
                  key={containerId}
                  label={containerId}
                  color="warning"
                  variant="outlined"
                  size="small"
                  sx={{ 
                    fontFamily: 'monospace',
                    fontWeight: 500,
                  }}
                />
              ))}
            </Box>

            <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
              <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 500 }}>
                💡 To register these containers, use the "Batch Container Upload" feature above
              </Typography>
            </Box>
          </>
        )}
      </CardContent>
    </Card>
  );
};