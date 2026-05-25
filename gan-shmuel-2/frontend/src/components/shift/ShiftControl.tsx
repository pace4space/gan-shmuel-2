import React, { useState } from 'react';
import {
  Box,
  Button,
  TextField,
  MenuItem,
  Alert,
  Stack,
  CircularProgress,
} from '@mui/material';
import {
  PlayArrow,
  Stop,
} from '@mui/icons-material';
import { useManageShift, useOperators, useCurrentShift } from '@/hooks';
import { ShiftType } from '@/types';

export const ShiftControl: React.FC = () => {
  const [operatorId, setOperatorId] = useState('');
  const [shiftType, setShiftType] = useState<ShiftType>('morning');
  const [notes, setNotes] = useState('');

  const { data: currentShift } = useCurrentShift();
  const { data: operators = [] } = useOperators();
  const manageShift = useManageShift();

  const hasActiveShift = currentShift?.current_shift?.status === 'active';

  const handleStartShift = () => {
    if (!operatorId) return;

    manageShift.mutate({
      action: 'start',
      operator_id: operatorId,
      shift_type: shiftType,
      notes: notes || undefined,
    }, {
      onSuccess: () => {
        setNotes('');
      },
    });
  };

  const handleEndShift = () => {
    if (!currentShift?.current_shift) return;

    manageShift.mutate({
      action: 'end',
      operator_id: currentShift.current_shift.operator_id,
      notes: notes || undefined,
    }, {
      onSuccess: () => {
        setNotes('');
        setOperatorId('');
      },
    });
  };

  return (
    <Box>
      {manageShift.error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {manageShift.error.message || 'Failed to manage shift'}
        </Alert>
      )}

      <Stack spacing={3}>
        {!hasActiveShift ? (
          <>
            <TextField
              select
              label="Select Operator"
              value={operatorId}
              onChange={(e) => setOperatorId(e.target.value)}
              fullWidth
              required
            >
              {operators.map((operator) => (
                <MenuItem key={operator.id} value={operator.id}>
                  {operator.name} ({operator.id}) - {operator.role}
                </MenuItem>
              ))}
            </TextField>

            <TextField
              select
              label="Shift Type"
              value={shiftType}
              onChange={(e) => setShiftType(e.target.value as ShiftType)}
              fullWidth
            >
              <MenuItem value="morning">Morning Shift</MenuItem>
              <MenuItem value="afternoon">Afternoon Shift</MenuItem>
              <MenuItem value="night">Night Shift</MenuItem>
            </TextField>
          </>
        ) : null}

        <TextField
          label="Notes (Optional)"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          multiline
          rows={2}
          fullWidth
          placeholder={hasActiveShift ? "Add notes for shift end..." : "Add notes for shift start..."}
        />

        <Box>
          {!hasActiveShift ? (
            <Button
              variant="contained"
              color="success"
              startIcon={manageShift.isPending ? <CircularProgress size={16} /> : <PlayArrow />}
              onClick={handleStartShift}
              disabled={!operatorId || manageShift.isPending}
              size="large"
            >
              {manageShift.isPending ? 'Starting Shift...' : 'Start Shift'}
            </Button>
          ) : (
            <Button
              variant="contained"
              color="error"
              startIcon={manageShift.isPending ? <CircularProgress size={16} /> : <Stop />}
              onClick={handleEndShift}
              disabled={manageShift.isPending}
              size="large"
            >
              {manageShift.isPending ? 'Ending Shift...' : 'End Shift'}
            </Button>
          )}
        </Box>
      </Stack>
    </Box>
  );
};