export type Direction = 'in' | 'out' | 'none';
export type WeightUnit = 'kg' | 'lbs';

export interface WeightRequest {
  direction: Direction;
  truck: string;
  containers: string;
  weight: number;
  unit: WeightUnit;
  force?: boolean;
  produce?: string;
}

export interface WeightResponse {
  id: string;
  truck: string;
  bruto: number;
  truck_tara?: number;
  neto?: number | string;
  containers?: string[];
  produce?: string;
  direction?: Direction;
  timestamp?: string;
}

export interface SessionInfo {
  id: string;
  truck: string;
  bruto: number;
  truck_tara: number;
  neto: number;
  containers?: string[];
  produce?: string;
  created_at?: string;
}

export interface TruckInfo {
  id: string;
  tara: number;
  sessions: string[];
}

export interface BatchWeightRequest {
  file: string;
}

export interface ContainerInfo {
  id: string;
  weight: number;
  unit: WeightUnit;
}

export interface QueryParams {
  from?: string;
  to?: string;
  filter?: string;
}

export interface WeightHealthResponse {
  status: string;
  service: string;
  version: string;
  database?: string;
}