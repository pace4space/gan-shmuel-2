import React, { useState } from 'react';
import {
  Box,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Typography,
  Chip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  Alert,
  Tooltip,
  Stack,
} from '@mui/material';
import {
  Add,
  Person,
  PersonOff,
} from '@mui/icons-material';
import { useOperators, useCreateOperator, useUpdateOperator } from '@/hooks';
import { OperatorRole } from '@/types';

export const OperatorManagement: React.FC = () => {
  const [showCreateDialog, setShowCreateDialog] = useState(false);
  const [newOperator, setNewOperator] = useState({
    id: '',
    name: '',
    role: 'weigher' as OperatorRole,
  });

  const { data: operators = [], isLoading } = useOperators(false); // Show all operators
  const createOperator = useCreateOperator();
  const updateOperator = useUpdateOperator();

  const handleCreateOperator = () => {
    if (!newOperator.id || !newOperator.name) return;

    createOperator.mutate(newOperator, {
      onSuccess: () => {
        setShowCreateDialog(false);
        setNewOperator({ id: '', name: '', role: 'weigher' });
      },
    });
  };

  const handleToggleOperator = (operatorId: string, currentActive: boolean) => {
    updateOperator.mutate({
      operatorId,
      updates: { active: !currentActive },
    });
  };

  const getRoleColor = (role: OperatorRole) => {
    switch (role) {
      case 'admin': return 'error';
      case 'supervisor': return 'warning';
      case 'weigher': return 'primary';
      default: return 'default';
    }
  };

  if (isLoading) {
    return <Typography>Loading operators...</Typography>;
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
          Operators ({operators.length})
        </Typography>
        <Button
          startIcon={<Add />}
          variant="outlined"
          size="small"
          onClick={() => setShowCreateDialog(true)}
        >
          Add
        </Button>
      </Box>

      {operators.length === 0 ? (
        <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', py: 2 }}>
          No operators found
        </Typography>
      ) : (
        <List dense>
          {operators.map((operator) => (
            <ListItem
              key={operator.id}
              sx={{
                border: '1px solid',
                borderColor: 'divider',
                borderRadius: 1,
                mb: 1,
                bgcolor: operator.active ? 'background.paper' : 'grey.50',
              }}
            >
              <ListItemText
                primary={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <Typography variant="body2" sx={{ fontWeight: 500 }}>
                      {operator.name}
                    </Typography>
                    <Chip
                      label={operator.role}
                      color={getRoleColor(operator.role)}
                      size="small"
                      variant="outlined"
                    />
                  </Box>
                }
                secondary={
                  <Stack direction="row" spacing={1} sx={{ mt: 0.5 }}>
                    <Typography variant="caption" color="text.secondary">
                      ID: {operator.id}
                    </Typography>
                    <Chip
                      label={operator.active ? 'Active' : 'Inactive'}
                      color={operator.active ? 'success' : 'default'}
                      size="small"
                      variant="outlined"
                    />
                  </Stack>
                }
              />
              <ListItemSecondaryAction>
                <Tooltip title={operator.active ? 'Deactivate' : 'Activate'}>
                  <IconButton
                    size="small"
                    onClick={() => handleToggleOperator(operator.id, operator.active)}
                    color={operator.active ? 'error' : 'success'}
                  >
                    {operator.active ? <PersonOff /> : <Person />}
                  </IconButton>
                </Tooltip>
              </ListItemSecondaryAction>
            </ListItem>
          ))}
        </List>
      )}

      {/* Create Operator Dialog */}
      <Dialog open={showCreateDialog} onClose={() => setShowCreateDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Add New Operator</DialogTitle>
        <DialogContent>
          {createOperator.error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {createOperator.error.message || 'Failed to create operator'}
            </Alert>
          )}
          
          <TextField
            label="Operator ID"
            value={newOperator.id}
            onChange={(e) => setNewOperator({ ...newOperator, id: e.target.value.toUpperCase() })}
            fullWidth
            required
            margin="normal"
            placeholder="e.g., OP001"
            helperText="3-20 characters, letters and numbers only"
          />
          
          <TextField
            label="Full Name"
            value={newOperator.name}
            onChange={(e) => setNewOperator({ ...newOperator, name: e.target.value })}
            fullWidth
            required
            margin="normal"
          />
          
          <TextField
            select
            label="Role"
            value={newOperator.role}
            onChange={(e) => setNewOperator({ ...newOperator, role: e.target.value as OperatorRole })}
            fullWidth
            margin="normal"
          >
            <MenuItem value="weigher">Weigher</MenuItem>
            <MenuItem value="supervisor">Supervisor</MenuItem>
            <MenuItem value="admin">Administrator</MenuItem>
          </TextField>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setShowCreateDialog(false)}>Cancel</Button>
          <Button
            onClick={handleCreateOperator}
            variant="contained"
            disabled={!newOperator.id || !newOperator.name || createOperator.isPending}
          >
            {createOperator.isPending ? 'Creating...' : 'Create'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};