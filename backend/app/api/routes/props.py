from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, asc
from typing import Optional, List

from backend.app.db.base import get_db
from backend.app.db.models import Prop, Player, Game, Team, Prediction
from backend.app.models.schemas import (
    PropWithDetails,
    Position,
    PropType
)

router = APIRouter()


@router.get("/upcoming", response_model=List[PropWithDetails])
async def get_upcoming_props(
    position: Optional[Position] = Query(None, description="Filter by player position"),
    team: Optional[str] = Query(None, description="Filter by team abbreviation"),
    prop_type: Optional[PropType] = Query(None, description="Filter by prop type"),
    search: Optional[str] = Query(None, description="Search player name"),
    sort_by: str = Query("edge", pattern="^(edge|confidence|time)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Get all upcoming props with optional filtering and sorting.
    """

    # Base query
    query = db.query(Prop).join(
        Player, Prop.player_id == Player.id
    ).join(
        Game, Prop.game_id == Game.id
    ).filter(
        and_(
            Prop.is_active == True,
            Player.active == True,
            Game.is_completed == False
        )
    )

    # Apply filters
    if position:
        query = query.filter(Player.position == position.value)

    if team:
        team_obj = db.query(Team).filter(Team.abbreviation == team.upper()).first()
        if team_obj:
            query = query.filter(Player.team_id == team_obj.id)

    if prop_type:
        query = query.filter(Prop.prop_type == prop_type.value)

    if search:
        query = query.filter(Player.name.ilike(f"%{search}%"))

    # Apply sorting
    if sort_by == "edge":
        # Join with predictions for edge sorting
        query = query.outerjoin(
            Prediction, Prop.id == Prediction.prop_id
        )
        order_col = Prediction.edge_percentage
    elif sort_by == "confidence":
        query = query.outerjoin(
            Prediction, Prop.id == Prediction.prop_id
        )
        order_col = Prediction.confidence_score
    else:  # time
        order_col = Prop.game_time

    if sort_order == "desc":
        query = query.order_by(desc(order_col))
    else:
        query = query.order_by(asc(order_col))

    # Apply pagination
    query = query.offset(offset).limit(limit)

    props = query.all()

    # Fetch related data and build response
    result = []
    for prop in props:
        player = db.query(Player).filter(Player.id == prop.player_id).first()
        game = db.query(Game).filter(Game.id == prop.game_id).first()

        if not player or not game:
            continue

        # Get teams
        home_team = db.query(Team).filter(Team.id == game.home_team_id).first()
        away_team = db.query(Team).filter(Team.id == game.away_team_id).first()

        result.append(
            PropWithDetails(
                id=prop.id,
                player_id=prop.player_id,
                game_id=prop.game_id,
                prop_type=prop.prop_type,
                line_value=prop.line_value,
                over_odds=prop.over_odds,
                under_odds=prop.under_odds,
                bookmaker=prop.bookmaker,
                fetched_at=prop.fetched_at,
                game_time=prop.game_time,
                is_active=prop.is_active,
                player=player,
                game={
                    **game.__dict__,
                    "home_team": home_team,
                    "away_team": away_team
                }
            )
        )

    return result
