import { registrationAPI } from './config';
import type {
  CandidateCreate,
  CandidateCreateResponse,
  CandidateFilters,
  CandidateListResponse,
  ApproveResponse,
  RegistrationHealthResponse,
} from '@/types';

export const marketplaceService = {
  registerCandidate: async (data: CandidateCreate): Promise<CandidateCreateResponse> => {
    const response = await registrationAPI.post('/candidates', data);
    return response.data;
  },

  listCandidates: async (filters?: CandidateFilters): Promise<CandidateListResponse> => {
    const params: Record<string, string | number> = {};
    if (filters?.status) params.status = filters.status;
    if (filters?.product) params.product = filters.product;
    if (filters?.limit !== undefined) params.limit = filters.limit;
    if (filters?.offset !== undefined) params.offset = filters.offset;
    const response = await registrationAPI.get('/candidates', { params });
    return response.data;
  },

  approveCandidate: async (id: string): Promise<ApproveResponse> => {
    const response = await registrationAPI.post(`/candidates/${id}/approve`);
    return response.data;
  },

  checkHealth: async (): Promise<RegistrationHealthResponse> => {
    const response = await registrationAPI.get('/health');
    return response.data;
  },
};
