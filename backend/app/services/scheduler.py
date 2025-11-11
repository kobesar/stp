import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime

from backend.app.db.base import SessionLocal
from backend.app.services.data_collector import create_data_collector
from backend.app.services.predictor import create_predictor
from backend.app.core.config import settings

logger = logging.getLogger(__name__)


class DataUpdateScheduler:
    """Scheduler for periodic data updates."""

    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.is_running = False

    def start(self):
        """Start the scheduler."""
        if self.is_running:
            logger.warning("Scheduler already running")
            return

        # Schedule data updates every N hours
        self.scheduler.add_job(
            func=self.update_data_job,
            trigger=IntervalTrigger(hours=settings.DATA_UPDATE_INTERVAL_HOURS),
            id='data_update_job',
            name='Update NFL data and generate predictions',
            replace_existing=True
        )

        self.scheduler.start()
        self.is_running = True
        logger.info(f"Scheduler started - updates every {settings.DATA_UPDATE_INTERVAL_HOURS} hours")

    def stop(self):
        """Stop the scheduler."""
        if not self.is_running:
            return

        self.scheduler.shutdown()
        self.is_running = False
        logger.info("Scheduler stopped")

    def update_data_job(self):
        """
        Job function to update data and generate predictions.

        This is called by the scheduler at regular intervals.
        """
        logger.info(f"Starting scheduled data update at {datetime.now()}")

        db = SessionLocal()
        try:
            # 1. Collect data
            collector = create_data_collector(db)
            collector.update_all_data()

            # 2. Generate predictions
            predictor = create_predictor(db)
            predictor.generate_predictions_for_active_props()

            logger.info("Scheduled data update complete")

        except Exception as e:
            logger.error(f"Error in scheduled data update: {e}", exc_info=True)

        finally:
            db.close()

    def run_now(self):
        """Manually trigger a data update."""
        logger.info("Manually triggering data update")
        self.update_data_job()


# Global scheduler instance
_scheduler = None


def get_scheduler() -> DataUpdateScheduler:
    """Get or create the global scheduler instance."""
    global _scheduler
    if _scheduler is None:
        _scheduler = DataUpdateScheduler()
    return _scheduler


def start_scheduler():
    """Start the global scheduler."""
    scheduler = get_scheduler()
    scheduler.start()


def stop_scheduler():
    """Stop the global scheduler."""
    scheduler = get_scheduler()
    scheduler.stop()
