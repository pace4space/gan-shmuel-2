import React, { useState } from 'react';
import {
  Box,
  Button,
  Chip,
  CircularProgress,
  Grid,
  InputAdornment,
  Paper,
  Snackbar,
  TextField,
  Typography,
  Alert,
} from '@mui/material';
import { Business, Email, Phone, LocationOn, LocalShipping, Scale, Add } from '@mui/icons-material';
import { useRegisterCandidate } from '@/hooks';
import type { CandidateCreate } from '@/types';

const INITIAL_FORM: CandidateCreate = {
  company_name: '',
  contact_email: '',
  phone: '',
  products: [],
  truck_count: 1,
  capacity_tons_per_day: 10,
  location: '',
  description: '',
};

const CandidateRegistrationForm: React.FC = () => {
  const [form, setForm] = useState<CandidateCreate>(INITIAL_FORM);
  const [productInput, setProductInput] = useState('');
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' }>({
    open: false, message: '', severity: 'success',
  });

  const { mutate: register, isPending } = useRegisterCandidate();

  const handleChange = (field: keyof CandidateCreate) => (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = field === 'truck_count' || field === 'capacity_tons_per_day'
      ? Number(e.target.value)
      : e.target.value;
    setForm(prev => ({ ...prev, [field]: value }));
  };

  const addProduct = () => {
    const trimmed = productInput.trim().toLowerCase();
    if (trimmed && !form.products.includes(trimmed)) {
      setForm(prev => ({ ...prev, products: [...prev.products, trimmed] }));
    }
    setProductInput('');
  };

  const removeProduct = (product: string) => {
    setForm(prev => ({ ...prev, products: prev.products.filter(p => p !== product) }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (form.products.length === 0) {
      setSnackbar({ open: true, message: 'Add at least one product.', severity: 'error' });
      return;
    }
    register(form, {
      onSuccess: (data) => {
        setSnackbar({
          open: true,
          message: `Candidate registered! ID: ${data.candidate_id}`,
          severity: 'success',
        });
        setForm(INITIAL_FORM);
        setProductInput('');
      },
      onError: (err: any) => {
        const detail = err?.response?.data?.detail || err?.response?.data?.error || 'Registration failed.';
        setSnackbar({ open: true, message: String(detail), severity: 'error' });
      },
    });
  };

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" gutterBottom>Register New Supplier Candidate</Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        Submit your company details to become a registered fruit supplier.
      </Typography>

      <Box component="form" onSubmit={handleSubmit}>
        <Grid container spacing={2}>
          <Grid item xs={12} sm={6}>
            <TextField
              label="Company Name"
              value={form.company_name}
              onChange={handleChange('company_name')}
              required
              fullWidth
              inputProps={{ maxLength: 100 }}
              InputProps={{ startAdornment: <InputAdornment position="start"><Business fontSize="small" /></InputAdornment> }}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              label="Contact Email"
              type="email"
              value={form.contact_email}
              onChange={handleChange('contact_email')}
              required
              fullWidth
              inputProps={{ maxLength: 255 }}
              InputProps={{ startAdornment: <InputAdornment position="start"><Email fontSize="small" /></InputAdornment> }}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              label="Phone"
              value={form.phone}
              onChange={handleChange('phone')}
              required
              fullWidth
              inputProps={{ maxLength: 20 }}
              InputProps={{ startAdornment: <InputAdornment position="start"><Phone fontSize="small" /></InputAdornment> }}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              label="Location"
              value={form.location}
              onChange={handleChange('location')}
              required
              fullWidth
              inputProps={{ maxLength: 50 }}
              InputProps={{ startAdornment: <InputAdornment position="start"><LocationOn fontSize="small" /></InputAdornment> }}
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              label="Truck Count"
              type="number"
              value={form.truck_count}
              onChange={handleChange('truck_count')}
              required
              fullWidth
              inputProps={{ min: 1, max: 50 }}
              InputProps={{ startAdornment: <InputAdornment position="start"><LocalShipping fontSize="small" /></InputAdornment> }}
              helperText="1–50 trucks"
            />
          </Grid>
          <Grid item xs={12} sm={6}>
            <TextField
              label="Capacity (tons/day)"
              type="number"
              value={form.capacity_tons_per_day}
              onChange={handleChange('capacity_tons_per_day')}
              required
              fullWidth
              inputProps={{ min: 10, max: 1000 }}
              InputProps={{ startAdornment: <InputAdornment position="start"><Scale fontSize="small" /></InputAdornment> }}
              helperText="10–1000 tons per day"
            />
          </Grid>

          {/* Products chip input */}
          <Grid item xs={12}>
            <Box sx={{ display: 'flex', gap: 1, alignItems: 'flex-start' }}>
              <TextField
                label="Add Product"
                value={productInput}
                onChange={e => setProductInput(e.target.value)}
                onKeyDown={e => { if (e.key === 'Enter') { e.preventDefault(); addProduct(); } }}
                placeholder="e.g. apples"
                size="small"
                sx={{ flex: 1 }}
              />
              <Button variant="outlined" onClick={addProduct} startIcon={<Add />} sx={{ mt: 0.5 }}>
                Add
              </Button>
            </Box>
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mt: 1 }}>
              {form.products.map(p => (
                <Chip key={p} label={p} onDelete={() => removeProduct(p)} size="small" color="primary" variant="outlined" />
              ))}
              {form.products.length === 0 && (
                <Typography variant="caption" color="text.secondary">No products added yet</Typography>
              )}
            </Box>
          </Grid>

          <Grid item xs={12}>
            <TextField
              label="Description (optional)"
              value={form.description}
              onChange={handleChange('description')}
              fullWidth
              multiline
              rows={2}
            />
          </Grid>

          <Grid item xs={12}>
            <Button
              type="submit"
              variant="contained"
              disabled={isPending}
              startIcon={isPending ? <CircularProgress size={16} /> : undefined}
            >
              {isPending ? 'Registering...' : 'Submit Registration'}
            </Button>
          </Grid>
        </Grid>
      </Box>

      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={() => setSnackbar(s => ({ ...s, open: false }))}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert severity={snackbar.severity} variant="filled" onClose={() => setSnackbar(s => ({ ...s, open: false }))}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Paper>
  );
};

export default CandidateRegistrationForm;
