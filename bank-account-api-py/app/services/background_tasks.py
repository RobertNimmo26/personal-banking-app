"""Background task management for long-running processes."""

import asyncio
import logging
from typing import Optional

from app.config import INTEREST_CHECK_INTERVAL
from app.dependencies import get_savings_account_service

logger = logging.getLogger(__name__)


class BackgroundTaskManager:
    """Manages background tasks for the application."""

    def __init__(self):
        self._interest_task: Optional[asyncio.Task] = None
        self._savings_service = get_savings_account_service()

    async def _interest_processing_loop(self):
        """Background task that checks and applies interest to eligible accounts."""
        while True:
            try:
                processed = self._savings_service.process_eligible_interest()
                logger.info(f"Background task: Applied interest to {processed} account(s)")
            except Exception as e:
                logger.error(f"Background task error: {str(e)}", exc_info=True)

            await asyncio.sleep(INTEREST_CHECK_INTERVAL)

    def start_interest_processing(self):
        """Start the interest processing background task."""
        if self._interest_task is None or self._interest_task.done():
            self._interest_task = asyncio.create_task(self._interest_processing_loop())
            logger.info("Interest processing background task started")

    async def stop_all_tasks(self):
        """Stop all background tasks gracefully."""
        tasks_to_cancel = [task for task in [self._interest_task] if task and not task.done()]

        for task in tasks_to_cancel:
            task.cancel()

        if tasks_to_cancel:
            await asyncio.gather(*tasks_to_cancel, return_exceptions=True)
            logger.info(f"Stopped {len(tasks_to_cancel)} background task(s)")

    def process_interest_immediately(self) -> int:
        """Process interest for eligible accounts immediately."""
        processed = self._savings_service.process_eligible_interest()
        if processed > 0:
            logger.info(f"Immediate processing: Applied interest to {processed} account(s)")
        return processed


# Singleton instance
background_manager = BackgroundTaskManager()
