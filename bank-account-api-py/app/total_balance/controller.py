"""Total balance API controller."""

from fastapi import APIRouter, Depends

from ..bank_account.service import BankAccountService
from ..dependencies import get_bank_account_service, get_savings_account_service
from ..savings_account.service import SavingsAccountService
from ..schemas import CombinedBalanceResponse

router = APIRouter()


@router.get("/api/total-balance", response_model=CombinedBalanceResponse)
def get_total_balance(
    bank_account_service: BankAccountService = Depends(get_bank_account_service),
    savings_account_service: SavingsAccountService = Depends(get_savings_account_service),
):
    """Get the total balance across all accounts combined."""
    bank_total = bank_account_service.get_total_balance()
    savings_total = savings_account_service.get_total_balance()

    return CombinedBalanceResponse(
        totalBalance=bank_total + savings_total,
        bankAccountsTotal=bank_total,
        savingsAccountsTotal=savings_total,
    )
