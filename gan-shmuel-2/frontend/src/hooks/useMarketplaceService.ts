import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { marketplaceService } from '@/api';
import type { CandidateCreate, CandidateFilters } from '@/types';

export const useRegistrationServiceHealth = () => {
  return useQuery({
    queryKey: ['registrationHealth'],
    queryFn: () => marketplaceService.checkHealth(),
    refetchInterval: 30000,
    retry: 1,
  });
};

export const useCandidates = (filters?: CandidateFilters) => {
  return useQuery({
    queryKey: ['candidates', filters],
    queryFn: () => marketplaceService.listCandidates(filters),
    refetchInterval: 15000,
  });
};

export const useRegisterCandidate = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: CandidateCreate) => marketplaceService.registerCandidate(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates'] });
    },
  });
};

export const useApproveCandidate = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => marketplaceService.approveCandidate(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates'] });
    },
  });
};
