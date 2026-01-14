import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .bank_account.controller import router as bank_account_router
from .config import ENABLE_INTEREST_PROCESSING
from .database import close_db
from .savings_account.controller import router as savings_account_router
from .services.background_tasks import background_manager
from .services.data_initializer import data_initializer
from .total_balance.controller import router as total_balance_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle: startup and shutdown."""
    # Startup
    logger.info("Application startup initiated")
    data_initializer.initialize_all_data()

    if ENABLE_INTEREST_PROCESSING:
        background_manager.start_interest_processing()
        background_manager.process_interest_immediately()

    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("Application shutdown initiated")
    await background_manager.stop_all_tasks()
    close_db()
    logger.info("Application shutdown complete")


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bank_account_router)
app.include_router(savings_account_router)
app.include_router(total_balance_router)


@app.get("/")
def read_root():
    return {"message": "Bank Account API running on http://localhost:3000/api/BankAccount"}


if __name__ == "__main__":
    import uvicorn

    print("Bank Account API running on http://localhost:3000/api/BankAccount")
    uvicorn.run(app, host="0.0.0.0", port=3000)
