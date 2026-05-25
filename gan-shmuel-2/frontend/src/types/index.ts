export * from './weight';
export * from './billing';
export * from './shift';
export * from './marketplace';

export interface ApiError {
  message: string;
  status?: number;
  detail?: any;
}

export interface ServiceStatus {
  weight: boolean;
  billing: boolean;
}