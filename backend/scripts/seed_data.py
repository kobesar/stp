"""
Seed database with sample data for testing and development.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from datetime import datetime, timedelta
from backend.app.db.base import SessionLocal, engine, Base
from backend.app.db.models import (
    Team, Player, Game, PlayerStats, Prop, Prediction,
    Position, PropType
)
from backend.app.services.data_collector import DataCollector

def seed_database():
    """Seed the database with sample data."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        print("Seeding teams...")
        collector = DataCollector(db)
        collector.fetch_teams()

        # Get some teams for sample data
        chiefs = db.query(Team).filter(Team.abbreviation == "KC").first()
        bills = db.query(Team).filter(Team.abbreviation == "BUF").first()

        if not chiefs or not bills:
            print("Teams not found, skipping player and game data")
            return

        print("Creating sample players...")
        # Sample QB
        mahomes = Player(
            name="Patrick Mahomes",
            position=Position.QB,
            team_id=chiefs.id,
            jersey_number=15,
            espn_id="3139477",
            active=True
        )

        # Sample RB
        allen = Player(
            name="Josh Allen",
            position=Position.QB,
            team_id=bills.id,
            jersey_number=17,
            espn_id="3918298",
            active=True
        )

        db.add(mahomes)
        db.add(allen)
        db.commit()
        db.refresh(mahomes)
        db.refresh(allen)

        print("Creating sample game...")
        # Sample upcoming game
        game_date = datetime.now() + timedelta(days=3)
        game = Game(
            home_team_id=chiefs.id,
            away_team_id=bills.id,
            game_date=game_date,
            week=10,
            season=2024,
            venue="Arrowhead Stadium",
            weather_temp=55.0,
            is_completed=False
        )
        db.add(game)
        db.commit()
        db.refresh(game)

        print("Creating sample props...")
        # Sample props
        prop1 = Prop(
            player_id=mahomes.id,
            game_id=game.id,
            prop_type=PropType.PASSING_YARDS,
            line_value=285.5,
            over_odds=-110,
            under_odds=-110,
            bookmaker="DraftKings",
            game_time=game_date,
            is_active=True
        )

        prop2 = Prop(
            player_id=allen.id,
            game_id=game.id,
            prop_type=PropType.PASSING_YARDS,
            line_value=255.5,
            over_odds=-110,
            under_odds=-110,
            bookmaker="DraftKings",
            game_time=game_date,
            is_active=True
        )

        db.add(prop1)
        db.add(prop2)
        db.commit()
        db.refresh(prop1)
        db.refresh(prop2)

        print("Creating sample predictions...")
        # Sample predictions
        pred1 = Prediction(
            prop_id=prop1.id,
            predicted_value=295.0,
            confidence_score=0.75,
            edge_percentage=3.32,
            lower_bound=265.0,
            upper_bound=325.0,
            model_version="1.0",
            is_recommended=True,
            recommendation_rank=1
        )

        pred2 = Prediction(
            prop_id=prop2.id,
            predicted_value=275.0,
            confidence_score=0.68,
            edge_percentage=7.63,
            lower_bound=245.0,
            upper_bound=305.0,
            model_version="1.0",
            is_recommended=True,
            recommendation_rank=2
        )

        db.add(pred1)
        db.add(pred2)
        db.commit()

        print("✅ Database seeded successfully!")
        print(f"   - Created {db.query(Team).count()} teams")
        print(f"   - Created {db.query(Player).count()} players")
        print(f"   - Created {db.query(Game).count()} games")
        print(f"   - Created {db.query(Prop).count()} props")
        print(f"   - Created {db.query(Prediction).count()} predictions")

    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
