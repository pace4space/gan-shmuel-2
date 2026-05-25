import React, { useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Snackbar,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TablePagination,
  TableRow,
  TextField,
  Typography,
} from '@mui/material';
import { CheckCircle } from '@mui/icons-material';
import { useCandidates, useApproveCandidate } from '@/hooks';
import type { CandidateFilters } from '@/types';

const STATUS_COLORS: Record<string, 'default' | 'warning' | 'success' | 'error'> = {
  pending: 'warning',
  approved: 'success',
  rejected: 'error',
};

const CandidateList: React.FC = () => {
  const [filters, setFilters] = useState<CandidateFilters>({ limit: 10, offset: 0 });
  const [productInput, setProductInput] = useState('');
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' }>({
    open: false, message: '', severity: 'success',
  });

  const { data, isLoading, isError } = useCandidates(filters);
  const { mutate: approve, isPending: approving } = useApproveCandidate();

  const handleStatusChange = (value: string) => {
    setFilters(prev => ({
      ...prev,
      status: value === 'all' ? undefined : value as CandidateFilters['status'],
      offset: 0,
    }));
  };

  const handleProductSearch = () => {
    setFilters(prev => ({ ...prev, product: productInput.trim() || undefined, offset: 0 }));
  };

  const handleApprove = (candidateId: string, companyName: string) => {
    approve(candidateId, {
      onSuccess: (data) => {
        setSnackbar({
          open: true,
          message: `${companyName} approved! Provider ID: ${data.provider_id}`,
          severity: 'success',
        });
      },
      onError: (err: any) => {
        const detail = err?.response?.data?.detail || err?.response?.data?.error || 'Approval failed.';
        setSnackbar({ open: true, message: String(detail), severity: 'error' });
      },
    });
  };

  const page = Math.floor((filters.offset ?? 0) / (filters.limit ?? 10));
  const rowsPerPage = filters.limit ?? 10;
  const total = data?.pagination.total ?? 0;

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" gutterBottom>Candidate Management</Typography>

      {/* Filters */}
      <Box sx={{ display: 'flex', gap: 2, mb: 3, flexWrap: 'wrap', alignItems: 'flex-end' }}>
        <FormControl size="small" sx={{ minWidth: 160 }}>
          <InputLabel id="status-filter-label">Status</InputLabel>
          <Select
            labelId="status-filter-label"
            id="status-filter-select"
            value={filters.status ?? 'all'}
            label="Status"
            onChange={e => handleStatusChange(e.target.value)}
          >
            <MenuItem value="all">All</MenuItem>
            <MenuItem value="pending">Pending</MenuItem>
            <MenuItem value="approved">Approved</MenuItem>
            <MenuItem value="rejected">Rejected</MenuItem>
          </Select>
        </FormControl>
        <TextField
          label="Product"
          size="small"
          value={productInput}
          onChange={e => setProductInput(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter') handleProductSearch(); }}
          placeholder="Filter by product"
        />
        <Button variant="outlined" size="small" onClick={handleProductSearch}>Search</Button>
        {(filters.status || filters.product) && (
          <Button size="small" onClick={() => { setFilters({ limit: 10, offset: 0 }); setProductInput(''); }}>
            Clear filters
          </Button>
        )}
      </Box>

      {isLoading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
          <CircularProgress />
        </Box>
      )}

      {isError && (
        <Alert severity="error">Failed to load candidates. Is the provider-registration service running?</Alert>
      )}

      {!isLoading && !isError && (
        <>
          <TableContainer>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Company</TableCell>
                  <TableCell>Email</TableCell>
                  <TableCell>Location</TableCell>
                  <TableCell>Products</TableCell>
                  <TableCell align="center">Trucks</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Registered</TableCell>
                  <TableCell align="center">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {data?.candidates.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={8} align="center">
                      <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
                        No candidates found.
                      </Typography>
                    </TableCell>
                  </TableRow>
                ) : (
                  data?.candidates.map(c => (
                    <TableRow key={c.candidate_id} hover>
                      <TableCell sx={{ fontWeight: 500 }}>{c.company_name}</TableCell>
                      <TableCell>{c.contact_email}</TableCell>
                      <TableCell>{c.location}</TableCell>
                      <TableCell>
                        <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                          {c.products.map(p => (
                            <Chip key={p} label={p} size="small" variant="outlined" />
                          ))}
                        </Box>
                      </TableCell>
                      <TableCell align="center">{c.truck_count}</TableCell>
                      <TableCell>
                        <Chip
                          label={c.status}
                          size="small"
                          color={STATUS_COLORS[c.status] ?? 'default'}
                        />
                      </TableCell>
                      <TableCell>
                        {new Date(c.created_at).toLocaleDateString()}
                      </TableCell>
                      <TableCell align="center">
                        {c.status === 'pending' && (
                          <Button
                            size="small"
                            variant="contained"
                            color="success"
                            startIcon={approving ? <CircularProgress size={12} /> : <CheckCircle />}
                            disabled={approving}
                            onClick={() => handleApprove(c.candidate_id, c.company_name)}
                          >
                            Approve
                          </Button>
                        )}
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </TableContainer>
          <TablePagination
            component="div"
            count={total}
            page={page}
            rowsPerPage={rowsPerPage}
            rowsPerPageOptions={[5, 10, 25]}
            onPageChange={(_, newPage) =>
              setFilters(prev => ({ ...prev, offset: newPage * rowsPerPage }))
            }
            onRowsPerPageChange={e =>
              setFilters(prev => ({ ...prev, limit: parseInt(e.target.value, 10), offset: 0 }))
            }
          />
        </>
      )}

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

export default CandidateList;
