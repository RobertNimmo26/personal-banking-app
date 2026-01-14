"""Application configuration settings."""

import os
from typing import Final

# Database configuration
DATABASE_PATH: Final[str] = os.getenv("DATABASE_PATH", "bank_accounts.db")
SEED_DATA_ON_EMPTY: Final[bool] = os.getenv("SEED_DATA_ON_EMPTY", "true").lower() == "true"

# Background task intervals (in seconds)
INTEREST_CHECK_INTERVAL: Final[int] = int(os.getenv("INTEREST_CHECK_INTERVAL", "3600"))

# Feature flags
ENABLE_INTEREST_PROCESSING: Final[bool] = (
    os.getenv("ENABLE_INTEREST_PROCESSING", "true").lower() == "true"
)
