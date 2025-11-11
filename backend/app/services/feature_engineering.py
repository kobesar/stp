import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc

from backend.app.db.models import (
    Player,
    PlayerStats,
    Game,
    Team,
    DefenseRanking,
    Prop,
    PropType
)
from backend.app.core.config import settings

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Service for engineering features for ML predictions."""

    def __init__(self, db: Session):
        self.db = db
        self.rolling_windows = settings.ROLLING_WINDOWS  # [3, 5, 10]

    def build_features_for_prop(self, prop: Prop) -> Optional[Dict]:
        """
        Build feature set for a specific prop.

        Returns dictionary of features or None if insufficient data.
        """
        try:
            player = self.db.query(Player).filter(Player.id == prop.player_id).first()
            game = self.db.query(Game).filter(Game.id == prop.game_id).first()

            if not player or not game:
                logger.warning(f"Missing player or game for prop {prop.id}")
                return None

            # Get player's recent stats
            recent_stats = self._get_recent_stats(player.id, game.game_date)

            if len(recent_stats) < min(self.rolling_windows):
                logger.warning(f"Insufficient historical data for player {player.id}")
                return None

            # Build feature dictionary
            features = {}

            # 1. Rolling averages
            features.update(self._calculate_rolling_averages(recent_stats, prop.prop_type))

            # 2. Home/Away splits
            features.update(self._calculate_home_away_splits(player.id, game))

            # 3. Opponent defense rankings
            features.update(self._get_opponent_defense_features(player, game))

            # 4. Weather factors
            features.update(self._get_weather_features(game))

            # 5. Rest days
            features['rest_days'] = self._calculate_rest_days(player.id, game.game_date)

            # 6. Target share (for WR/TE)
            if player.position in ['WR', 'TE']:
                features['target_share'] = self._calculate_target_share(player.id)

            # 7. Prop-specific features
            features['prop_line_value'] = prop.line_value
            features['player_position'] = self._encode_position(player.position)

            # 8. Consistency metrics
            features.update(self._calculate_consistency(recent_stats, prop.prop_type))

            return features

        except Exception as e:
            logger.error(f"Error building features for prop {prop.id}: {e}")
            return None

    def _get_recent_stats(self, player_id: int, before_date) -> pd.DataFrame:
        """Get player's recent game stats."""
        stats_query = self.db.query(
            PlayerStats,
            Game
        ).join(
            Game, PlayerStats.game_id == Game.id
        ).filter(
            and_(
                PlayerStats.player_id == player_id,
                Game.is_completed == True,
                Game.game_date < before_date
            )
        ).order_by(
            desc(Game.game_date)
        ).limit(max(self.rolling_windows))

        results = stats_query.all()

        # Convert to DataFrame
        data = []
        for stat, game in results:
            data.append({
                'game_date': game.game_date,
                'passing_yards': stat.passing_yards,
                'passing_tds': stat.passing_tds,
                'rushing_yards': stat.rushing_yards,
                'rushing_tds': stat.rushing_tds,
                'receiving_yards': stat.receiving_yards,
                'receiving_tds': stat.receiving_tds,
                'receptions': stat.receptions,
                'target_share': stat.target_share or 0,
            })

        return pd.DataFrame(data)

    def _calculate_rolling_averages(self, stats_df: pd.DataFrame, prop_type: PropType) -> Dict:
        """Calculate rolling averages for different windows."""
        features = {}

        # Map prop type to stat column
        stat_mapping = {
            PropType.PASSING_YARDS: 'passing_yards',
            PropType.PASSING_TDS: 'passing_tds',
            PropType.RUSHING_YARDS: 'rushing_yards',
            PropType.RUSHING_TDS: 'rushing_tds',
            PropType.RECEIVING_YARDS: 'receiving_yards',
            PropType.RECEIVING_TDS: 'receiving_tds',
            PropType.RECEPTIONS: 'receptions',
        }

        stat_col = stat_mapping.get(prop_type)
        if not stat_col or stat_col not in stats_df.columns:
            return features

        # Calculate rolling averages
        for window in self.rolling_windows:
            if len(stats_df) >= window:
                avg_value = stats_df[stat_col].iloc[:window].mean()
                features[f'avg_{stat_col}_{window}games'] = avg_value
            else:
                features[f'avg_{stat_col}_{window}games'] = None

        return features

    def _calculate_home_away_splits(self, player_id: int, game: Game) -> Dict:
        """Calculate player's home vs away performance splits."""
        features = {}

        # Determine if player's team is home or away
        player = self.db.query(Player).filter(Player.id == player_id).first()
        is_home = (game.home_team_id == player.team_id)

        features['is_home_game'] = 1 if is_home else 0

        # Could add historical home/away splits here
        # For MVP, just include the binary feature

        return features

    def _get_opponent_defense_features(self, player: Player, game: Game) -> Dict:
        """Get opponent's defensive ranking against player's position."""
        features = {}

        # Determine opponent
        if game.home_team_id == player.team_id:
            opponent_id = game.away_team_id
        else:
            opponent_id = game.home_team_id

        # Get latest defense ranking
        defense_rank = self.db.query(DefenseRanking).filter(
            and_(
                DefenseRanking.team_id == opponent_id,
                DefenseRanking.season == game.season,
                DefenseRanking.week <= game.week
            )
        ).order_by(
            desc(DefenseRanking.week)
        ).first()

        if defense_rank:
            # Get rank vs player's position
            rank_map = {
                'QB': defense_rank.rank_vs_qb,
                'RB': defense_rank.rank_vs_rb,
                'WR': defense_rank.rank_vs_wr,
                'TE': defense_rank.rank_vs_te,
            }
            features['opponent_def_rank'] = rank_map.get(player.position, 16)  # Default to league average
            features['opponent_pass_yds_allowed'] = defense_rank.pass_yards_allowed_avg or 250
            features['opponent_rush_yds_allowed'] = defense_rank.rush_yards_allowed_avg or 120
        else:
            # Default values if no data
            features['opponent_def_rank'] = 16  # Middle of pack
            features['opponent_pass_yds_allowed'] = 250
            features['opponent_rush_yds_allowed'] = 120

        return features

    def _get_weather_features(self, game: Game) -> Dict:
        """Extract weather-related features."""
        features = {}

        features['temperature'] = game.weather_temp or 70.0  # Default comfortable temp
        features['wind_speed'] = game.wind_speed or 5.0  # Default light wind

        # Weather risk flag (cold, windy, or precipitation)
        is_risky = False
        if game.weather_temp and game.weather_temp < 35:
            is_risky = True
        if game.wind_speed and game.wind_speed > 15:
            is_risky = True
        if game.weather_conditions and any(cond in game.weather_conditions.lower() for cond in ['rain', 'snow', 'storm']):
            is_risky = True

        features['weather_risk'] = 1 if is_risky else 0

        return features

    def _calculate_rest_days(self, player_id: int, game_date) -> int:
        """Calculate days of rest since last game."""
        last_game = self.db.query(Game).join(
            PlayerStats, Game.id == PlayerStats.game_id
        ).filter(
            and_(
                PlayerStats.player_id == player_id,
                Game.is_completed == True,
                Game.game_date < game_date
            )
        ).order_by(
            desc(Game.game_date)
        ).first()

        if last_game:
            delta = game_date - last_game.game_date
            return delta.days
        else:
            return 7  # Default to one week

    def _calculate_target_share(self, player_id: int) -> float:
        """Calculate player's recent target share (for receivers)."""
        recent_stats = self.db.query(PlayerStats).join(
            Game, PlayerStats.game_id == Game.id
        ).filter(
            and_(
                PlayerStats.player_id == player_id,
                Game.is_completed == True
            )
        ).order_by(
            desc(Game.game_date)
        ).limit(5).all()

        if not recent_stats:
            return 0.0

        target_shares = [stat.target_share for stat in recent_stats if stat.target_share]
        return np.mean(target_shares) if target_shares else 0.0

    def _encode_position(self, position: str) -> int:
        """Encode position as numeric value."""
        position_map = {
            'QB': 0,
            'RB': 1,
            'WR': 2,
            'TE': 3
        }
        return position_map.get(position, -1)

    def _calculate_consistency(self, stats_df: pd.DataFrame, prop_type: PropType) -> Dict:
        """Calculate consistency metrics (std deviation, coefficient of variation)."""
        features = {}

        stat_mapping = {
            PropType.PASSING_YARDS: 'passing_yards',
            PropType.PASSING_TDS: 'passing_tds',
            PropType.RUSHING_YARDS: 'rushing_yards',
            PropType.RUSHING_TDS: 'rushing_tds',
            PropType.RECEIVING_YARDS: 'receiving_yards',
            PropType.RECEIVING_TDS: 'receiving_tds',
            PropType.RECEPTIONS: 'receptions',
        }

        stat_col = stat_mapping.get(prop_type)
        if not stat_col or stat_col not in stats_df.columns or len(stats_df) == 0:
            features['consistency_std'] = 0
            features['consistency_cv'] = 0
            return features

        values = stats_df[stat_col].values
        mean_val = np.mean(values)
        std_val = np.std(values)

        features['consistency_std'] = std_val
        features['consistency_cv'] = std_val / mean_val if mean_val > 0 else 0

        return features


def create_feature_engineer(db: Session) -> FeatureEngineer:
    """Factory function to create a FeatureEngineer instance."""
    return FeatureEngineer(db)
