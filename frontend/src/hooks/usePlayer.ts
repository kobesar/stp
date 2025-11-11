import { useQuery } from '@tanstack/react-query';
import { getPlayer, getPlayerHistory } from '../api/client';

export const usePlayer = (playerId: number) => {
  return useQuery({
    queryKey: ['player', playerId],
    queryFn: () => getPlayer(playerId),
    enabled: !!playerId,
    staleTime: 10 * 60 * 1000, // 10 minutes
  });
};

export const usePlayerHistory = (playerId: number) => {
  return useQuery({
    queryKey: ['playerHistory', playerId],
    queryFn: () => getPlayerHistory(playerId),
    enabled: !!playerId,
    staleTime: 10 * 60 * 1000, // 10 minutes
  });
};
