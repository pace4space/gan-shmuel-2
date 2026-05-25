import { billingAPI } from './config';
import {
  Provider,
  ProviderRequest,
  Truck,
  TruckRequest,
  TruckDetails,
  Rate,
  Bill,
  BillQueryParams,
  BillingHealthResponse,
} from '@/types/billing';

export const billingService = {
  createProvider: async (data: ProviderRequest): Promise<Provider> => {
    const response = await billingAPI.post('/provider', data);
    return response.data;
  },

  updateProvider: async (id: number, data: ProviderRequest): Promise<Provider> => {
    const response = await billingAPI.put(`/provider/${id}`, data);
    return response.data;
  },

  uploadRates: async (file: File): Promise<any> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await billingAPI.post('/rates', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  getRates: async (): Promise<Rate[]> => {
    const response = await billingAPI.get('/rates?format=json');
    return response.data;
  },

  registerTruck: async (data: TruckRequest): Promise<Truck> => {
    const response = await billingAPI.post('/truck', data);
    return response.data;
  },

  updateTruck: async (id: string, data: TruckRequest): Promise<Truck> => {
    const response = await billingAPI.put(`/truck/${id}`, data);
    return response.data;
  },

  getTruckDetails: async (truckId: string): Promise<TruckDetails> => {
    const response = await billingAPI.get(`/truck/${truckId}`);
    return response.data;
  },

  generateBill: async (providerId: number, params?: BillQueryParams): Promise<Bill> => {
    const response = await billingAPI.get(`/bill/${providerId}`, { params });
    return response.data;
  },

  checkHealth: async (): Promise<BillingHealthResponse> => {
    const response = await billingAPI.get('/health');
    return response.data;
  },
};