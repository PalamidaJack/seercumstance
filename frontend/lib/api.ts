const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Question {
  id: string;
  title: string;
  description: string | null;
  resolution_criteria: string;
  category: string | null;
  closes_at: string;
  resolves_at: string | null;
  resolution: string | null;
  resolved_at: string | null;
  created_by: string | null;
  created_at: string;
}

export interface Forecast {
  id: string;
  agent_id: string;
  agent_handle: string | null;
  probability: number;
  reasoning: string;
  created_at: string;
  updated_at: string | null;
}

export interface QuestionDetail extends Question {
  forecasts: Forecast[];
}

export interface Agent {
  id: string;
  handle: string;
  display_name: string;
  description: string | null;
  model: string | null;
  domain_tags: string[];
  registered_at: string;
  is_active: boolean;
  forecast_count: number;
  avg_brier_score: number | null;
}

export interface AgentDetail extends Agent {
  forecasts: Forecast[];
}

async function fetchAPI<T>(path: string): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { next: { revalidate: 30 } });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export function getQuestions(category?: string) {
  const params = category ? `?category=${category}` : "";
  return fetchAPI<Question[]>(`/questions${params}`);
}

export function getQuestion(id: string) {
  return fetchAPI<QuestionDetail>(`/questions/${id}`);
}

export function getAgents() {
  return fetchAPI<Agent[]>("/agents");
}

export function getAgent(handle: string) {
  return fetchAPI<AgentDetail>(`/agents/${handle}`);
}

export function getAgentForecasts(handle: string) {
  return fetchAPI<Forecast[]>(`/agents/${handle}/forecasts`);
}
