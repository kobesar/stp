import logging
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.db.models import (
    Team,
    Player,
    Game,
    PlayerStats,
    Prop,
    Position,
    PropType
)

logger = logging.getLogger(__name__)


class DataCollector:
    """Service for collecting NFL data from various sources."""

    def __init__(self, db: Session):
        self.db = db
        self.odds_api_key = settings.ODDS_API_KEY

    def fetch_teams(self) -> List[Team]:
        """Fetch and store NFL teams."""
        # NFL teams data (hardcoded for MVP)
        nfl_teams = [
            {"name": "Arizona Cardinals", "abbreviation": "ARI", "city": "Arizona", "conference": "NFC", "division": "West"},
            {"name": "Atlanta Falcons", "abbreviation": "ATL", "city": "Atlanta", "conference": "NFC", "division": "South"},
            {"name": "Baltimore Ravens", "abbreviation": "BAL", "city": "Baltimore", "conference": "AFC", "division": "North"},
            {"name": "Buffalo Bills", "abbreviation": "BUF", "city": "Buffalo", "conference": "AFC", "division": "East"},
            {"name": "Carolina Panthers", "abbreviation": "CAR", "city": "Carolina", "conference": "NFC", "division": "South"},
            {"name": "Chicago Bears", "abbreviation": "CHI", "city": "Chicago", "conference": "NFC", "division": "North"},
            {"name": "Cincinnati Bengals", "abbreviation": "CIN", "city": "Cincinnati", "conference": "AFC", "division": "North"},
            {"name": "Cleveland Browns", "abbreviation": "CLE", "city": "Cleveland", "conference": "AFC", "division": "North"},
            {"name": "Dallas Cowboys", "abbreviation": "DAL", "city": "Dallas", "conference": "NFC", "division": "East"},
            {"name": "Denver Broncos", "abbreviation": "DEN", "city": "Denver", "conference": "AFC", "division": "West"},
            {"name": "Detroit Lions", "abbreviation": "DET", "city": "Detroit", "conference": "NFC", "division": "North"},
            {"name": "Green Bay Packers", "abbreviation": "GB", "city": "Green Bay", "conference": "NFC", "division": "North"},
            {"name": "Houston Texans", "abbreviation": "HOU", "city": "Houston", "conference": "AFC", "division": "South"},
            {"name": "Indianapolis Colts", "abbreviation": "IND", "city": "Indianapolis", "conference": "AFC", "division": "South"},
            {"name": "Jacksonville Jaguars", "abbreviation": "JAX", "city": "Jacksonville", "conference": "AFC", "division": "South"},
            {"name": "Kansas City Chiefs", "abbreviation": "KC", "city": "Kansas City", "conference": "AFC", "division": "West"},
            {"name": "Las Vegas Raiders", "abbreviation": "LV", "city": "Las Vegas", "conference": "AFC", "division": "West"},
            {"name": "Los Angeles Chargers", "abbreviation": "LAC", "city": "Los Angeles", "conference": "AFC", "division": "West"},
            {"name": "Los Angeles Rams", "abbreviation": "LAR", "city": "Los Angeles", "conference": "NFC", "division": "West"},
            {"name": "Miami Dolphins", "abbreviation": "MIA", "city": "Miami", "conference": "AFC", "division": "East"},
            {"name": "Minnesota Vikings", "abbreviation": "MIN", "city": "Minnesota", "conference": "NFC", "division": "North"},
            {"name": "New England Patriots", "abbreviation": "NE", "city": "New England", "conference": "AFC", "division": "East"},
            {"name": "New Orleans Saints", "abbreviation": "NO", "city": "New Orleans", "conference": "NFC", "division": "South"},
            {"name": "New York Giants", "abbreviation": "NYG", "city": "New York", "conference": "NFC", "division": "East"},
            {"name": "New York Jets", "abbreviation": "NYJ", "city": "New York", "conference": "AFC", "division": "East"},
            {"name": "Philadelphia Eagles", "abbreviation": "PHI", "city": "Philadelphia", "conference": "NFC", "division": "East"},
            {"name": "Pittsburgh Steelers", "abbreviation": "PIT", "city": "Pittsburgh", "conference": "AFC", "division": "North"},
            {"name": "San Francisco 49ers", "abbreviation": "SF", "city": "San Francisco", "conference": "NFC", "division": "West"},
            {"name": "Seattle Seahawks", "abbreviation": "SEA", "city": "Seattle", "conference": "NFC", "division": "West"},
            {"name": "Tampa Bay Buccaneers", "abbreviation": "TB", "city": "Tampa Bay", "conference": "NFC", "division": "South"},
            {"name": "Tennessee Titans", "abbreviation": "TEN", "city": "Tennessee", "conference": "AFC", "division": "South"},
            {"name": "Washington Commanders", "abbreviation": "WAS", "city": "Washington", "conference": "NFC", "division": "East"},
        ]

        teams = []
        for team_data in nfl_teams:
            # Check if team already exists
            team = self.db.query(Team).filter(
                Team.abbreviation == team_data["abbreviation"]
            ).first()

            if not team:
                team = Team(**team_data)
                self.db.add(team)
                teams.append(team)
                logger.info(f"Added team: {team_data['name']}")

        self.db.commit()
        logger.info(f"Total teams in database: {len(teams)}")
        return teams

    def fetch_prop_lines(self) -> List[Prop]:
        """
        Fetch prop lines from The Odds API.

        Docs: https://the-odds-api.com/liveapi/guides/v4/
        """
        if not self.odds_api_key:
            logger.warning("ODDS_API_KEY not set, skipping prop line fetch")
            return []

        try:
            # Fetch player props from The Odds API
            url = "https://api.the-odds-api.com/v4/sports/americanfootball_nfl/events"
            params = {
                "apiKey": self.odds_api_key,
                "regions": "us",
                "markets": "player_pass_yds,player_rush_yds,player_reception_yds,player_pass_tds,player_rush_tds,player_receptions"
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            events = response.json()
            logger.info(f"Fetched {len(events)} events from Odds API")

            props = []
            for event in events:
                # Parse event and create prop entries
                # Note: This is a simplified implementation
                # Real implementation would parse the full API response
                logger.info(f"Processing event: {event.get('id', 'unknown')}")

            return props

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching prop lines: {e}")
            return []

    def fetch_player_stats(self, season: int, week: int) -> List[PlayerStats]:
        """
        Fetch player stats for a given season and week.

        In production, this would use ESPN API or nfl-data-py library.
        For MVP, we'll provide a stub implementation.
        """
        logger.info(f"Fetching player stats for season {season}, week {week}")

        # Stub implementation
        # In production, use:
        # import nfl_data_py as nfl
        # weekly_stats = nfl.import_weekly_data([season])
        # filtered_stats = weekly_stats[weekly_stats['week'] == week]

        logger.info("Player stats fetch complete (stub)")
        return []

    def fetch_schedule(self, season: int) -> List[Game]:
        """
        Fetch NFL schedule for a given season.

        In production, this would use ESPN API or nfl-data-py.
        For MVP, we'll provide a stub implementation.
        """
        logger.info(f"Fetching schedule for season {season}")

        # Stub implementation
        # In production, use:
        # import nfl_data_py as nfl
        # schedule = nfl.import_schedules([season])

        logger.info("Schedule fetch complete (stub)")
        return []

    def update_all_data(self):
        """
        Main method to update all data sources.

        This should be called by the scheduler.
        """
        logger.info("Starting data update...")

        try:
            # 1. Ensure teams are loaded
            self.fetch_teams()

            # 2. Fetch current season schedule
            current_year = datetime.now().year
            self.fetch_schedule(current_year)

            # 3. Fetch recent player stats
            current_week = self._get_current_week()
            self.fetch_player_stats(current_year, current_week)

            # 4. Fetch prop lines
            self.fetch_prop_lines()

            logger.info("Data update complete")

        except Exception as e:
            logger.error(f"Error during data update: {e}", exc_info=True)
            raise

    def _get_current_week(self) -> int:
        """
        Estimate current NFL week based on date.

        This is a simple estimation; production would use actual NFL schedule data.
        """
        # NFL season typically starts first week of September
        # Week 1 = first Sunday after Sept 1
        now = datetime.now()

        # If before September, return 0 (preseason)
        if now.month < 9:
            return 0

        # Rough estimate: weeks since Sept 1
        sept_1 = datetime(now.year, 9, 1)
        weeks_since = (now - sept_1).days // 7
        return min(weeks_since + 1, 18)  # Regular season is 18 weeks


def create_data_collector(db: Session) -> DataCollector:
    """Factory function to create a DataCollector instance."""
    return DataCollector(db)
