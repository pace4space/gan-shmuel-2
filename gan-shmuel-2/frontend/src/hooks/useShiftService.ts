import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { shiftService } from '@/api';
import {
  Operator,
} from '@/types';

// Query Keys
export const SHIFT_QUERY_KEYS = {
  current: ['shift', 'current'] as const,
  handoff: ['shift', 'handoff'] as const,
  operators: (activeOnly?: boolean) => ['operators', { activeOnly }] as const,
  operator: (operatorId: string) => ['operator', operatorId] as const,
  health: ['shift', 'health'] as const,
};

// Shift Operations
export const useCurrentShift = () => {
  return useQuery({
    queryKey: SHIFT_QUERY_KEYS.current,
    queryFn: shiftService.getCurrentShift,
    refetchInterval: 30000, // Refresh every 30 seconds
  });
};

export const useShiftHandoff = () => {
  return useQuery({
    queryKey: SHIFT_QUERY_KEYS.handoff,
    queryFn: shiftService.getShiftHandoff,
  });
};

export const useManageShift = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: shiftService.manageShift,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: SHIFT_QUERY_KEYS.current });
      queryClient.invalidateQueries({ queryKey: SHIFT_QUERY_KEYS.handoff });
    },
  });
};

// Operator Management
export const useOperators = (activeOnly = true) => {
  return useQuery({
    queryKey: SHIFT_QUERY_KEYS.operators(activeOnly),
    queryFn: () => shiftService.getOperators(activeOnly),
  });
};

export const useOperator = (operatorId: string) => {
  return useQuery({
    queryKey: SHIFT_QUERY_KEYS.operator(operatorId),
    queryFn: () => shiftService.getOperator(operatorId),
    enabled: !!operatorId,
  });
};

export const useCreateOperator = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: shiftService.createOperator,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['operators'] });
    },
  });
};

export const useUpdateOperator = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ operatorId, updates }: { operatorId: string; updates: Partial<Operator> }) =>
      shiftService.updateOperator(operatorId, updates),
    onSuccess: (_, { operatorId }) => {
      queryClient.invalidateQueries({ queryKey: ['operators'] });
      queryClient.invalidateQueries({ queryKey: SHIFT_QUERY_KEYS.operator(operatorId) });
    },
  });
};

// Health Check
export const useShiftServiceHealth = () => {
  return useQuery({
    queryKey: SHIFT_QUERY_KEYS.health,
    queryFn: shiftService.checkHealth,
    refetchInterval: 60000, // Check every minute
    retry: 1,
  });
};