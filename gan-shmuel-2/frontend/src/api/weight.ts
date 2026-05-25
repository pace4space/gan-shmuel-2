import { weightAPI } from './config';
import {
  WeightRequest,
  WeightResponse,
  SessionInfo,
  TruckInfo,
  QueryParams,
  WeightHealthResponse,
} from '@/types/weight';

export const weightService = {
  recordWeight: async (data: WeightRequest): Promise<WeightResponse> => {
    const response = await weightAPI.post('/weight', data);
    return response.data;
  },

  uploadContainers: async (file: File): Promise<any> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await weightAPI.post('/batch-weight', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  uploadContainersByFilename: async (filename: string): Promise<any> => {
    const response = await weightAPI.post('/batch-weight', { file: filename });
    return response.data;
  },

  getTransactions: async (params?: QueryParams): Promise<WeightResponse[]> => {
    const response = await weightAPI.get('/weight', { params });
    return response.data;
  },

  getTruckInfo: async (truckId: string): Promise<TruckInfo> => {
    const response = await weightAPI.get(`/item/${truckId}`);
    return response.data;
  },

  getSessionInfo: async (sessionId: string): Promise<SessionInfo> => {
    const response = await weightAPI.get(`/session/${sessionId}`);
    return response.data;
  },

  getUnknownContainers: async (): Promise<string[]> => {
    const response = await weightAPI.get('/unknown');
    return response.data;
  },

  checkHealth: async (): Promise<WeightHealthResponse> => {
    const response = await weightAPI.get('/health');
    return response.data;
  },
};