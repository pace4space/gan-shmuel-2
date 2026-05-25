import { shiftAPI } from './config';
import {
  Operator,
  OperatorCreate,
  Shift,
  ShiftRequest,
  CurrentShiftResponse,
  HandoffResponse,
  ShiftHealthResponse,
} from '@/types';

export const shiftService = {
  // Shift Operations
  async manageShift(request: ShiftRequest): Promise<Shift> {
    const response = await shiftAPI.post<Shift>('/shifts/', request);
    return response.data;
  },

  async getCurrentShift(): Promise<CurrentShiftResponse> {
    const response = await shiftAPI.get<CurrentShiftResponse>('/shifts/current');
    return response.data;
  },

  async getShiftHandoff(): Promise<HandoffResponse> {
    const response = await shiftAPI.get<HandoffResponse>('/shifts/handoff');
    return response.data;
  },

  // Operator Management
  async getOperators(activeOnly = true): Promise<Operator[]> {
    const response = await shiftAPI.get<Operator[]>('/operators/', {
      params: { active_only: activeOnly },
    });
    return response.data;
  },

  async createOperator(operator: OperatorCreate): Promise<Operator> {
    const response = await shiftAPI.post<Operator>('/operators/', operator);
    return response.data;
  },

  async getOperator(operatorId: string): Promise<Operator> {
    const response = await shiftAPI.get<Operator>(`/operators/${operatorId}`);
    return response.data;
  },

  async updateOperator(operatorId: string, updates: Partial<Operator>): Promise<Operator> {
    const response = await shiftAPI.patch<Operator>(`/operators/${operatorId}`, updates);
    return response.data;
  },

  // Health Check
  async checkHealth(): Promise<ShiftHealthResponse> {
    const response = await shiftAPI.get<ShiftHealthResponse>('/health');
    return response.data;
  },
};