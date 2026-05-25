import React, { useState } from 'react';
import {
  Card,
  CardContent,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Button,
  FormControlLabel,
  Checkbox,
  Grid,
  Alert,
  CircularProgress,
  Typography,
  Box,
} from '@mui/material';
import { Scale } from '@mui/icons-material';
import { useRecordWeight } from '@/hooks';
import { WeightRequest, Direction, WeightUnit } from '@/types';

export const WeightForm: React.FC = () => {
  const [formData, setFormData] = useState<WeightRequest>({
    direction: 'in',
    truck: '',
    containers: '',
    weight: 0,
    unit: 'kg',
    force: false,
    produce: '',
  });

  const recordWeightMutation = useRecordWeight();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await recordWeightMutation.mutateAsync(formData);
      setFormData({
        ...formData,
        weight: 0,
        containers: '',
        force: false,
      });
    } catch (error) {
      console.error('Error recording weight:', error);
    }
  };

  const handleInputChange = (field: keyof WeightRequest, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const getDirectionHelperText = (direction: Direction) => {
    switch (direction) {
      case 'in':
        return 'Truck arriving - record gross weight';
      case 'out':
        return 'Truck departing - record net weight';
      case 'none':
        return 'Containers only - no truck involved';
      default:
        return '';
    }
  };

  return (
    <Card sx={{ height: 'fit-content' }}>
      <CardContent sx={{ p: 3 }}>
        <form onSubmit={handleSubmit}>
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <FormControl fullWidth>
                <InputLabel>Operation Direction</InputLabel>
                <Select
                  value={formData.direction}
                  onChange={(e) => handleInputChange('direction', e.target.value as Direction)}
                  label="Operation Direction"
                >
                  <MenuItem value="in">🚛 IN - Truck Arrival (Gross Weight)</MenuItem>
                  <MenuItem value="out">🚛 OUT - Truck Departure (Tare Weight)</MenuItem>
                  <MenuItem value="none">📦 NONE - Containers Only</MenuItem>
                </Select>
                <Typography variant="caption" color="text.secondary" sx={{ mt: 1, ml: 1 }}>
                  {getDirectionHelperText(formData.direction)}
                </Typography>
              </FormControl>
            </Grid>

            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Truck License Plate"
                value={formData.truck}
                onChange={(e) => handleInputChange('truck', e.target.value.toUpperCase())}
                placeholder="ABC-123"
                helperText={formData.direction === 'none' ? 'Not required for container-only operations' : 'Enter the truck license plate number'}
                disabled={formData.direction === 'none'}
                sx={{
                  '& .MuiInputBase-input': {
                    fontFamily: 'monospace',
                    fontSize: '1rem',
                  },
                }}
              />
            </Grid>

            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Produce Type"
                value={formData.produce}
                onChange={(e) => handleInputChange('produce', e.target.value)}
                placeholder="e.g., Apples, Oranges, Valencia"
                helperText="Type of agricultural product being weighed"
              />
            </Grid>

            <Grid item xs={12} md={8}>
              <TextField
                fullWidth
                label="Container IDs"
                value={formData.containers}
                onChange={(e) => handleInputChange('containers', e.target.value)}
                placeholder="C-001, C-002, C-003"
                helperText="Enter container IDs separated by commas"
                sx={{
                  '& .MuiInputBase-input': {
                    fontFamily: 'monospace',
                  },
                }}
              />
            </Grid>

            <Grid item xs={12} md={4}>
              <FormControl fullWidth>
                <InputLabel>Weight Unit</InputLabel>
                <Select
                  value={formData.unit}
                  onChange={(e) => handleInputChange('unit', e.target.value as WeightUnit)}
                  label="Weight Unit"
                >
                  <MenuItem value="kg">⚖️ Kilograms (kg)</MenuItem>
                  <MenuItem value="lbs">⚖️ Pounds (lbs)</MenuItem>
                </Select>
              </FormControl>
            </Grid>

            <Grid item xs={12}>
              <TextField
                fullWidth
                type="number"
                label="Weight Measurement"
                value={formData.weight || ''}
                onChange={(e) => handleInputChange('weight', Number(e.target.value))}
                required
                inputProps={{ min: 1, step: 0.1 }}
                placeholder="Enter the measured weight"
                helperText="Enter the weight as displayed on the scale"
                sx={{
                  '& .MuiInputBase-input': {
                    fontSize: '1.25rem',
                    fontWeight: 600,
                    textAlign: 'center',
                    color: 'primary.main',
                  },
                }}
              />
            </Grid>

            <Grid item xs={12}>
              <FormControlLabel
                control={
                  <Checkbox
                    checked={formData.force || false}
                    onChange={(e) => handleInputChange('force', e.target.checked)}
                    color="warning"
                  />
                }
                label={
                  <Box>
                    <Typography variant="body2" sx={{ fontWeight: 500 }}>
                      Force overwrite existing weighing
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      ⚠️ Use only when correcting measurement errors
                    </Typography>
                  </Box>
                }
              />
            </Grid>

            {recordWeightMutation.isError && (
              <Grid item xs={12}>
                <Alert 
                  severity="error" 
                  sx={{ 
                    borderRadius: 2,
                    '& .MuiAlert-message': { fontWeight: 500 }
                  }}
                >
                  <Typography variant="subtitle2" gutterBottom>
                    Failed to record weight measurement
                  </Typography>
                  <Typography variant="body2">
                    {recordWeightMutation.error?.message || 'Please check your input and try again'}
                  </Typography>
                </Alert>
              </Grid>
            )}

            {recordWeightMutation.isSuccess && (
              <Grid item xs={12}>
                <Alert 
                  severity="success"
                  sx={{ 
                    borderRadius: 2,
                    '& .MuiAlert-message': { fontWeight: 500 }
                  }}
                >
                  <Typography variant="subtitle2">
                    ✅ Weight measurement recorded successfully!
                  </Typography>
                </Alert>
              </Grid>
            )}

            <Grid item xs={12}>
              <Button
                type="submit"
                variant="contained"
                color="primary"
                size="large"
                disabled={recordWeightMutation.isPending || !formData.weight}
                startIcon={recordWeightMutation.isPending ? <CircularProgress size={20} color="inherit" /> : <Scale />}
                fullWidth
                sx={{
                  py: 1.5,
                  fontSize: '1rem',
                  fontWeight: 600,
                  borderRadius: 2,
                  textTransform: 'none',
                  boxShadow: recordWeightMutation.isPending ? 'none' : undefined,
                }}
              >
                {recordWeightMutation.isPending ? 'Recording Weight...' : 'Record Weight Measurement'}
              </Button>
            </Grid>
          </Grid>
        </form>
      </CardContent>
    </Card>
  );
};