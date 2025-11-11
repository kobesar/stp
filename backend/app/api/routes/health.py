from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import redis

from backend.app.db.base import get_db
from backend.app.core.config import settings
from backend.app.models.schemas import HealthCheck

router = APIRouter()


@router.get("/health", response_model=HealthCheck)
async def health_check(db: Session = Depends(get_db)):
    """Check health of all services."""

    # Check database
    try:
        db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    # Check Redis
    try:
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        redis_status = "healthy"
    except Exception as e:
        redis_status = f"unhealthy: {str(e)}"

    overall_status = "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded"

    return HealthCheck(
        status=overall_status,
        version=settings.VERSION,
        database=db_status,
        redis=redis_status
    )
