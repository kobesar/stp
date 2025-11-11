import { useState } from 'react';
import { Loading } from '../components/Loading';
import { ErrorMessage } from '../components/ErrorMessage';
import { useProps } from '../hooks/useProps';
import { Position, PropType } from '../types';
import { formatPropType, formatDate, formatShortDate } from '../utils/format';

export const AllProps = () => {
  const [filters, setFilters] = useState({
    position: undefined as Position | undefined,
    prop_type: undefined as PropType | undefined,
    search: '',
    sort_by: 'edge' as 'edge' | 'confidence' | 'time',
    sort_order: 'desc' as 'asc' | 'desc',
    limit: 50,
  });

  const { data, isLoading, error } = useProps(filters);

  const handleSearch = (value: string) => {
    setFilters((prev) => ({ ...prev, search: value }));
  };

  return (
    <div>
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
          All Available Props
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          Browse and filter all upcoming player props
        </p>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Search */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Search Player
            </label>
            <input
              type="text"
              value={filters.search}
              onChange={(e) => handleSearch(e.target.value)}
              placeholder="Player name..."
              className="w-full px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            />
          </div>

          {/* Position */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Position
            </label>
            <select
              value={filters.position || ''}
              onChange={(e) =>
                setFilters((prev) => ({
                  ...prev,
                  position: e.target.value ? (e.target.value as Position) : undefined,
                }))
              }
              className="w-full px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            >
              <option value="">All Positions</option>
              {Object.values(Position).map((pos) => (
                <option key={pos} value={pos}>
                  {pos}
                </option>
              ))}
            </select>
          </div>

          {/* Prop Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Prop Type
            </label>
            <select
              value={filters.prop_type || ''}
              onChange={(e) =>
                setFilters((prev) => ({
                  ...prev,
                  prop_type: e.target.value ? (e.target.value as PropType) : undefined,
                }))
              }
              className="w-full px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            >
              <option value="">All Types</option>
              <option value={PropType.PASSING_YARDS}>Passing Yards</option>
              <option value={PropType.RUSHING_YARDS}>Rushing Yards</option>
              <option value={PropType.RECEIVING_YARDS}>Receiving Yards</option>
              <option value={PropType.RECEPTIONS}>Receptions</option>
            </select>
          </div>

          {/* Sort By */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Sort By
            </label>
            <select
              value={filters.sort_by}
              onChange={(e) =>
                setFilters((prev) => ({
                  ...prev,
                  sort_by: e.target.value as 'edge' | 'confidence' | 'time',
                }))
              }
              className="w-full px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            >
              <option value="edge">Edge %</option>
              <option value="confidence">Confidence</option>
              <option value="time">Game Time</option>
            </select>
          </div>
        </div>
      </div>

      {/* Content */}
      {isLoading && <Loading />}

      {error && <ErrorMessage error={error as Error} />}

      {data && data.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-500 dark:text-gray-400">
            No props found. Try adjusting your filters.
          </p>
        </div>
      )}

      {data && data.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
              <thead className="bg-gray-50 dark:bg-gray-900">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Player
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Matchup
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Prop
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Line
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Game Time
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
                {data.map((prop) => (
                  <tr
                    key={prop.id}
                    className="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
                    onClick={() => console.log('Prop clicked:', prop.id)}
                  >
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-gray-900 dark:text-white">
                        {prop.player.name}
                      </div>
                      <div className="text-sm text-gray-500 dark:text-gray-400">
                        {prop.player.position}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-white">
                      {prop.game.home_team.abbreviation} vs {prop.game.away_team.abbreviation}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-white">
                      {formatPropType(prop.prop_type)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-gray-900 dark:text-white">
                        {prop.line_value}
                      </div>
                      {prop.bookmaker && (
                        <div className="text-xs text-gray-500 dark:text-gray-400">
                          {prop.bookmaker}
                        </div>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
                      {prop.game_time ? formatShortDate(prop.game_time) : formatShortDate(prop.game.game_date)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
