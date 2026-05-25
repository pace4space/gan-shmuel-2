import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { billingService } from '@/api';
import { ProviderRequest, TruckRequest, BillQueryParams } from '@/types';

export const useCreateProvider = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: ProviderRequest) => billingService.createProvider(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['providers'] });
    },
  });
};

export const useUpdateProvider = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: ProviderRequest }) => 
      billingService.updateProvider(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['providers'] });
    },
  });
};

export const useUploadRates = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (file: File) => billingService.uploadRates(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['rates'] });
    },
  });
};

export const useRates = () => {
  return useQuery({
    queryKey: ['rates'],
    queryFn: () => billingService.getRates(),
    staleTime: 5 * 60 * 1000,
  });
};

export const useRegisterTruck = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: TruckRequest) => billingService.registerTruck(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['trucks'] });
    },
  });
};

export const useUpdateTruck = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: TruckRequest }) => 
      billingService.updateTruck(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['trucks'] });
    },
  });
};

export const useTruckDetails = (truckId: string) => {
  return useQuery({
    queryKey: ['truck', 'billing', truckId],
    queryFn: () => billingService.getTruckDetails(truckId),
    enabled: !!truckId,
  });
};

export const useGenerateBill = () => {
  return useMutation({
    mutationFn: ({ providerId, params }: { providerId: number; params?: BillQueryParams }) => 
      billingService.generateBill(providerId, params),
  });
};

export const useBillingServiceHealth = () => {
  return useQuery({
    queryKey: ['billingHealth'],
    queryFn: () => billingService.checkHealth(),
    refetchInterval: 30000,
    retry: 1,
  });
};