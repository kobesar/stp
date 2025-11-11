import axios from 'axios';
import type {
  RecommendationsResponse,
  RecommendationFilters,
  PropWithDetails,
  PropListFilters,
  PlayerWithTeam,
  PlayerDetail,
  GameWithTeams,
  PredictionDetail,
  HealthCheck,
} from '../types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Recommendations
export const getRecommendations = async (
  filters?: RecommendationFilters
): Promise<RecommendationsResponse> => {
  const response = await api.get('/api/recommendations', { params: filters });
  return response.data;
};

// Props
export const getUpcomingProps = async (
  filters?: PropListFilters
): Promise<PropWithDetails[]> => {
  const response = await api.get('/api/props/upcoming', { params: filters });
  return response.data;
};

// Players
export const getPlayer = async (playerId: number): Promise<PlayerWithTeam> => {
  const response = await api.get(`/api/players/${playerId}`);
  return response.data;
};

export const getPlayerHistory = async (playerId: number): Promise<PlayerDetail> => {
  const response = await api.get(`/api/players/${playerId}/history`);
  return response.data;
};

// Games
export const getSchedule = async (params?: {
  week?: number;
  season?: number;
  team?: string;
  upcoming_only?: boolean;
  limit?: number;
}): Promise<GameWithTeams[]> => {
  const response = await api.get('/api/games/schedule', { params });
  return response.data;
};

// Predictions
export const getPredictionDetail = async (
  propId: number
): Promise<PredictionDetail> => {
  const response = await api.get(`/api/predictions/${propId}`);
  return response.data;
};

// Health
export const getHealth = async (): Promise<HealthCheck> => {
  const response = await api.get('/health');
  return response.data;
};

export default api;
