export interface Provider {
  id: number;
  name: string;
  contact_info?: string;
}

export interface ProviderRequest {
  name: string;
  contact_info?: string;
}

export interface Truck {
  id: string;
  provider_id: number;
}

export interface TruckRequest {
  id: string;
  provider_id: number;
}

export interface TruckDetails {
  id: string;
  provider_id: number;
  sessions?: string[];
}

export interface Rate {
  product_id: string;
  rate: number;
  scope: string;
}

export interface BillProduct {
  product: string;
  amount: number;
  rate: number;
  pay: number;
}

export interface Bill {
  id: number;
  name: string;
  total: number;
  products: BillProduct[];
}

export interface BillQueryParams {
  from?: string;
  to?: string;
}

export interface BillingHealthResponse {
  status: string;
  service: string;
  version: string;
}