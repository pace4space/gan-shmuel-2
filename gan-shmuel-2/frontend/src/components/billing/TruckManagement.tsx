import React, { useState } from 'react';
import {
  Card,
  CardContent,
  TextField,
  Button,
  Grid,
  Alert,
  CircularProgress,
  Typography,
  Box,
  Divider,
  Paper,
} from '@mui/material';
import { LocalShipping, Add, Search, Info } from '@mui/icons-material';
import { useRegisterTruck, useUpdateTruck, useTruckDetails } from '@/hooks';
import { TruckRequest } from '@/types';

export const TruckManagement: React.FC = () => {
  const [newTruck, setNewTruck] = useState<TruckRequest>({
    id: '',
    provider_id: 0,
  });
  
  const [updateData, setUpdateData] = useState<TruckRequest>({
    id: '',
    provider_id: 0,
  });

  const [searchTruckId, setSearchTruckId] = useState('');

  const registerMutation = useRegisterTruck();
  const updateMutation = useUpdateTruck();
  const { data: truckDetails, isLoading: detailsLoading, refetch: refetchDetails } = useTruckDetails(searchTruckId);

  const handleRegisterTruck = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await registerMutation.mutateAsync(newTruck);
      setNewTruck({ id: '', provider_id: 0 });
    } catch (error) {
      console.error('Error registering truck:', error);
    }
  };

  const handleUpdateTruck = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!updateData.id) return;
    
    try {
      await updateMutation.mutateAsync({
        id: updateData.id,
        data: updateData,
      });
      setUpdateData({ id: '', provider_id: 0 });
    } catch (error) {
      console.error('Error updating truck:', error);
    }
  };

  const handleSearchTruck = () => {
    if (searchTruckId) {
      refetchDetails();
    }
  };

  return (
    <Card sx={{ height: 'fit-content' }}>
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 3 }}>
          <Box
            sx={{
              p: 1,
              borderRadius: 2,
              bgcolor: 'rgba(239, 108, 0, 0.1)',
              color: 'secondary.main',
            }}
          >
            <LocalShipping />
          </Box>
          <Box>
            <Typography variant="h6" sx={{ fontWeight: 600 }}>
              Truck Management
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Register and manage delivery trucks
            </Typography>
          </Box>
        </Box>

        {/* Register Truck Section */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Register New Truck
          </Typography>
          <form onSubmit={handleRegisterTruck}>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Truck License Plate"
                  value={newTruck.id}
                  onChange={(e) => setNewTruck({ ...newTruck, id: e.target.value.toUpperCase() })}
                  required
                  placeholder="ABC-123"
                  helperText="Enter the truck's license plate number"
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
                  type="number"
                  label="Provider ID"
                  value={newTruck.provider_id || ''}
                  onChange={(e) => setNewTruck({ ...newTruck, provider_id: Number(e.target.value) })}
                  required
                  placeholder="10001"
                  helperText="ID of the owning provider"
                  sx={{
                    '& .MuiInputBase-input': {
                      fontFamily: 'monospace',
                    },
                  }}
                />
              </Grid>

              {registerMutation.isError && (
                <Grid item xs={12}>
                  <Alert 
                    severity="error"
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2" gutterBottom>
                      Failed to register truck
                    </Typography>
                    <Typography variant="body2">
                      {registerMutation.error?.message || 'Please check provider ID exists'}
                    </Typography>
                  </Alert>
                </Grid>
              )}

              {registerMutation.isSuccess && (
                <Grid item xs={12}>
                  <Alert 
                    severity="success"
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2">
                      ✅ Truck registered successfully!
                    </Typography>
                  </Alert>
                </Grid>
              )}

              <Grid item xs={12}>
                <Button
                  type="submit"
                  variant="contained"
                  color="secondary"
                  disabled={registerMutation.isPending || !newTruck.id || !newTruck.provider_id}
                  startIcon={registerMutation.isPending ? <CircularProgress size={20} color="inherit" /> : <Add />}
                  fullWidth
                  sx={{
                    py: 1.25,
                    fontWeight: 600,
                    textTransform: 'none',
                  }}
                >
                  {registerMutation.isPending ? 'Registering Truck...' : 'Register Truck'}
                </Button>
              </Grid>
            </Grid>
          </form>
        </Box>

        <Divider sx={{ my: 3 }} />

        {/* Update Truck Section */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Update Truck Registration
          </Typography>
          <form onSubmit={handleUpdateTruck}>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Truck License Plate"
                  value={updateData.id}
                  onChange={(e) => setUpdateData({ ...updateData, id: e.target.value.toUpperCase() })}
                  placeholder="ABC-123"
                  helperText="License plate of truck to update"
                  sx={{
                    '& .MuiInputBase-input': {
                      fontFamily: 'monospace',
                    },
                  }}
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  type="number"
                  label="New Provider ID"
                  value={updateData.provider_id || ''}
                  onChange={(e) => setUpdateData({ ...updateData, provider_id: Number(e.target.value) })}
                  placeholder="10002"
                  disabled={!updateData.id}
                  helperText="New provider ID to assign"
                  sx={{
                    '& .MuiInputBase-input': {
                      fontFamily: 'monospace',
                    },
                  }}
                />
              </Grid>

              {updateMutation.isError && (
                <Grid item xs={12}>
                  <Alert 
                    severity="error"
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2" gutterBottom>
                      Failed to update truck
                    </Typography>
                    <Typography variant="body2">
                      {updateMutation.error?.message || 'Truck or provider may not exist'}
                    </Typography>
                  </Alert>
                </Grid>
              )}

              {updateMutation.isSuccess && (
                <Grid item xs={12}>
                  <Alert 
                    severity="success"
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2">
                      ✅ Truck updated successfully!
                    </Typography>
                  </Alert>
                </Grid>
              )}

              <Grid item xs={12}>
                <Button
                  type="submit"
                  variant="outlined"
                  disabled={updateMutation.isPending || !updateData.id || !updateData.provider_id}
                  startIcon={updateMutation.isPending ? <CircularProgress size={20} /> : <LocalShipping />}
                  fullWidth
                  sx={{
                    py: 1.25,
                    fontWeight: 600,
                    textTransform: 'none',
                  }}
                >
                  {updateMutation.isPending ? 'Updating Truck...' : 'Update Truck Registration'}
                </Button>
              </Grid>
            </Grid>
          </form>
        </Box>

        <Divider sx={{ my: 3 }} />

        {/* Search Truck Section */}
        <Box>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Truck Details Lookup
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={8}>
              <TextField
                fullWidth
                label="Search Truck License"
                value={searchTruckId}
                onChange={(e) => setSearchTruckId(e.target.value.toUpperCase())}
                placeholder="ABC-123"
                helperText="Enter license plate to view details"
                sx={{
                  '& .MuiInputBase-input': {
                    fontFamily: 'monospace',
                  },
                }}
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <Button
                variant="contained"
                onClick={handleSearchTruck}
                disabled={!searchTruckId || detailsLoading}
                startIcon={detailsLoading ? <CircularProgress size={20} color="inherit" /> : <Search />}
                fullWidth
                sx={{
                  height: '56px',
                  fontWeight: 600,
                  textTransform: 'none',
                }}
              >
                {detailsLoading ? 'Searching...' : 'Search'}
              </Button>
            </Grid>

            {truckDetails && (
              <Grid item xs={12}>
                <Paper sx={{ p: 2, bgcolor: 'rgba(21, 101, 192, 0.05)', borderRadius: 2 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                    <Info color="primary" />
                    <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                      Truck Details
                    </Typography>
                  </Box>
                  <Typography variant="body2" gutterBottom>
                    <strong>License:</strong> {truckDetails.id}
                  </Typography>
                  <Typography variant="body2" gutterBottom>
                    <strong>Provider ID:</strong> {truckDetails.provider_id}
                  </Typography>
                  {truckDetails.sessions && truckDetails.sessions.length > 0 && (
                    <Typography variant="body2">
                      <strong>Recent Sessions:</strong> {truckDetails.sessions.length} session(s)
                    </Typography>
                  )}
                </Paper>
              </Grid>
            )}
          </Grid>
        </Box>
      </CardContent>
    </Card>
  );
};