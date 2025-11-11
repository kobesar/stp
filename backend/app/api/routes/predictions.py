from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from backend.app.db.base import get_db
from backend.app.db.models import Prediction, Prop, Player, Game, Team
from backend.app.models.schemas import PredictionDetail

router = APIRouter()


@router.get("/{prop_id}", response_model=PredictionDetail)
async def get_prediction_detail(
    prop_id: int = Path(..., description="Prop ID"),
    db: Session = Depends(get_db)
):
    """
    Get detailed prediction breakdown for a specific prop.
    """

    # Get prediction
    prediction = db.query(Prediction).filter(Prediction.prop_id == prop_id).first()

    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found for this prop")

    # Get prop with details
    prop = db.query(Prop).filter(Prop.id == prop_id).first()

    if not prop:
        raise HTTPException(status_code=404, detail="Prop not found")

    # Get related data
    player = db.query(Player).filter(Player.id == prop.player_id).first()
    game = db.query(Game).filter(Game.id == prop.game_id).first()
    home_team = db.query(Team).filter(Team.id == game.home_team_id).first()
    away_team = db.query(Team).filter(Team.id == game.away_team_id).first()

    # Build response
    return PredictionDetail(
        id=prediction.id,
        prop_id=prediction.prop_id,
        predicted_value=prediction.predicted_value,
        confidence_score=prediction.confidence_score,
        edge_percentage=prediction.edge_percentage,
        lower_bound=prediction.lower_bound,
        upper_bound=prediction.upper_bound,
        model_version=prediction.model_version,
        injury_risk=prediction.injury_risk,
        weather_risk=prediction.weather_risk,
        is_recommended=prediction.is_recommended,
        created_at=prediction.created_at,
        prop={
            **prop.__dict__,
            "player": player,
            "game": {
                **game.__dict__,
                "home_team": home_team,
                "away_team": away_team
            }
        }
    )
