"""Handles application data initialization on startup."""

import logging

from app.config import DATABASE_PATH, SEED_DATA_ON_EMPTY
from app.database import get_db, init_db, is_database_empty
from app.services.populate_data import populate_account_data, populate_savings_account_data

logger = logging.getLogger(__name__)


class DataInitializer:
    """Manages initialization of application data."""

    @staticmethod
    def initialize_database(db_path: str = None):
        """Initialize the database connection and schema.

        Args:
            db_path: Path to database file. Uses config default if None.
        """
        path = db_path or DATABASE_PATH
        logger.info(f"Initializing database at: {path}")
        init_db(path)
        logger.info("Database schema initialized")

    @staticmethod
    def initialize_all_data(db_path: str = None):
        """Initialize database and seed if empty.

        Args:
            db_path: Path to database file. Uses config default if None.
        """
        logger.info("Initializing application data...")

        # Initialize database first
        DataInitializer.initialize_database(db_path)

        # Check if seeding is needed
        db = get_db()
        if SEED_DATA_ON_EMPTY and is_database_empty(db.get_connection()):
            logger.info("Database is empty, seeding with sample data...")
            populate_account_data()
            populate_savings_account_data()
            logger.info("Database seeding complete")
        else:
            logger.info("Database already contains data, skipping seed")

        logger.info("Application data initialization complete")


# Singleton instance
data_initializer = DataInitializer()
