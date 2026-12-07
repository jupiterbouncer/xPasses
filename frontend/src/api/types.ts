export type PassFilterType = "all" | "progressive" | "into_final_third" | "key_passes";

export interface SeasonOption {
  season_id: number;
  season_name: string;
}

export interface Competition {
  competition_id: number;
  competition_name: string;
  country_name: string;
  competition_gender: string;
  seasons: SeasonOption[];
}

export interface MatchItem {
  match_id: number;
  match_date: string;
  kick_off: string | null;
  competition_id: number;
  season_id: number;
  competition_name: string;
  season_name: string;
  home_team: string;
  away_team: string;
  home_score: number;
  away_score: number;
  stadium_name: string | null;
}

export interface TeamInfo {
  name: string;
  side: "home" | "away";
  score: number | null;
  pass_count: number;
}

export interface MatchTeams {
  match_id: number;
  max_minute: number;
  competition_name: string | null;
  season_name: string | null;
  match_date: string | null;
  teams: TeamInfo[];
}

export interface NetworkNode {
  player: string;
  jersey_number: number | null;
  avg_x: number;
  avg_y: number;
  passes_made: number;
  passes_completed: number;
  passes_received: number;
  total_involvements: number;
  completion_pct: number;
  low_sample: boolean;
  is_key_player: boolean;
}

export interface NetworkEdge {
  source: string;
  target: string;
  count: number;
  completed: number;
  completion_pct: number;
}

export interface PassNetwork {
  match_id: number;
  team: string;
  start_min: number;
  end_min: number;
  pass_type: PassFilterType;
  min_edge: number;
  max_minute: number;
  total_passes_in_window: number;
  filtered_pass_count: number;
  low_sample_threshold: number;
  nodes: NetworkNode[];
  edges: NetworkEdge[];
}

export interface MostConnectedPlayer {
  player: string;
  jersey_number: number | null;
  passes_made: number;
  passes_received: number;
  total_involvements: number;
}

export interface MostUsedLane {
  source: string;
  target: string;
  count: number;
  completion_pct: number;
}

export interface TeamSummary {
  match_id: number;
  team: string;
  start_min: number;
  end_min: number;
  max_minute: number;
  total_passes: number;
  completed_passes: number;
  completion_pct: number;
  progressive_passes: number;
  final_third_passes: number;
  key_passes: number;
  most_connected_player: MostConnectedPlayer | null;
  most_used_lane: MostUsedLane | null;
  avg_team_width: number;
  avg_team_depth: number;
  depth_spread: number;
  tactical_summary: string;
}

export interface ModelStatusResponse {
  model: string;
  status: string;
  phase: string;
  detail: string;
  planned_capabilities: string[];
}
