from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from typing import List, Optional

from backend.app.db.base import get_db
from backend.app.db.models import Game, Team
from backend.app.models.schemas import GameWithTeams

router = APIRouter()


@router.get("/schedule", response_model=List[GameWithTeams])
async def get_schedule(
    week: Optional[int] = Query(None, description="Filter by week"),
    season: Optional[int] = Query(None, description="Filter by season"),
    team: Optional[str] = Query(None, description="Filter by team abbreviation"),
    upcoming_only: bool = Query(True, description="Only show upcoming games"),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """
    Get game schedule with optional filters.
    """

    # Base query
    query = db.query(Game)

    # Apply filters
    if upcoming_only:
        query = query.filter(Game.is_completed == False)

    if week:
        query = query.filter(Game.week == week)

    if season:
        query = query.filter(Game.season == season)

    if team:
        team_obj = db.query(Team).filter(Team.abbreviation == team.upper()).first()
        if team_obj:
            query = query.filter(
                (Game.home_team_id == team_obj.id) | (Game.away_team_id == team_obj.id)
            )

    # Order by game date
    query = query.order_by(Game.game_date.asc()).limit(limit)

    games = query.all()

    # Build response with team details
    result = []
    for game in games:
        home_team = db.query(Team).filter(Team.id == game.home_team_id).first()
        away_team = db.query(Team).filter(Team.id == game.away_team_id).first()

        result.append(
            GameWithTeams(
                id=game.id,
                home_team_id=game.home_team_id,
                away_team_id=game.away_team_id,
                game_date=game.game_date,
                week=game.week,
                season=game.season,
                venue=game.venue,
                weather_temp=game.weather_temp,
                weather_conditions=game.weather_conditions,
                is_completed=game.is_completed,
                home_team=home_team,
                away_team=away_team
            )
        )

    return result
