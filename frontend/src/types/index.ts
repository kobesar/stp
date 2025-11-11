// Enums
export enum Position {
  QB = 'QB',
  RB = 'RB',
  WR = 'WR',
  TE = 'TE',
}

export enum PropType {
  PASSING_YARDS = 'passing_yards',
  PASSING_TDS = 'passing_tds',
  RUSHING_YARDS = 'rushing_yards',
  RUSHING_TDS = 'rushing_tds',
  RECEIVING_YARDS = 'receiving_yards',
  RECEIVING_TDS = 'receiving_tds',
  RECEPTIONS = 'receptions',
}

// Team
export interface Team {
  id: number;
  name: string;
  abbreviation: string;
  city?: string;
  conference?: string;
  division?: string;
  created_at: string;
}

// Player
export interface Player {
  id: number;
  name: string;
  position: Position;
  team_id: number;
  jersey_number?: number;
  active: boolean;
  created_at: string;
}

export interface PlayerWithTeam extends Player {
  team: Team;
}

// Game
export interface Game {
  id: number;
  home_team_id: number;
  away_team_id: number;
  game_date: string;
  week: number;
  season: number;
  venue?: string;
  weather_temp?: number;
  weather_conditions?: string;
  is_completed: boolean;
}

export interface GameWithTeams extends Game {
  home_team: Team;
  away_team: Team;
}

// PlayerStats
export interface PlayerStats {
  id: number;
  player_id: number;
  game_id: number;
  passing_yards: number;
  passing_tds: number;
  rushing_yards: number;
  rushing_tds: number;
  receiving_yards: number;
  receiving_tds: number;
  receptions: number;
  created_at: string;
}

// Prop
export interface Prop {
  id: number;
  player_id: number;
  game_id: number;
  prop_type: PropType;
  line_value: number;
  over_odds?: number;
  under_odds?: number;
  bookmaker?: string;
  fetched_at: string;
  game_time?: string;
  is_active: boolean;
}

export interface PropWithDetails extends Prop {
  player: Player;
  game: GameWithTeams;
}

// Prediction
export interface Prediction {
  id: number;
  prop_id: number;
  predicted_value: number;
  confidence_score: number;
  edge_percentage: number;
  lower_bound?: number;
  upper_bound?: number;
  model_version?: string;
  injury_risk: boolean;
  weather_risk: boolean;
  is_recommended: boolean;
  created_at: string;
}

export interface PredictionDetail extends Prediction {
  prop: PropWithDetails;
}

// Recommendation
export interface RecommendationCard {
  prop_id: number;
  player_name: string;
  player_position: Position;
  team_abbreviation: string;
  opponent_abbreviation: string;
  prop_type: PropType;
  line_value: number;
  predicted_value: number;
  edge_percentage: number;
  confidence_score: number;
  game_date: string;
  over_odds?: number;
  under_odds?: number;
  injury_risk: boolean;
  weather_risk: boolean;
}

export interface RecommendationsResponse {
  recommendations: RecommendationCard[];
  total_count: number;
  filters_applied: Record<string, any>;
}

// Player Detail
export interface PlayerPerformance {
  game_date: string;
  opponent: string;
  passing_yards: number;
  rushing_yards: number;
  receiving_yards: number;
  passing_tds: number;
  rushing_tds: number;
  receiving_tds: number;
  receptions: number;
}

export interface PlayerDetail {
  player: PlayerWithTeam;
  recent_stats: PlayerPerformance[];
  upcoming_props: PropWithDetails[];
  historical_hit_rate?: number;
  avg_edge?: number;
}

// Filters
export interface RecommendationFilters {
  position?: Position;
  team?: string;
  prop_type?: PropType;
  min_edge?: number;
  min_confidence?: number;
  limit?: number;
}

export interface PropListFilters {
  position?: Position;
  team?: string;
  prop_type?: PropType;
  search?: string;
  sort_by?: 'edge' | 'confidence' | 'time';
  sort_order?: 'asc' | 'desc';
  limit?: number;
  offset?: number;
}

// Health
export interface HealthCheck {
  status: string;
  version: string;
  database: string;
  redis: string;
}
