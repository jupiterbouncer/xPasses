import type {
  Competition,
  BuildUpStyles,
  MatchItem,
  ModelLayer,
  Simulation,
  ThreatMap,
  MatchTeams,
  ModelStatusResponse,
  PassFilterType,
  PassNetwork,
  TeamSummary,
} from "./types";

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? "";

export class ApiError extends Error {
  status: number;
  payload?: unknown;

  constructor(message: string, status: number, payload?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.payload = payload;
  }
}

async function requestJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  const text = await response.text();
  let parsed: unknown = null;
  try {
    parsed = text ? JSON.parse(text) : null;
  } catch {
    parsed = text;
  }

  if (!response.ok) {
    const detail =
      typeof parsed === "object" && parsed !== null && "detail" in parsed
        ? String((parsed as { detail: unknown }).detail)
        : `Request failed with status ${response.status}`;
    throw new ApiError(detail, response.status, parsed);
  }
  return parsed as T;
}

export const apiClient = {
  getCompetitions: (): Promise<Competition[]> =>
    requestJson<Competition[]>("/api/competitions"),

  getMatches: (competitionId: number, seasonId: number): Promise<MatchItem[]> => {
    const params = new URLSearchParams({
      competition_id: String(competitionId),
      season_id: String(seasonId),
    });
    return requestJson<MatchItem[]>(`/api/matches?${params.toString()}`);
  },

  getMatchTeams: (matchId: number): Promise<MatchTeams> =>
    requestJson<MatchTeams>(`/api/matches/${matchId}/teams`),

  getPassNetwork: (args: {
    matchId: number;
    team: string;
    startMin: number;
    endMin: number;
    passType: PassFilterType;
    minEdge: number;
    includeSubs: boolean;
  }): Promise<PassNetwork> => {
    const params = new URLSearchParams({
      team: args.team,
      start_min: String(args.startMin),
      end_min: String(args.endMin),
      pass_type: args.passType,
      min_edge: String(args.minEdge),
      include_subs: String(args.includeSubs),
    });
    return requestJson<PassNetwork>(`/api/matches/${args.matchId}/network?${params.toString()}`);
  },

  getMatchSummary: (args: {
    matchId: number;
    team: string;
    startMin: number;
    endMin: number;
  }): Promise<TeamSummary> => {
    const params = new URLSearchParams({
      team: args.team,
      start_min: String(args.startMin),
      end_min: String(args.endMin),
    });
    return requestJson<TeamSummary>(`/api/matches/${args.matchId}/summary?${params.toString()}`);
  },

  getAnalysis: (layer: ModelLayer, matchId: number, team: string, start: number, end: number) => {
    const params = new URLSearchParams({
      match_id: String(matchId), team, start_min: String(start), end_min: String(end),
    });
    return requestJson<ThreatMap | BuildUpStyles>(`/api/models/${layer}?${params}`);
  },

  simulate: (matchId: number, team: string, zone?: [number, number]) => {
    const params = new URLSearchParams({ match_id: String(matchId), team });
    if (zone) {
      params.set("start_col", String(zone[0]));
      params.set("start_row", String(zone[1]));
    }
    return requestJson<Simulation>(`/api/models/simulation?${params}`);
  },

  getFutureModelInfo: (modelName: string): Promise<ModelStatusResponse> =>
    requestJson<ModelStatusResponse>(`/api/models/${encodeURIComponent(modelName)}`),
};
