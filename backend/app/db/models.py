from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Boolean,
    Enum,
    Index,
    Text,
    Date,
)
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from backend.app.db.base import Base


class Position(str, enum.Enum):
    QB = "QB"
    RB = "RB"
    WR = "WR"
    TE = "TE"


class PropType(str, enum.Enum):
    PASSING_YARDS = "passing_yards"
    PASSING_TDS = "passing_tds"
    RUSHING_YARDS = "rushing_yards"
    RUSHING_TDS = "rushing_tds"
    RECEIVING_YARDS = "receiving_yards"
    RECEIVING_TDS = "receiving_tds"
    RECEPTIONS = "receptions"


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    abbreviation = Column(String(3), unique=True, nullable=False, index=True)
    city = Column(String)
    conference = Column(String)
    division = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    players = relationship("Player", back_populates="team")
    home_games = relationship("Game", foreign_keys="Game.home_team_id", back_populates="home_team")
    away_games = relationship("Game", foreign_keys="Game.away_team_id", back_populates="away_team")


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    position = Column(Enum(Position), nullable=False, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False, index=True)
    jersey_number = Column(Integer)
    height = Column(String)
    weight = Column(Integer)
    birth_date = Column(Date)

    # External IDs for API integration
    espn_id = Column(String, unique=True, index=True)

    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    team = relationship("Team", back_populates="players")
    stats = relationship("PlayerStats", back_populates="player", cascade="all, delete-orphan")
    props = relationship("Prop", back_populates="player", cascade="all, delete-orphan")


class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False, index=True)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False, index=True)
    game_date = Column(DateTime, nullable=False, index=True)
    week = Column(Integer, nullable=False)
    season = Column(Integer, nullable=False, index=True)

    # Game details
    venue = Column(String)
    weather_temp = Column(Float)
    weather_conditions = Column(String)
    wind_speed = Column(Float)

    # Scores (null before game is completed)
    home_score = Column(Integer)
    away_score = Column(Integer)

    # Status
    is_completed = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    home_team = relationship("Team", foreign_keys=[home_team_id], back_populates="home_games")
    away_team = relationship("Team", foreign_keys=[away_team_id], back_populates="away_games")
    player_stats = relationship("PlayerStats", back_populates="game", cascade="all, delete-orphan")
    props = relationship("Prop", back_populates="game", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index('idx_game_teams_date', 'home_team_id', 'away_team_id', 'game_date'),
        Index('idx_game_season_week', 'season', 'week'),
    )


class PlayerStats(Base):
    __tablename__ = "player_stats"

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)

    # Passing stats
    passing_attempts = Column(Integer, default=0)
    passing_completions = Column(Integer, default=0)
    passing_yards = Column(Float, default=0)
    passing_tds = Column(Integer, default=0)
    interceptions = Column(Integer, default=0)

    # Rushing stats
    rushing_attempts = Column(Integer, default=0)
    rushing_yards = Column(Float, default=0)
    rushing_tds = Column(Integer, default=0)

    # Receiving stats
    targets = Column(Integer, default=0)
    receptions = Column(Integer, default=0)
    receiving_yards = Column(Float, default=0)
    receiving_tds = Column(Integer, default=0)

    # Additional metrics
    snap_count = Column(Integer)
    target_share = Column(Float)  # Percentage of team targets

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    player = relationship("Player", back_populates="stats")
    game = relationship("Game", back_populates="player_stats")

    # Indexes
    __table_args__ = (
        Index('idx_player_game', 'player_id', 'game_id', unique=True),
    )


class Prop(Base):
    __tablename__ = "props"

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)
    prop_type = Column(Enum(PropType), nullable=False, index=True)

    # Line details
    line_value = Column(Float, nullable=False)
    over_odds = Column(Integer)  # American odds (e.g., -110)
    under_odds = Column(Integer)

    # Bookmaker info
    bookmaker = Column(String)

    # Timestamps
    fetched_at = Column(DateTime, default=datetime.utcnow, index=True)
    game_time = Column(DateTime, index=True)

    # Status
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    player = relationship("Player", back_populates="props")
    game = relationship("Game", back_populates="props")
    predictions = relationship("Prediction", back_populates="prop", cascade="all, delete-orphan")
    result = relationship("PropResult", back_populates="prop", uselist=False, cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index('idx_prop_player_game_type', 'player_id', 'game_id', 'prop_type'),
        Index('idx_prop_active_fetched', 'is_active', 'fetched_at'),
    )


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    prop_id = Column(Integer, ForeignKey("props.id"), nullable=False, index=True)

    # Prediction values
    predicted_value = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)  # 0-1 score
    edge_percentage = Column(Float, nullable=False, index=True)  # (Prediction - Line) / Line * 100

    # Prediction intervals
    lower_bound = Column(Float)  # 95% confidence interval lower
    upper_bound = Column(Float)  # 95% confidence interval upper

    # Model info
    model_version = Column(String)
    features_used = Column(Text)  # JSON string of features

    # Risk factors
    injury_risk = Column(Boolean, default=False)
    weather_risk = Column(Boolean, default=False)
    matchup_risk = Column(Boolean, default=False)

    # Recommendation
    is_recommended = Column(Boolean, default=False, index=True)
    recommendation_rank = Column(Integer)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    prop = relationship("Prop", back_populates="predictions")

    # Indexes
    __table_args__ = (
        Index('idx_prediction_recommended_edge', 'is_recommended', 'edge_percentage'),
    )


class PropResult(Base):
    __tablename__ = "prop_results"

    id = Column(Integer, primary_key=True, index=True)
    prop_id = Column(Integer, ForeignKey("props.id"), nullable=False, unique=True, index=True)

    # Actual result
    actual_value = Column(Float, nullable=False)
    hit_over = Column(Boolean, nullable=False)  # True if over hit, False if under hit

    # Prediction accuracy (if prediction existed)
    prediction_error = Column(Float)  # Absolute error
    prediction_correct = Column(Boolean)  # Was the over/under prediction correct

    recorded_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    prop = relationship("Prop", back_populates="result")


class DefenseRanking(Base):
    """Team defense rankings against different positions."""
    __tablename__ = "defense_rankings"

    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False, index=True)
    season = Column(Integer, nullable=False)
    week = Column(Integer, nullable=False)

    # Rankings vs positions (lower is better defense)
    rank_vs_qb = Column(Integer)
    rank_vs_rb = Column(Integer)
    rank_vs_wr = Column(Integer)
    rank_vs_te = Column(Integer)

    # Yards allowed per game
    pass_yards_allowed_avg = Column(Float)
    rush_yards_allowed_avg = Column(Float)

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Indexes
    __table_args__ = (
        Index('idx_defense_team_season_week', 'team_id', 'season', 'week', unique=True),
    )
