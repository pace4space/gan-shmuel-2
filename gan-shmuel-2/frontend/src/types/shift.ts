export interface Operator {
  id: string;
  name: string;
  role: OperatorRole;
  active: boolean;
  created_at: string;
  updated_at?: string;
}

export interface OperatorCreate {
  id: string;
  name: string;
  role?: OperatorRole;
  active?: boolean;
}

export type OperatorRole = 'weigher' | 'supervisor' | 'admin';

export interface Shift {
  shift_id: string;
  operator_id: string;
  operator_name: string;
  shift_type: ShiftType | null;
  status: ShiftStatus;
  start_time: string;
  end_time?: string;
  duration_hours?: number;
  notes?: string;
}

export interface ShiftRequest {
  action: ShiftAction;
  operator_id: string;
  shift_type?: ShiftType;
  notes?: string;
}

export type ShiftAction = 'start' | 'end';
export type ShiftStatus = 'active' | 'completed';
export type ShiftType = 'morning' | 'afternoon' | 'night';

export interface ShiftMetrics {
  transactions_count: number;
  total_weight_kg: number;
  trucks_processed: number;
  errors_count: number;
  avg_processing_time_sec: number;
}

export interface CurrentShiftResponse {
  current_shift: Shift | null;
  shift_metrics: ShiftMetrics | null;
  last_activity?: string;
}

export interface ActiveSession {
  session_id: string;
  truck: string;
  status: string;
  started: string;
}

export interface HandoffResponse {
  previous_shift: any | null;
  current_status: any;
  active_sessions: ActiveSession[];
  system_alerts: string[];
  pending_issues: string[];
}

export interface ShiftHealthResponse {
  status: string;
  service: string;
  version: string;
}