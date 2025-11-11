from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from enum import Enum


class Position(str, Enum):
    QB = "QB"
    RB = "RB"
    WR = "WR"
    TE = "TE"


class PropType(str, Enum):
    PASSING_YARDS = "passing_yards"
    PASSING_TDS = "passing_tds"
    RUSHING_YARDS = "rushing_yards"
    RUSHING_TDS = "rushing_tds"
    RECEIVING_YARDS = "receiving_yards"
    RECEIVING_TDS = "receiving_tds"
    RECEPTIONS = "receptions"


# Team schemas
class TeamBase(BaseModel):
    name: str
    abbreviation: str
    city: Optional[str] = None
    conference: Optional[str] = None
    division: Optional[str] = None


class Team(TeamBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Player schemas
class PlayerBase(BaseModel):
    name: str
    position: Position
    team_id: int
    jersey_number: Optional[int] = None


class Player(PlayerBase):
    id: int
    active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PlayerWithTeam(Player):
    team: Team


# Game schemas
class GameBase(BaseModel):
    home_team_id: int
    away_team_id: int
    game_date: datetime
    week: int
    season: int


class Game(GameBase):
    id: int
    venue: Optional[str] = None
    weather_temp: Optional[float] = None
    weather_conditions: Optional[str] = None
    is_completed: bool

    model_config = ConfigDict(from_attributes=True)


class GameWithTeams(Game):
    home_team: Team
    away_team: Team


# PlayerStats schemas
class PlayerStatsBase(BaseModel):
    player_id: int
    game_id: int
    passing_yards: float = 0
    passing_tds: int = 0
    rushing_yards: float = 0
    rushing_tds: int = 0
    receiving_yards: float = 0
    receiving_tds: int = 0
    receptions: int = 0


class PlayerStats(PlayerStatsBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PlayerStatsWithGame(PlayerStats):
    game: Game


# Prop schemas
class PropBase(BaseModel):
    player_id: int
    game_id: int
    prop_type: PropType
    line_value: float
    over_odds: Optional[int] = None
    under_odds: Optional[int] = None
    bookmaker: Optional[str] = None


class Prop(PropBase):
    id: int
    fetched_at: datetime
    game_time: Optional[datetime] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class PropWithDetails(Prop):
    player: Player
    game: GameWithTeams


# Prediction schemas
class PredictionBase(BaseModel):
    prop_id: int
    predicted_value: float
    confidence_score: float
    edge_percentage: float


class Prediction(PredictionBase):
    id: int
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    model_version: Optional[str] = None
    injury_risk: bool = False
    weather_risk: bool = False
    is_recommended: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PredictionDetail(Prediction):
    prop: PropWithDetails


# Recommendation schemas
class RecommendationCard(BaseModel):
    """Recommendation for display in dashboard."""
    prop_id: int
    player_name: str
    player_position: Position
    team_abbreviation: str
    opponent_abbreviation: str
    prop_type: PropType
    line_value: float
    predicted_value: float
    edge_percentage: float
    confidence_score: float
    game_date: datetime
    over_odds: Optional[int] = None
    under_odds: Optional[int] = None
    injury_risk: bool = False
    weather_risk: bool = False


class RecommendationsResponse(BaseModel):
    """Response for recommendations endpoint."""
    recommendations: List[RecommendationCard]
    total_count: int
    filters_applied: dict


# PropResult schemas
class PropResultBase(BaseModel):
    prop_id: int
    actual_value: float
    hit_over: bool


class PropResult(PropResultBase):
    id: int
    prediction_error: Optional[float] = None
    prediction_correct: Optional[bool] = None
    recorded_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Player detail schemas
class PlayerPerformance(BaseModel):
    """Recent performance data for a player."""
    game_date: datetime
    opponent: str
    passing_yards: float
    rushing_yards: float
    receiving_yards: float
    passing_tds: int
    rushing_tds: int
    receiving_tds: int
    receptions: int


class PlayerDetail(BaseModel):
    """Detailed player information."""
    player: PlayerWithTeam
    recent_stats: List[PlayerPerformance]
    upcoming_props: List[PropWithDetails]
    historical_hit_rate: Optional[float] = None
    avg_edge: Optional[float] = None


# Filter and query schemas
class RecommendationFilters(BaseModel):
    position: Optional[Position] = None
    team: Optional[str] = None
    prop_type: Optional[PropType] = None
    min_edge: Optional[float] = None
    min_confidence: Optional[float] = None
    limit: int = Field(default=5, ge=1, le=50)


class PropListFilters(BaseModel):
    position: Optional[Position] = None
    team: Optional[str] = None
    prop_type: Optional[PropType] = None
    search: Optional[str] = None
    sort_by: str = Field(default="edge", pattern="^(edge|confidence|time)$")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
    limit: int = Field(default=50, ge=1, le=200)
    offset: int = Field(default=0, ge=0)


# Health check
class HealthCheck(BaseModel):
    status: str
    version: str
    database: str
    redis: str
