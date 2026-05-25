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
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
} from '@mui/material';
import { Receipt, Calculate, Today, FileDownload } from '@mui/icons-material';
import { useGenerateBill } from '@/hooks';
import { formatDateForAPI, getStartOfMonth, getEndOfDay, convertAgorotToShekels } from '@/utils';
import { Bill } from '@/types';

export const BillGeneration: React.FC = () => {
  const [providerId, setProviderId] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [generatedBill, setGeneratedBill] = useState<Bill | null>(null);
  const [showProviderError, setShowProviderError] = useState(false);

  const generateBillMutation = useGenerateBill();

  const handleGenerateMonthlyBills = async () => {
    // For monthly bills, we need a provider ID - let's require it
    if (!providerId) {
      setShowProviderError(true);
      setTimeout(() => setShowProviderError(false), 3000);
      return;
    }

    const monthStart = getStartOfMonth();
    const today = getEndOfDay();
    
    try {
      const result = await generateBillMutation.mutateAsync({
        providerId: Number(providerId),
        params: {
          from: formatDateForAPI(monthStart),
          to: formatDateForAPI(today),
        },
      });
      setGeneratedBill(result);
    } catch (error) {
      console.error('Error generating monthly bill:', error);
    }
  };

  const handleGenerateCustomBill = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!providerId || !startDate || !endDate) return;

    try {
      const result = await generateBillMutation.mutateAsync({
        providerId: Number(providerId),
        params: {
          from: formatDateForAPI(new Date(startDate)),
          to: formatDateForAPI(new Date(endDate)),
        },
      });
      setGeneratedBill(result);
    } catch (error) {
      console.error('Error generating custom bill:', error);
    }
  };

  const handleExportBill = () => {
    if (!generatedBill) return;

    const csvContent = [
      'Gan Shmuel - Provider Bill',
      `Provider: ${generatedBill.name} (ID: ${generatedBill.id})`,
      `Generated: ${new Date().toLocaleString()}`,
      '',
      'Product,Amount (kg),Rate (agorot),Payment (agorot),Payment (shekels)',
      ...generatedBill.products.map(p => 
        `${p.product},${p.amount},${p.rate},${p.pay},${convertAgorotToShekels(p.pay).toFixed(2)}`
      ),
      '',
      `Total Amount: ${generatedBill.total} agorot (${convertAgorotToShekels(generatedBill.total).toFixed(2)} shekels)`
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `bill-${generatedBill.id}-${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <Card sx={{ height: 'fit-content' }}>
      <CardContent sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 3 }}>
          <Box
            sx={{
              p: 1,
              borderRadius: 2,
              bgcolor: 'rgba(237, 108, 2, 0.1)',
              color: 'warning.main',
            }}
          >
            <Receipt />
          </Box>
          <Box>
            <Typography variant="h6" sx={{ fontWeight: 600 }}>
              Bill Generation
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Generate provider billing statements
            </Typography>
          </Box>
        </Box>

        {/* Provider Selection */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Provider Selection
          </Typography>
          <TextField
            fullWidth
            type="number"
            label="Provider ID"
            value={providerId}
            onChange={(e) => {
              setProviderId(e.target.value);
              setShowProviderError(false);
            }}
            required
            placeholder="10001"
            helperText="Enter the provider ID for bill generation (used for both monthly and custom bills)"
            error={showProviderError}
            sx={{
              '& .MuiInputBase-input': {
                fontFamily: 'monospace',
              },
            }}
          />
          {showProviderError && (
            <Alert severity="warning" sx={{ mt: 2, borderRadius: 2 }}>
              <Typography variant="body2">
                Please enter a Provider ID before generating bills
              </Typography>
            </Alert>
          )}
        </Box>

        <Divider sx={{ my: 3 }} />

        {/* Monthly Bills Section */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Monthly Bill (Current Month)
          </Typography>
          <Box sx={{ p: 2, bgcolor: 'rgba(21, 101, 192, 0.05)', borderRadius: 1, mb: 2 }}>
            <Typography variant="body2" color="text.secondary">
              Generate bill for the selected provider from start of current month to today
            </Typography>
          </Box>
          <Button
            variant="contained"
            onClick={handleGenerateMonthlyBills}
            disabled={generateBillMutation.isPending || !providerId}
            startIcon={generateBillMutation.isPending ? <CircularProgress size={20} color="inherit" /> : <Today />}
            fullWidth
            sx={{
              py: 1.25,
              fontWeight: 600,
              textTransform: 'none',
            }}
          >
            {generateBillMutation.isPending ? 'Generating...' : 'Generate Monthly Bill'}
          </Button>
        </Box>

        <Divider sx={{ my: 3 }} />

        {/* Custom Bill Generation */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Custom Date Range Bill
          </Typography>
          <form onSubmit={handleGenerateCustomBill}>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Start Date"
                  type="datetime-local"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  required
                  InputLabelProps={{ shrink: true }}
                  helperText="Bill period start"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="End Date"
                  type="datetime-local"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  required
                  InputLabelProps={{ shrink: true }}
                  helperText="Bill period end"
                />
              </Grid>

              <Grid item xs={12}>
                <Button
                  type="submit"
                  variant="outlined"
                  disabled={generateBillMutation.isPending || !providerId || !startDate || !endDate}
                  startIcon={generateBillMutation.isPending ? <CircularProgress size={20} /> : <Calculate />}
                  fullWidth
                  sx={{
                    py: 1.25,
                    fontWeight: 600,
                    textTransform: 'none',
                  }}
                >
                  {generateBillMutation.isPending ? 'Generating Bill...' : 'Generate Custom Bill'}
                </Button>
              </Grid>
            </Grid>
          </form>
        </Box>

        {/* Error Handling */}
        {generateBillMutation.isError && (
          <Alert 
            severity="error" 
            sx={{ 
              mb: 3,
              borderRadius: 2,
              '& .MuiAlert-message': { fontWeight: 500 }
            }}
          >
            <Typography variant="subtitle2" gutterBottom>
              Failed to generate bill
            </Typography>
            <Typography variant="body2">
              {generateBillMutation.error?.message || 'Provider may not exist or have no transactions'}
            </Typography>
          </Alert>
        )}

        {/* Generated Bill Display */}
        {generatedBill && (
          <Box>
            <Divider sx={{ my: 3 }} />
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                Generated Bill
              </Typography>
              <Button
                onClick={handleExportBill}
                startIcon={<FileDownload />}
                size="small"
                sx={{ textTransform: 'none' }}
              >
                Export CSV
              </Button>
            </Box>

            <Paper sx={{ p: 3, borderRadius: 2, bgcolor: 'rgba(46, 125, 50, 0.02)' }}>
              <Box sx={{ mb: 3 }}>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                  {generatedBill.name}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Provider ID: {generatedBill.id}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Generated: {new Date().toLocaleString()}
                </Typography>
              </Box>

              {generatedBill.products.length > 0 && (
                <TableContainer component={Paper} sx={{ mb: 3, borderRadius: 1 }}>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Product</TableCell>
                        <TableCell align="right">Amount (kg)</TableCell>
                        <TableCell align="right">Rate (agorot)</TableCell>
                        <TableCell align="right">Payment (₪)</TableCell>
                        <TableCell align="right">Payment (agorot)</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {generatedBill.products.map((product, index) => (
                        <TableRow key={index}>
                          <TableCell>
                            <Typography variant="body2" sx={{ fontWeight: 500 }}>
                              {product.product}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                              {product.amount.toLocaleString()}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                              {product.rate.toLocaleString()}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2" sx={{ fontFamily: 'monospace', fontWeight: 600, color: 'primary.main' }}>
                              ₪{convertAgorotToShekels(product.pay).toFixed(2)}
                            </Typography>
                          </TableCell>
                          <TableCell align="right">
                            <Typography variant="body2" sx={{ fontFamily: 'monospace', color: 'text.secondary', fontSize: '0.75rem' }}>
                              {product.pay.toLocaleString()}
                            </Typography>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}

              <Box sx={{ 
                p: 3,
                bgcolor: 'rgba(46, 125, 50, 0.1)',
                borderRadius: 1,
                border: '2px solid rgba(46, 125, 50, 0.2)',
              }}>
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 1, textAlign: 'center' }}>
                  Total Amount
                </Typography>
                <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 2 }}>
                  <Typography variant="h4" sx={{ fontWeight: 700, fontFamily: 'monospace', color: 'success.main' }}>
                    ₪{convertAgorotToShekels(generatedBill.total).toFixed(2)}
                  </Typography>
                  <Typography variant="body1" sx={{ fontFamily: 'monospace', color: 'text.secondary' }}>
                    ({generatedBill.total.toLocaleString()} agorot)
                  </Typography>
                </Box>
              </Box>

              <Box sx={{ mt: 2 }}>
                <Chip 
                  label="Bill Generated Successfully"
                  color="success"
                  icon={<Receipt />}
                  sx={{ fontWeight: 500 }}
                />
              </Box>
            </Paper>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};