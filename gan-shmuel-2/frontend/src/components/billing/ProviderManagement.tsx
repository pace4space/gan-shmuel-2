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
} from '@mui/material';
import { Business, Add, Edit } from '@mui/icons-material';
import { useCreateProvider, useUpdateProvider } from '@/hooks';
import { ProviderRequest } from '@/types';

export const ProviderManagement: React.FC = () => {
  const [newProvider, setNewProvider] = useState<ProviderRequest>({
    name: '',
    contact_info: '',
  });
  
  const [updateData, setUpdateData] = useState({
    id: '',
    name: '',
    contact_info: '',
  });

  const createMutation = useCreateProvider();
  const updateMutation = useUpdateProvider();

  const handleCreateProvider = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const result = await createMutation.mutateAsync(newProvider);
      setNewProvider({ name: '', contact_info: '' });
      console.log('Provider created:', result);
    } catch (error) {
      console.error('Error creating provider:', error);
    }
  };

  const handleUpdateProvider = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!updateData.id) return;
    
    try {
      await updateMutation.mutateAsync({
        id: Number(updateData.id),
        data: {
          name: updateData.name,
          contact_info: updateData.contact_info,
        },
      });
      setUpdateData({ id: '', name: '', contact_info: '' });
    } catch (error) {
      console.error('Error updating provider:', error);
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
              bgcolor: 'rgba(21, 101, 192, 0.1)',
              color: 'primary.main',
            }}
          >
            <Business />
          </Box>
          <Box>
            <Typography variant="h6" sx={{ fontWeight: 600 }}>
              Provider Management
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Create and manage agricultural providers
            </Typography>
          </Box>
        </Box>

        {/* Create Provider Section */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Create New Provider
          </Typography>
          <form onSubmit={handleCreateProvider}>
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Provider Name"
                  value={newProvider.name}
                  onChange={(e) => setNewProvider({ ...newProvider, name: e.target.value })}
                  required
                  placeholder="e.g., Apple Farms Inc"
                  helperText="Enter the official business name"
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Contact Information"
                  value={newProvider.contact_info}
                  onChange={(e) => setNewProvider({ ...newProvider, contact_info: e.target.value })}
                  placeholder="email@example.com or phone number"
                  helperText="Primary contact details for billing and communication"
                  multiline
                  rows={2}
                />
              </Grid>

              {createMutation.isError && (
                <Grid item xs={12}>
                  <Alert 
                    severity="error"
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2" gutterBottom>
                      Failed to create provider
                    </Typography>
                    <Typography variant="body2">
                      {createMutation.error?.message || 'Please check your input and try again'}
                    </Typography>
                  </Alert>
                </Grid>
              )}

              {createMutation.isSuccess && (
                <Grid item xs={12}>
                  <Alert 
                    severity="success"
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2">
                      ✅ Provider created successfully!
                    </Typography>
                  </Alert>
                </Grid>
              )}

              <Grid item xs={12}>
                <Button
                  type="submit"
                  variant="contained"
                  disabled={createMutation.isPending || !newProvider.name}
                  startIcon={createMutation.isPending ? <CircularProgress size={20} color="inherit" /> : <Add />}
                  fullWidth
                  sx={{
                    py: 1.25,
                    fontWeight: 600,
                    textTransform: 'none',
                  }}
                >
                  {createMutation.isPending ? 'Creating Provider...' : 'Create Provider'}
                </Button>
              </Grid>
            </Grid>
          </form>
        </Box>

        <Divider sx={{ my: 3 }} />

        {/* Update Provider Section */}
        <Box>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Update Existing Provider
          </Typography>
          <form onSubmit={handleUpdateProvider}>
            <Grid container spacing={2}>
              <Grid item xs={12} md={4}>
                <TextField
                  fullWidth
                  label="Provider ID"
                  value={updateData.id}
                  onChange={(e) => setUpdateData({ ...updateData, id: e.target.value })}
                  placeholder="10001"
                  helperText="Numeric provider ID"
                  sx={{
                    '& .MuiInputBase-input': {
                      fontFamily: 'monospace',
                    },
                  }}
                />
              </Grid>
              <Grid item xs={12} md={8}>
                <TextField
                  fullWidth
                  label="New Provider Name"
                  value={updateData.name}
                  onChange={(e) => setUpdateData({ ...updateData, name: e.target.value })}
                  placeholder="Updated business name"
                  disabled={!updateData.id}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="New Contact Information"
                  value={updateData.contact_info}
                  onChange={(e) => setUpdateData({ ...updateData, contact_info: e.target.value })}
                  placeholder="Updated contact details"
                  disabled={!updateData.id}
                  multiline
                  rows={2}
                />
              </Grid>

              {updateMutation.isError && (
                <Grid item xs={12}>
                  <Alert 
                    severity="error"
                    sx={{ borderRadius: 2 }}
                  >
                    <Typography variant="subtitle2" gutterBottom>
                      Failed to update provider
                    </Typography>
                    <Typography variant="body2">
                      {updateMutation.error?.message || 'Provider ID may not exist'}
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
                      ✅ Provider updated successfully!
                    </Typography>
                  </Alert>
                </Grid>
              )}

              <Grid item xs={12}>
                <Button
                  type="submit"
                  variant="outlined"
                  color="primary"
                  disabled={updateMutation.isPending || !updateData.id || !updateData.name}
                  startIcon={updateMutation.isPending ? <CircularProgress size={20} /> : <Edit />}
                  fullWidth
                  sx={{
                    py: 1.25,
                    fontWeight: 600,
                    textTransform: 'none',
                  }}
                >
                  {updateMutation.isPending ? 'Updating Provider...' : 'Update Provider'}
                </Button>
              </Grid>
            </Grid>
          </form>
        </Box>
      </CardContent>
    </Card>
  );
};