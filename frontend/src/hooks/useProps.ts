import { useQuery } from '@tanstack/react-query';
import { getUpcomingProps } from '../api/client';
import type { PropListFilters } from '../types';

export const useProps = (filters?: PropListFilters) => {
  return useQuery({
    queryKey: ['props', filters],
    queryFn: () => getUpcomingProps(filters),
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchOnWindowFocus: false,
  });
};
