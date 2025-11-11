import { useQuery } from '@tanstack/react-query';
import { getRecommendations } from '../api/client';
import type { RecommendationFilters } from '../types';

export const useRecommendations = (filters?: RecommendationFilters) => {
  return useQuery({
    queryKey: ['recommendations', filters],
    queryFn: () => getRecommendations(filters),
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchOnWindowFocus: false,
  });
};
