import { useState } from 'react';
import { PropCard } from '../components/PropCard';
import { Loading } from '../components/Loading';
import { ErrorMessage } from '../components/ErrorMessage';
import { useRecommendations } from '../hooks/useRecommendations';
import { Position, PropType } from '../types';

export const Dashboard = () => {
  const [filters, setFilters] = useState({
    position: undefined as Position | undefined,
    prop_type: undefined as PropType | undefined,
    limit: 5,
  });

  const { data, isLoading, error } = useRecommendations(filters);

  const handlePositionFilter = (position: Position | undefined) => {
    setFilters((prev) => ({ ...prev, position }));
  };

  const handlePropTypeFilter = (prop_type: PropType | undefined) => {
    setFilters((prev) => ({ ...prev, prop_type }));
  };

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
          Top Recommendations
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          High-confidence player prop picks based on ML predictions and market analysis
        </p>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
        <div className="flex flex-wrap gap-4">
          {/* Position filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Position
            </label>
            <div className="flex gap-2">
              <button
                onClick={() => handlePositionFilter(undefined)}
                className={`px-3 py-1 rounded-md text-sm font-medium transition-colors ${
                  filters.position === undefined
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
                }`}
              >
                All
              </button>
              {Object.values(Position).map((pos) => (
                <button
                  key={pos}
                  onClick={() => handlePositionFilter(pos)}
                  className={`px-3 py-1 rounded-md text-sm font-medium transition-colors ${
                    filters.position === pos
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300'
                  }`}
                >
                  {pos}
                </button>
              ))}
            </div>
          </div>

          {/* Prop type filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Prop Type
            </label>
            <select
              value={filters.prop_type || ''}
              onChange={(e) =>
                handlePropTypeFilter(e.target.value ? (e.target.value as PropType) : undefined)
              }
              className="px-3 py-1 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            >
              <option value="">All Types</option>
              <option value={PropType.PASSING_YARDS}>Passing Yards</option>
              <option value={PropType.PASSING_TDS}>Passing TDs</option>
              <option value={PropType.RUSHING_YARDS}>Rushing Yards</option>
              <option value={PropType.RUSHING_TDS}>Rushing TDs</option>
              <option value={PropType.RECEIVING_YARDS}>Receiving Yards</option>
              <option value={PropType.RECEIVING_TDS}>Receiving TDs</option>
              <option value={PropType.RECEPTIONS}>Receptions</option>
            </select>
          </div>
        </div>
      </div>

      {/* Content */}
      {isLoading && <Loading />}

      {error && <ErrorMessage error={error as Error} />}

      {data && data.recommendations.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-500 dark:text-gray-400">
            No recommendations available at this time. Try adjusting your filters.
          </p>
        </div>
      )}

      {data && data.recommendations.length > 0 && (
        <div className="space-y-4">
          {data.recommendations.map((rec, index) => (
            <PropCard
              key={`${rec.prop_id}-${index}`}
              recommendation={rec}
              onClick={() => {
                // Could navigate to prop detail or open modal
                console.log('Prop clicked:', rec.prop_id);
              }}
            />
          ))}
        </div>
      )}

      {/* Stats summary */}
      {data && data.recommendations.length > 0 && (
        <div className="mt-8 bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-center">
            <div>
              <div className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                {data.recommendations.length}
              </div>
              <div className="text-sm text-gray-600 dark:text-gray-400">
                Top Picks Available
              </div>
            </div>
            <div>
              <div className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                {(
                  data.recommendations.reduce((sum, r) => sum + r.edge_percentage, 0) /
                  data.recommendations.length
                ).toFixed(1)}
                %
              </div>
              <div className="text-sm text-gray-600 dark:text-gray-400">
                Average Edge
              </div>
            </div>
            <div>
              <div className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                {(
                  (data.recommendations.reduce((sum, r) => sum + r.confidence_score, 0) /
                    data.recommendations.length) *
                  100
                ).toFixed(0)}
                %
              </div>
              <div className="text-sm text-gray-600 dark:text-gray-400">
                Average Confidence
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
