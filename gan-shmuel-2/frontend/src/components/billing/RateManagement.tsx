import React, { useState } from 'react';
import {
  Card,
  CardContent,
  Button,
  Alert,
  CircularProgress,
  Typography,
  Box,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
} from '@mui/material';
import { Receipt, CloudUpload, FileDownload } from '@mui/icons-material';
import { useUploadRates, useRates } from '@/hooks';

export const RateManagement: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [dragOver, setDragOver] = useState(false);
  
  const uploadMutation = useUploadRates();
  const { data: rates, isLoading: ratesLoading, isError: ratesError } = useRates();

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleDrop = (event: React.DragEvent) => {
    event.preventDefault();
    setDragOver(false);
    const file = event.dataTransfer.files[0];
    if (file && (file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' || 
                  file.type === 'application/vnd.ms-excel')) {
      setSelectedFile(file);
    }
  };

  const handleDragOver = (event: React.DragEvent) => {
    event.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = () => {
    setDragOver(false);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    try {
      await uploadMutation.mutateAsync(selectedFile);
      setSelectedFile(null);
      if (document.getElementById('rates-file-input')) {
        (document.getElementById('rates-file-input') as HTMLInputElement).value = '';
      }
    } catch (error) {
      console.error('Error uploading rates:', error);
    }
  };

  const handleDownloadTemplate = () => {
    // Create a sample Excel-like CSV for download
    const csvContent = [
      'Product,Rate,Scope',
      'Apples,150,ALL',
      'Oranges,120,ALL',
      'Valencia,180,10001'
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'rates-template.csv';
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
              bgcolor: 'rgba(46, 125, 50, 0.1)',
              color: 'success.main',
            }}
          >
            <Receipt />
          </Box>
          <Box>
            <Typography variant="h6" sx={{ fontWeight: 600 }}>
              Rate Management
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Upload and manage pricing rates for products
            </Typography>
          </Box>
        </Box>

        {/* Upload Section */}
        <Box sx={{ mb: 4 }}>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Upload Rates File
          </Typography>
          
          <Box 
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            sx={{
              border: dragOver ? '2px dashed #2e7d32' : '2px dashed #e0e0e0',
              borderRadius: 2,
              p: 3,
              textAlign: 'center',
              bgcolor: dragOver ? 'rgba(46, 125, 50, 0.05)' : 'transparent',
              cursor: 'pointer',
              transition: 'all 0.2s ease',
              mb: 2,
              '&:hover': {
                bgcolor: 'rgba(46, 125, 50, 0.02)',
                borderColor: '#2e7d32',
              },
            }}
            onClick={() => document.getElementById('rates-file-input')?.click()}
          >
            <CloudUpload 
              sx={{ 
                fontSize: 48, 
                color: dragOver ? 'success.main' : 'text.secondary',
                mb: 1,
              }} 
            />
            <Typography variant="body1" gutterBottom sx={{ fontWeight: 500 }}>
              {dragOver ? 'Drop Excel file here' : 'Drop Excel file here or click to browse'}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Supports .xlsx and .xls formats
            </Typography>
          </Box>

          <input
            id="rates-file-input"
            type="file"
            onChange={handleFileSelect}
            accept=".xlsx,.xls"
            aria-label="Rates Excel file"
            style={{ display: 'none' }}
          />

          <Box sx={{ mb: 2 }}>
            <Typography variant="body2" sx={{ fontWeight: 500, mb: 1 }}>
              Expected Excel Format:
            </Typography>
            <Box sx={{ bgcolor: 'grey.50', p: 2, borderRadius: 1, mb: 2 }}>
              <Typography variant="caption" display="block" sx={{ fontFamily: 'monospace', mb: 1 }}>
                📊 <strong>Columns:</strong> Product | Rate (agorot) | Scope
              </Typography>
              <Typography variant="caption" display="block" sx={{ fontFamily: 'monospace', color: 'text.secondary', mb: 0.5 }}>
                Row 1: Apples | 150 | ALL
              </Typography>
              <Typography variant="caption" display="block" sx={{ fontFamily: 'monospace', color: 'text.secondary' }}>
                Row 2: Valencia | 180 | 10001 (provider-specific)
              </Typography>
            </Box>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Button
                onClick={handleDownloadTemplate}
                startIcon={<FileDownload />}
                size="small"
                sx={{ textTransform: 'none' }}
              >
                Download Template
              </Button>
              <Button
                onClick={() => window.open('/api/billing/rates?format=excel', '_blank')}
                startIcon={<FileDownload />}
                variant="outlined"
                size="small"
                sx={{ textTransform: 'none' }}
              >
                Download Current Rates
              </Button>
            </Box>
          </Box>

          {selectedFile && (
            <Box sx={{ 
              p: 2, 
              bgcolor: 'success.50', 
              borderRadius: 1, 
              border: '1px solid',
              borderColor: 'success.200',
              mb: 2,
            }}>
              <Typography variant="body2" sx={{ fontWeight: 500 }} gutterBottom>
                📎 Selected File
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {selectedFile.name} • {(selectedFile.size / 1024).toFixed(1)} KB
              </Typography>
            </Box>
          )}

          {uploadMutation.isError && (
            <Alert 
              severity="error" 
              sx={{ 
                mb: 2,
                borderRadius: 2,
                '& .MuiAlert-message': { fontWeight: 500 }
              }}
            >
              <Typography variant="subtitle2" gutterBottom>
                Upload Failed
              </Typography>
              <Typography variant="body2">
                {uploadMutation.error?.message || 'Please check your Excel file format'}
              </Typography>
            </Alert>
          )}

          {uploadMutation.isSuccess && (
            <Alert 
              severity="success" 
              sx={{ 
                mb: 2,
                borderRadius: 2,
                '& .MuiAlert-message': { fontWeight: 500 }
              }}
            >
              <Typography variant="subtitle2">
                ✅ Rates uploaded successfully!
              </Typography>
            </Alert>
          )}

          <Button
            variant="contained"
            color="success"
            onClick={handleUpload}
            disabled={!selectedFile || uploadMutation.isPending}
            startIcon={uploadMutation.isPending ? <CircularProgress size={20} color="inherit" /> : <CloudUpload />}
            fullWidth
            sx={{
              py: 1.25,
              fontWeight: 600,
              textTransform: 'none',
            }}
          >
            {uploadMutation.isPending ? 'Uploading Rates...' : 'Upload Rate File'}
          </Button>
        </Box>

        {/* Current Rates Display */}
        <Box>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Current Rates
          </Typography>
          
          {ratesLoading && (
            <Box display="flex" justifyContent="center" alignItems="center" p={3}>
              <CircularProgress size={24} />
              <Typography variant="body2" color="text.secondary" sx={{ ml: 2 }}>
                Loading rates...
              </Typography>
            </Box>
          )}

          {ratesError && (
            <Alert severity="warning" sx={{ borderRadius: 2 }}>
              <Typography variant="body2">
                Could not load current rates. Upload a new rates file to get started.
              </Typography>
            </Alert>
          )}

          {rates && Array.isArray(rates) && rates.length > 0 && (
            <TableContainer component={Paper} sx={{ borderRadius: 2 }}>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Product</TableCell>
                    <TableCell align="right">Rate (Agorot)</TableCell>
                    <TableCell>Scope</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {rates.slice(0, 10).map((rate, index) => (
                    <TableRow key={index}>
                      <TableCell>
                        <Typography variant="body2" sx={{ fontWeight: 500 }}>
                          {rate.product_id}
                        </Typography>
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                          {rate.rate.toLocaleString()}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={rate.scope === 'ALL' ? 'Global' : `Provider ${rate.scope}`}
                          color={rate.scope === 'ALL' ? 'primary' : 'secondary'}
                          size="small"
                          variant="outlined"
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
              {rates.length > 10 && (
                <Box sx={{ p: 2, textAlign: 'center' }}>
                  <Typography variant="caption" color="text.secondary">
                    Showing first 10 of {rates.length} rates
                  </Typography>
                </Box>
              )}
            </TableContainer>
          )}

          {rates && Array.isArray(rates) && rates.length === 0 && (
            <Alert severity="info" sx={{ borderRadius: 2 }}>
              <Typography variant="body2">
                No rates configured. Upload an Excel file to set up pricing rates.
              </Typography>
            </Alert>
          )}

        </Box>
      </CardContent>
    </Card>
  );
};