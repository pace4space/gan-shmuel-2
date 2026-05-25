import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { weightService } from '@/api';
import { WeightRequest, QueryParams } from '@/types';

export const useRecordWeight = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: WeightRequest) => weightService.recordWeight(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions'] });
      queryClient.invalidateQueries({ queryKey: ['unknownContainers'] });
    },
  });
};

export const useUploadContainers = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (file: File) => weightService.uploadContainers(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['unknownContainers'] });
    },
  });
};

export const useUploadContainersByFilename = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (filename: string) => weightService.uploadContainersByFilename(filename),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['unknownContainers'] });
    },
  });
};

export const useTransactions = (params?: QueryParams) => {
  return useQuery({
    queryKey: ['transactions', params],
    queryFn: () => weightService.getTransactions(params),
    staleTime: 30000,
  });
};

export const useTruckInfo = (truckId: string) => {
  return useQuery({
    queryKey: ['truck', truckId],
    queryFn: () => weightService.getTruckInfo(truckId),
    enabled: !!truckId,
  });
};

export const useSessionInfo = (sessionId: string) => {
  return useQuery({
    queryKey: ['session', sessionId],
    queryFn: () => weightService.getSessionInfo(sessionId),
    enabled: !!sessionId,
  });
};

export const useUnknownContainers = () => {
  return useQuery({
    queryKey: ['unknownContainers'],
    queryFn: () => weightService.getUnknownContainers(),
    refetchInterval: 60000,
  });
};

export const useWeightServiceHealth = () => {
  return useQuery({
    queryKey: ['weightHealth'],
    queryFn: () => weightService.checkHealth(),
    refetchInterval: 30000,
    retry: 1,
  });
};