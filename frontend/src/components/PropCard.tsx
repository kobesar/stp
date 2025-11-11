import { RecommendationCard } from '../types';
import {
  formatPropType,
  formatEdge,
  getEdgeColorClass,
  formatConfidence,
  getConfidenceColorClass,
  formatDate,
  formatOdds,
} from '../utils/format';

interface PropCardProps {
  recommendation: RecommendationCard;
  onClick?: () => void;
}

export const PropCard = ({ recommendation, onClick }: PropCardProps) => {
  const {
    player_name,
    player_position,
    team_abbreviation,
    opponent_abbreviation,
    prop_type,
    line_value,
    predicted_value,
    edge_percentage,
    confidence_score,
    game_date,
    over_odds,
    under_odds,
    injury_risk,
    weather_risk,
  } = recommendation;

  const edgeDirection = predicted_value > line_value ? 'OVER' : 'UNDER';
  const showOdds = edgeDirection === 'OVER' ? over_odds : under_odds;

  return (
    <div
      onClick={onClick}
      className="bg-white dark:bg-gray-800 rounded-lg shadow-md hover:shadow-lg transition-shadow cursor-pointer p-4 border border-gray-200 dark:border-gray-700"
    >
      {/* Header */}
      <div className="flex justify-between items-start mb-3">
        <div>
          <h3 className="text-lg font-bold text-gray-900 dark:text-white">
            {player_name}
          </h3>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            {player_position} • {team_abbreviation} vs {opponent_abbreviation}
          </p>
        </div>
        <div className="text-right">
          <div className={`text-2xl font-bold ${getEdgeColorClass(edge_percentage)}`}>
            {formatEdge(edge_percentage)}
          </div>
          <div className="text-xs text-gray-500 dark:text-gray-400">Edge</div>
        </div>
      </div>

      {/* Prop Details */}
      <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-3 mb-3">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
            {formatPropType(prop_type)}
          </span>
          <span className="text-sm text-gray-500 dark:text-gray-400">
            {formatOdds(showOdds)}
          </span>
        </div>
        <div className="flex justify-between items-center">
          <div className="text-center flex-1">
            <div className="text-xs text-gray-500 dark:text-gray-400">Line</div>
            <div className="text-lg font-bold text-gray-900 dark:text-white">
              {line_value}
            </div>
          </div>
          <div className="text-center flex-1">
            <div className="text-xs text-gray-500 dark:text-gray-400">Prediction</div>
            <div className="text-lg font-bold text-blue-600 dark:text-blue-400">
              {predicted_value.toFixed(1)}
            </div>
          </div>
          <div className="text-center flex-1">
            <div className="text-xs text-gray-500 dark:text-gray-400">Pick</div>
            <div className="text-lg font-bold text-green-600 dark:text-green-400">
              {edgeDirection}
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="flex justify-between items-center text-xs">
        <div className="flex items-center gap-2">
          <span className={getConfidenceColorClass(confidence_score)}>
            {formatConfidence(confidence_score)} confidence
          </span>
          {injury_risk && (
            <span className="px-2 py-1 bg-red-100 dark:bg-red-900 text-red-700 dark:text-red-300 rounded">
              Injury Risk
            </span>
          )}
          {weather_risk && (
            <span className="px-2 py-1 bg-yellow-100 dark:bg-yellow-900 text-yellow-700 dark:text-yellow-300 rounded">
              Weather
            </span>
          )}
        </div>
        <span className="text-gray-500 dark:text-gray-400">
          {formatDate(game_date)}
        </span>
      </div>
    </div>
  );
};
