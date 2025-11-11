from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional
import redis
import json

from backend.app.db.base import get_db
from backend.app.db.models import Prediction, Prop, Player, Game, Team
from backend.app.models.schemas import (
    RecommendationsResponse,
    RecommendationCard,
    Position,
    PropType
)
from backend.app.core.config import settings

router = APIRouter()


def get_redis_client():
    """Get Redis client."""
    return redis.from_url(settings.REDIS_URL)


@router.get("/recommendations", response_model=RecommendationsResponse)
async def get_recommendations(
    position: Optional[Position] = Query(None, description="Filter by player position"),
    team: Optional[str] = Query(None, description="Filter by team abbreviation"),
    prop_type: Optional[PropType] = Query(None, description="Filter by prop type"),
    min_edge: Optional[float] = Query(None, description="Minimum edge percentage"),
    min_confidence: Optional[float] = Query(None, description="Minimum confidence score"),
    limit: int = Query(5, ge=1, le=50, description="Number of recommendations to return"),
    db: Session = Depends(get_db)
):
    """
    Get top recommended props based on edge and confidence.

    Returns props ranked by (Edge % × Confidence Score).
    """

    # Build cache key
    cache_key = f"recommendations:{position}:{team}:{prop_type}:{min_edge}:{min_confidence}:{limit}"

    # Try to get from cache
    try:
        r = get_redis_client()
        cached = r.get(cache_key)
        if cached:
            return RecommendationsResponse(**json.loads(cached))
    except Exception:
        pass  # Continue without cache

    # Query database
    query = db.query(
        Prediction,
        Prop,
        Player,
        Game,
        Team.c.abbreviation.label("team_abbr"),
        Team.c.abbreviation.label("opp_abbr")
    ).join(
        Prop, Prediction.prop_id == Prop.id
    ).join(
        Player, Prop.player_id == Player.id
    ).join(
        Game, Prop.game_id == Game.id
    ).join(
        Team, Player.team_id == Team.id, isouter=True
    ).filter(
        and_(
            Prediction.is_recommended == True,
            Prop.is_active == True,
            Player.active == True
        )
    )

    # Apply filters
    if position:
        query = query.filter(Player.position == position.value)

    if team:
        query = query.filter(Team.c.abbreviation == team.upper())

    if prop_type:
        query = query.filter(Prop.prop_type == prop_type.value)

    if min_edge:
        query = query.filter(Prediction.edge_percentage >= min_edge)

    if min_confidence:
        query = query.filter(Prediction.confidence_score >= min_confidence)

    # Order by recommendation rank
    query = query.order_by(
        Prediction.recommendation_rank.asc()
    ).limit(limit)

    results = query.all()

    # Build response
    recommendations = []
    for pred, prop, player, game, team_abbr, opp_abbr in results:
        # Determine opponent
        if game.home_team_id == player.team_id:
            opponent_id = game.away_team_id
        else:
            opponent_id = game.home_team_id

        opponent = db.query(Team).filter(Team.id == opponent_id).first()

        recommendations.append(
            RecommendationCard(
                prop_id=prop.id,
                player_name=player.name,
                player_position=player.position,
                team_abbreviation=team_abbr or "UNK",
                opponent_abbreviation=opponent.abbreviation if opponent else "UNK",
                prop_type=prop.prop_type,
                line_value=prop.line_value,
                predicted_value=pred.predicted_value,
                edge_percentage=pred.edge_percentage,
                confidence_score=pred.confidence_score,
                game_date=game.game_date,
                over_odds=prop.over_odds,
                under_odds=prop.under_odds,
                injury_risk=pred.injury_risk,
                weather_risk=pred.weather_risk
            )
        )

    response = RecommendationsResponse(
        recommendations=recommendations,
        total_count=len(recommendations),
        filters_applied={
            "position": position.value if position else None,
            "team": team,
            "prop_type": prop_type.value if prop_type else None,
            "min_edge": min_edge,
            "min_confidence": min_confidence
        }
    )

    # Cache the response
    try:
        r.setex(cache_key, settings.CACHE_TTL, json.dumps(response.model_dump(), default=str))
    except Exception:
        pass  # Continue without caching

    return response
