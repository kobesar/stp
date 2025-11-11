import { PropType } from '../types';

/**
 * Format prop type to human-readable string
 */
export const formatPropType = (propType: PropType): string => {
  const mapping: Record<PropType, string> = {
    [PropType.PASSING_YARDS]: 'Pass Yds',
    [PropType.PASSING_TDS]: 'Pass TDs',
    [PropType.RUSHING_YARDS]: 'Rush Yds',
    [PropType.RUSHING_TDS]: 'Rush TDs',
    [PropType.RECEIVING_YARDS]: 'Rec Yds',
    [PropType.RECEIVING_TDS]: 'Rec TDs',
    [PropType.RECEPTIONS]: 'Receptions',
  };
  return mapping[propType] || propType;
};

/**
 * Format odds to display string (American odds)
 */
export const formatOdds = (odds?: number): string => {
  if (!odds) return 'N/A';
  return odds > 0 ? `+${odds}` : `${odds}`;
};

/**
 * Format edge percentage with color
 */
export const formatEdge = (edge: number): string => {
  return `${edge > 0 ? '+' : ''}${edge.toFixed(1)}%`;
};

/**
 * Get edge color class
 */
export const getEdgeColorClass = (edge: number): string => {
  if (edge > 10) return 'text-green-600 dark:text-green-400';
  if (edge > 5) return 'text-green-500 dark:text-green-300';
  if (edge > 0) return 'text-gray-600 dark:text-gray-400';
  if (edge > -5) return 'text-gray-600 dark:text-gray-400';
  if (edge > -10) return 'text-red-500 dark:text-red-400';
  return 'text-red-600 dark:text-red-500';
};

/**
 * Format confidence score to percentage
 */
export const formatConfidence = (confidence: number): string => {
  return `${(confidence * 100).toFixed(0)}%`;
};

/**
 * Get confidence color class
 */
export const getConfidenceColorClass = (confidence: number): string => {
  if (confidence >= 0.8) return 'text-green-600 dark:text-green-400';
  if (confidence >= 0.6) return 'text-yellow-600 dark:text-yellow-400';
  return 'text-red-600 dark:text-red-400';
};

/**
 * Format date to readable string
 */
export const formatDate = (dateString: string): string => {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
};

/**
 * Format short date
 */
export const formatShortDate = (dateString: string): string => {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
  });
};

/**
 * Format time until game
 */
export const formatTimeUntil = (dateString: string): string => {
  const now = new Date();
  const gameDate = new Date(dateString);
  const diffMs = gameDate.getTime() - now.getTime();
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
  const diffHours = Math.floor((diffMs % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));

  if (diffDays > 0) {
    return `${diffDays}d ${diffHours}h`;
  } else if (diffHours > 0) {
    return `${diffHours}h`;
  } else {
    return 'Soon';
  }
};
