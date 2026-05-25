export interface CandidateCreate {
  company_name: string;
  contact_email: string;
  phone: string;
  products: string[];
  truck_count: number;
  capacity_tons_per_day: number;
  location: string;
  description?: string;
}

export interface CandidateCreateResponse {
  candidate_id: string;
  status: string;
}

export interface Candidate {
  candidate_id: string;
  company_name: string;
  contact_email: string;
  location: string;
  status: 'pending' | 'approved' | 'rejected';
  products: string[];
  truck_count: number;
  created_at: string;
}

export interface CandidateListResponse {
  candidates: Candidate[];
  pagination: {
    total: number;
    limit: number;
    offset: number;
  };
}

export interface ApproveResponse {
  candidate_id: string;
  status: string;
  provider_id: string;
}

export interface RegistrationHealthResponse {
  status: string;
  service: string;
  version: string;
}

export interface CandidateFilters {
  status?: 'pending' | 'approved' | 'rejected';
  product?: string;
  limit?: number;
  offset?: number;
}
