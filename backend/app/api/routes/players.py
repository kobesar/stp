from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc
from typing import List

from backend.app.db.base import get_db
from backend.app.db.models import (
    Player,
    Team,
    PlayerStats,
    Game,
    Prop,
    PropResult,
    Prediction
)
from backend.app.models.schemas import (
    PlayerWithTeam,
    PlayerDetail,
    PlayerPerformance,
    PropWithDetails
)

router = APIRouter()


@router.get("/{player_id}", response_model=PlayerWithTeam)
async def get_player(
    player_id: int = Path(..., description="Player ID"),
    db: Session = Depends(get_db)
):
    """Get player details."""

    player = db.query(Player).filter(Player.id == player_id).first()

    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    team = db.query(Team).filter(Team.id == player.team_id).first()

    return PlayerWithTeam(
        **player.__dict__,
        team=team
    )


@router.get("/{player_id}/history", response_model=PlayerDetail)
async def get_player_history(
    player_id: int = Path(..., description="Player ID"),
    db: Session = Depends(get_db)
):
    """
    Get player historical stats, recent performance, upcoming props, and hit rate.
    """

    player = db.query(Player).filter(Player.id == player_id).first()

    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    team = db.query(Team).filter(Team.id == player.team_id).first()

    # Get last 10 games
    recent_stats_query = db.query(
        PlayerStats,
        Game
    ).join(
        Game, PlayerStats.game_id == Game.id
    ).filter(
        and_(
            PlayerStats.player_id == player_id,
            Game.is_completed == True
        )
    ).order_by(
        desc(Game.game_date)
    ).limit(10)

    recent_stats_results = recent_stats_query.all()

    # Build recent performance
    recent_performance = []
    for stats, game in recent_stats_results:
        # Determine opponent
        if game.home_team_id == player.team_id:
            opponent_id = game.away_team_id
        else:
            opponent_id = game.home_team_id

        opponent = db.query(Team).filter(Team.id == opponent_id).first()

        recent_performance.append(
            PlayerPerformance(
                game_date=game.game_date,
                opponent=opponent.abbreviation if opponent else "UNK",
                passing_yards=stats.passing_yards,
                rushing_yards=stats.rushing_yards,
                receiving_yards=stats.receiving_yards,
                passing_tds=stats.passing_tds,
                rushing_tds=stats.rushing_tds,
                receiving_tds=stats.receiving_tds,
                receptions=stats.receptions
            )
        )

    # Get upcoming props
    upcoming_props = db.query(Prop).join(
        Game, Prop.game_id == Game.id
    ).filter(
        and_(
            Prop.player_id == player_id,
            Prop.is_active == True,
            Game.is_completed == False
        )
    ).all()

    # Build props with details
    props_with_details = []
    for prop in upcoming_props:
        game = db.query(Game).filter(Game.id == prop.game_id).first()
        home_team = db.query(Team).filter(Team.id == game.home_team_id).first()
        away_team = db.query(Team).filter(Team.id == game.away_team_id).first()

        props_with_details.append(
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

    # Calculate historical hit rate
    # Count props with results for this player
    total_props = db.query(func.count(PropResult.id)).join(
        Prop, PropResult.prop_id == Prop.id
    ).join(
        Prediction, Prop.id == Prediction.prop_id
    ).filter(
        and_(
            Prop.player_id == player_id,
            Prediction.is_recommended == True
        )
    ).scalar()

    if total_props and total_props > 0:
        correct_predictions = db.query(func.count(PropResult.id)).join(
            Prop, PropResult.prop_id == Prop.id
        ).join(
            Prediction, Prop.id == Prediction.prop_id
        ).filter(
            and_(
                Prop.player_id == player_id,
                Prediction.is_recommended == True,
                PropResult.prediction_correct == True
            )
        ).scalar()

        hit_rate = (correct_predictions / total_props) * 100 if total_props > 0 else None
    else:
        hit_rate = None

    # Calculate average edge
    avg_edge = db.query(func.avg(Prediction.edge_percentage)).join(
        Prop, Prediction.prop_id == Prop.id
    ).filter(
        and_(
            Prop.player_id == player_id,
            Prediction.is_recommended == True
        )
    ).scalar()

    return PlayerDetail(
        player=PlayerWithTeam(**player.__dict__, team=team),
        recent_stats=recent_performance,
        upcoming_props=props_with_details,
        historical_hit_rate=hit_rate,
        avg_edge=float(avg_edge) if avg_edge else None
    )
