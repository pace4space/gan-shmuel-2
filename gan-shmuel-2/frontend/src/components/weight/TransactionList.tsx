import React, { useState } from 'react';
import {
  Card,
  CardContent,
  CardHeader,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Grid,
  Chip,
  Typography,
  Box,
  Alert,
  CircularProgress,
} from '@mui/material';
import { Assignment, FileDownload, Refresh } from '@mui/icons-material';
import { useTransactions } from '@/hooks';
import { formatDisplayDate, formatDateForAPI } from '@/utils';
import { Direction } from '@/types';

export const TransactionList: React.FC = () => {
  const [fromDate, setFromDate] = useState('');
  const [toDate, setToDate] = useState('');
  const [filterDirection, setFilterDirection] = useState<Direction | 'all'>('all');

  const queryParams = {
    from: fromDate ? formatDateForAPI(new Date(fromDate)) : undefined,
    to: toDate ? formatDateForAPI(new Date(toDate)) : undefined,
    filter: filterDirection === 'all' ? undefined : filterDirection,
  };

  const { data: transactions, isLoading, isError, error, refetch } = useTransactions(queryParams);

  const handleExport = () => {
    if (!transactions) return;
    
    const csvContent = [
      'ID,Direction,Truck,Gross Weight,Net Weight,Produce,Containers,Timestamp',
      ...transactions.map(t => 
        `${t.id},${t.direction || ''},${t.truck},${t.bruto},${t.neto || ''},${t.produce || ''},${t.containers?.join(';') || ''},${t.timestamp || ''}`
      )
    ].join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `transactions-${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const getDirectionColor = (direction?: string) => {
    switch (direction) {
      case 'in': return 'success';
      case 'out': return 'primary';
      case 'none': return 'warning';
      default: return 'default';
    }
  };

  return (
    <Card>
      <CardHeader 
        title="Transaction History" 
        avatar={<Assignment />}
        action={
          <Box>
            <Button
              onClick={() => refetch()}
              disabled={isLoading}
              startIcon={isLoading ? <CircularProgress size={20} /> : <Refresh />}
              sx={{ mr: 1 }}
            >
              Refresh
            </Button>
            <Button
              onClick={handleExport}
              disabled={!transactions || transactions.length === 0}
              startIcon={<FileDownload />}
              variant="outlined"
            >
              Export CSV
            </Button>
          </Box>
        }
      />
      <CardContent>
        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              label="From Date"
              type="datetime-local"
              value={fromDate}
              onChange={(e) => setFromDate(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              label="To Date"
              type="datetime-local"
              value={toDate}
              onChange={(e) => setToDate(e.target.value)}
              InputLabelProps={{ shrink: true }}
            />
          </Grid>
          <Grid item xs={12} md={3}>
            <FormControl fullWidth>
              <InputLabel>Direction Filter</InputLabel>
              <Select
                value={filterDirection}
                onChange={(e) => setFilterDirection(e.target.value as Direction | 'all')}
                label="Direction Filter"
              >
                <MenuItem value="all">All Directions</MenuItem>
                <MenuItem value="in">IN Only</MenuItem>
                <MenuItem value="out">OUT Only</MenuItem>
                <MenuItem value="none">NONE Only</MenuItem>
              </Select>
            </FormControl>
          </Grid>
        </Grid>

        {isLoading && (
          <Box display="flex" justifyContent="center" p={3}>
            <CircularProgress />
          </Box>
        )}

        {isError && (
          <Alert severity="error">
            Failed to load transactions: {error?.message}
          </Alert>
        )}

        {transactions && transactions.length === 0 && (
          <Alert severity="info">
            No transactions found for the selected criteria.
          </Alert>
        )}

        {transactions && transactions.length > 0 && (
          <>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              Found {transactions.length} transaction(s)
            </Typography>
            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>Direction</TableCell>
                    <TableCell>Truck</TableCell>
                    <TableCell align="right">Gross (kg)</TableCell>
                    <TableCell align="right">Net (kg)</TableCell>
                    <TableCell>Produce</TableCell>
                    <TableCell>Containers</TableCell>
                    <TableCell>Timestamp</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {transactions.map((transaction) => (
                    <TableRow key={transaction.id}>
                      <TableCell>
                        <Typography variant="body2" fontFamily="monospace">
                          {transaction.id.slice(0, 8)}...
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={transaction.direction?.toUpperCase() || 'N/A'} 
                          color={getDirectionColor(transaction.direction) as any}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>{transaction.truck || '-'}</TableCell>
                      <TableCell align="right">{transaction.bruto.toLocaleString()}</TableCell>
                      <TableCell align="right">
                        {typeof transaction.neto === 'number' 
                          ? transaction.neto.toLocaleString() 
                          : transaction.neto || '-'
                        }
                      </TableCell>
                      <TableCell>{transaction.produce || '-'}</TableCell>
                      <TableCell>
                        {transaction.containers && transaction.containers.length > 0 
                          ? transaction.containers.join(', ')
                          : '-'
                        }
                      </TableCell>
                      <TableCell>
                        {transaction.timestamp 
                          ? formatDisplayDate(new Date(transaction.timestamp))
                          : '-'
                        }
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </>
        )}
      </CardContent>
    </Card>
  );
};