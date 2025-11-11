import logging
import pickle
import os
from typing import Dict, Optional, Tuple
import numpy as np
from sqlalchemy.orm import Session

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    logging.warning("XGBoost not available, using fallback predictions")

from backend.app.db.models import Prop, Prediction, PropType
from backend.app.services.feature_engineering import FeatureEngineer
from backend.app.core.config import settings

logger = logging.getLogger(__name__)


class Predictor:
    """Service for making prop predictions using ML models."""

    def __init__(self, db: Session):
        self.db = db
        self.feature_engineer = FeatureEngineer(db)
        self.models = {}
        self.model_dir = "/app/models"

        # Ensure model directory exists
        os.makedirs(self.model_dir, exist_ok=True)

        # Load models if available
        self._load_models()

    def _load_models(self):
        """Load trained models from disk."""
        for prop_type in PropType:
            model_path = os.path.join(self.model_dir, f"{prop_type.value}_model.pkl")
            if os.path.exists(model_path):
                try:
                    with open(model_path, 'rb') as f:
                        self.models[prop_type] = pickle.load(f)
                    logger.info(f"Loaded model for {prop_type.value}")
                except Exception as e:
                    logger.error(f"Error loading model for {prop_type.value}: {e}")

    def predict_prop(self, prop: Prop) -> Optional[Prediction]:
        """
        Generate prediction for a prop.

        Returns Prediction object or None if prediction cannot be made.
        """
        try:
            # Build features
            features = self.feature_engineer.build_features_for_prop(prop)

            if not features:
                logger.warning(f"Could not build features for prop {prop.id}")
                return None

            # Get model for this prop type
            model = self.models.get(prop.prop_type)

            if model and XGBOOST_AVAILABLE:
                # Use trained model
                predicted_value, confidence, lower, upper = self._predict_with_model(
                    model, features
                )
            else:
                # Use fallback heuristic prediction
                predicted_value, confidence, lower, upper = self._fallback_prediction(
                    features, prop
                )

            # Calculate edge
            edge_percentage = ((predicted_value - prop.line_value) / prop.line_value) * 100

            # Determine if recommended
            is_recommended = (
                confidence >= settings.MIN_CONFIDENCE_SCORE and
                abs(edge_percentage) >= settings.MIN_EDGE_PERCENTAGE
            )

            # Check risk factors
            injury_risk = False  # Would check injury reports
            weather_risk = features.get('weather_risk', 0) == 1
            matchup_risk = features.get('opponent_def_rank', 16) <= 5  # Top 5 defense

            # Create prediction
            prediction = Prediction(
                prop_id=prop.id,
                predicted_value=predicted_value,
                confidence_score=confidence,
                edge_percentage=edge_percentage,
                lower_bound=lower,
                upper_bound=upper,
                model_version=settings.MODEL_VERSION,
                features_used=str(list(features.keys())),
                injury_risk=injury_risk,
                weather_risk=weather_risk,
                matchup_risk=matchup_risk,
                is_recommended=is_recommended
            )

            return prediction

        except Exception as e:
            logger.error(f"Error predicting prop {prop.id}: {e}", exc_info=True)
            return None

    def _predict_with_model(
        self,
        model: xgb.XGBRegressor,
        features: Dict
    ) -> Tuple[float, float, float, float]:
        """
        Make prediction using trained XGBoost model.

        Returns: (predicted_value, confidence, lower_bound, upper_bound)
        """
        # Convert features to array (must match training feature order)
        feature_values = []
        for key in sorted(features.keys()):
            val = features[key]
            if val is None:
                val = 0  # Handle missing values
            feature_values.append(val)

        X = np.array(feature_values).reshape(1, -1)

        # Make prediction
        predicted_value = float(model.predict(X)[0])

        # Estimate confidence based on consistency and sample size
        consistency_std = features.get('consistency_std', 50)
        confidence = self._calculate_confidence(consistency_std, predicted_value)

        # Calculate prediction interval (simplified)
        # In production, use quantile regression or bootstrapping
        std_error = consistency_std * 0.5
        lower_bound = predicted_value - 1.96 * std_error
        upper_bound = predicted_value + 1.96 * std_error

        return predicted_value, confidence, lower_bound, upper_bound

    def _fallback_prediction(
        self,
        features: Dict,
        prop: Prop
    ) -> Tuple[float, float, float, float]:
        """
        Fallback heuristic prediction when no trained model available.

        Uses recent averages with adjustments for opponent, home/away, etc.
        """
        # Get base prediction from rolling averages
        # Prefer shorter window (more recent data)
        base_pred = None
        for window in [3, 5, 10]:
            key = f'avg_{self._get_stat_name(prop.prop_type)}_{window}games'
            if key in features and features[key] is not None:
                base_pred = features[key]
                break

        if base_pred is None:
            # Use line value as fallback
            base_pred = prop.line_value

        # Apply adjustments
        adjusted_pred = base_pred

        # Home/away adjustment
        if features.get('is_home_game') == 1:
            adjusted_pred *= 1.05  # 5% boost for home games

        # Opponent defense adjustment
        opp_rank = features.get('opponent_def_rank', 16)
        if opp_rank <= 5:
            adjusted_pred *= 0.90  # -10% vs top 5 defense
        elif opp_rank >= 28:
            adjusted_pred *= 1.10  # +10% vs bottom 5 defense

        # Weather adjustment
        if features.get('weather_risk') == 1:
            adjusted_pred *= 0.92  # -8% in bad weather

        # Calculate confidence based on consistency
        consistency_std = features.get('consistency_std', 50)
        confidence = self._calculate_confidence(consistency_std, adjusted_pred)

        # Prediction intervals
        std_error = consistency_std * 0.6
        lower_bound = adjusted_pred - 1.96 * std_error
        upper_bound = adjusted_pred + 1.96 * std_error

        return adjusted_pred, confidence, lower_bound, upper_bound

    def _calculate_confidence(self, consistency_std: float, predicted_value: float) -> float:
        """
        Calculate confidence score based on consistency.

        Lower std = higher confidence. Normalize to 0-1 scale.
        """
        if predicted_value == 0:
            return 0.5

        # Coefficient of variation
        cv = consistency_std / predicted_value if predicted_value > 0 else 1.0

        # Map CV to confidence (lower CV = higher confidence)
        # CV < 0.2 -> confidence > 0.8
        # CV > 0.8 -> confidence < 0.5
        confidence = max(0.3, min(0.95, 1.0 - cv))

        return confidence

    def _get_stat_name(self, prop_type: PropType) -> str:
        """Map prop type to stat column name."""
        mapping = {
            PropType.PASSING_YARDS: 'passing_yards',
            PropType.PASSING_TDS: 'passing_tds',
            PropType.RUSHING_YARDS: 'rushing_yards',
            PropType.RUSHING_TDS: 'rushing_tds',
            PropType.RECEIVING_YARDS: 'receiving_yards',
            PropType.RECEIVING_TDS: 'receiving_tds',
            PropType.RECEPTIONS: 'receptions',
        }
        return mapping.get(prop_type, 'unknown')

    def generate_predictions_for_active_props(self):
        """
        Generate predictions for all active props without predictions.

        This should be called after updating prop lines.
        """
        logger.info("Generating predictions for active props...")

        # Get active props without predictions
        props = self.db.query(Prop).outerjoin(
            Prediction, Prop.id == Prediction.prop_id
        ).filter(
            Prop.is_active == True,
            Prediction.id == None
        ).all()

        logger.info(f"Found {len(props)} props needing predictions")

        predictions_created = 0
        for prop in props:
            prediction = self.predict_prop(prop)
            if prediction:
                self.db.add(prediction)
                predictions_created += 1

        self.db.commit()

        # Rank recommendations
        self._rank_recommendations()

        logger.info(f"Created {predictions_created} predictions")

    def _rank_recommendations(self):
        """
        Rank recommended predictions by Edge % × Confidence Score.
        """
        # Get all recommended predictions
        predictions = self.db.query(Prediction).filter(
            Prediction.is_recommended == True
        ).all()

        # Calculate score and sort
        scored_predictions = []
        for pred in predictions:
            score = abs(pred.edge_percentage) * pred.confidence_score
            scored_predictions.append((score, pred))

        scored_predictions.sort(key=lambda x: x[0], reverse=True)

        # Assign ranks
        for rank, (score, pred) in enumerate(scored_predictions, start=1):
            pred.recommendation_rank = rank

        self.db.commit()
        logger.info(f"Ranked {len(scored_predictions)} recommendations")


def create_predictor(db: Session) -> Predictor:
    """Factory function to create a Predictor instance."""
    return Predictor(db)
