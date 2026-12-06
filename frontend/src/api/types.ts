export interface User {
  id: string;
  username: string;
  role: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Classification {
  category: string;
  subcategory: string;
  priority: string;
  intent: string;
  confidence: number;
  rationale: string;
}

export interface Evidence {
  ticket_id: string;
  external_id?: string | null;
  title: string;
  excerpt: string;
  resolution: string;
  category: string;
  affected_service: string;
  similarity: number;
  matched_fields: string[];
  reason: string;
}

export interface Feedback {
  id: string;
  analysis_id: string;
  decision: string;
  comment: string;
  reviewer: string;
  created_at?: string | null;
}

export interface Analysis {
  id: string;
  ticket_id: string;
  classification: Classification;
  similar_tickets: Evidence[];
  recommendation: string;
  recommendation_confidence: number;
  classification_confidence: number;
  needs_escalation: boolean;
  low_confidence: boolean;
  answer_source: string;
  model_name: string;
  latency_ms: number;
  reviewer_decision?: string | null;
  created_at?: string | null;
}

export interface Ticket {
  id: string;
  external_id?: string | null;
  title: string;
  description: string;
  symptoms: string;
  resolution: string;
  category: string;
  subcategory: string;
  priority: string;
  intent: string;
  application: string;
  affected_service: string;
  environment: string;
  assignment_group: string;
  status: string;
  reporter: string;
  is_synthetic: boolean;
  created_at?: string | null;
  recommendation_at?: string | null;
  resolved_at?: string | null;
  baseline_minutes?: number | null;
}

export interface AnalyzeResponse {
  ticket: Ticket;
  analysis: Analysis;
}

export interface TicketDetailResponse {
  ticket: Ticket;
  analyses: Analysis[];
  feedback: Feedback[];
}

export interface PagedTickets {
  items: Ticket[];
  meta: { total: number; page: number; page_size: number; pages: number };
}

export interface FilterOptions {
  category: string[];
  priority: string[];
  status: string[];
  application: string[];
  affected_service: string[];
  environment: string[];
  assignment_group: string[];
}

export interface MttrCategory {
  category: string;
  ticket_count: number;
  avg_mttr_minutes: number | null;
  avg_baseline_minutes: number | null;
  improvement_percent: number | null;
}

export interface Mttr {
  resolved_tickets: number;
  avg_mttr_minutes: number | null;
  avg_baseline_minutes: number | null;
  improvement_percent: number | null;
  avg_time_to_recommendation_minutes: number | null;
  by_category: MttrCategory[];
}

export interface Summary {
  total_tickets: number;
  total_analyses: number;
  status_counts: Record<string, number>;
  category_counts: Record<string, number>;
  escalation_rate_percent: number | null;
  low_confidence_rate_percent: number | null;
  llm_answer_rate_percent: number | null;
  avg_classification_confidence: number | null;
  avg_recommendation_confidence: number | null;
  avg_latency_ms: number | null;
  feedback_counts: Record<string, number>;
}

export interface AuditLog {
  id: string;
  ticket_id?: string | null;
  analysis_id?: string | null;
  event_type: string;
  actor: string;
  payload: Record<string, unknown>;
  created_at?: string | null;
}

export interface TicketCreatePayload {
  title: string;
  description: string;
  symptoms: string;
  application: string;
  affected_service: string;
  environment: string;
  assignment_group?: string;
  priority?: string;
  reporter?: string;
}
