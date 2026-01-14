"""Savings account API controller."""

from fastapi import APIRouter, Depends, HTTPException, Response, status

from ..dependencies import get_savings_account_service
from ..exceptions import AccountNotFoundException
from ..schemas import (
    SavingsAccountCreate,
    SavingsAccountResponse,
    TotalBalanceResponse,
)
from .model import SavingsAccount
from .service import SavingsAccountService

router = APIRouter(prefix="/api/SavingsAccount", tags=["SavingsAccount"])


@router.get("", response_model=list[SavingsAccountResponse])
def get_all_accounts(service: SavingsAccountService = Depends(get_savings_account_service)):
    """Get all savings accounts."""
    accounts = service.get_all_accounts()
    return [
        SavingsAccountResponse(
            id=acc.id,
            accountNumber=acc.account_number,
            accountHolderName=acc.account_holder_name,
            balance=acc.balance,
            interestRate=acc.interest_rate,
            createdAt=acc.created_at,
            lastInterestDate=acc.last_interest_date,
        )
        for acc in accounts
    ]


@router.get("/total-balance", response_model=TotalBalanceResponse)
def get_total_balance(service: SavingsAccountService = Depends(get_savings_account_service)):
    """Get the total balance across all savings accounts."""
    total = service.get_total_balance()
    return TotalBalanceResponse(totalBalance=total)


@router.get("/{id}", response_model=SavingsAccountResponse)
def get_account_by_id(
    id: int, service: SavingsAccountService = Depends(get_savings_account_service)
):
    """Get a savings account by ID."""
    try:
        account = service.get_account_by_id(id)
        return SavingsAccountResponse(
            id=account.id,
            accountNumber=account.account_number,
            accountHolderName=account.account_holder_name,
            balance=account.balance,
            interestRate=account.interest_rate,
            createdAt=account.created_at,
            lastInterestDate=account.last_interest_date,
        )
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_account(
    account: SavingsAccountCreate,
    service: SavingsAccountService = Depends(get_savings_account_service),
):
    """Create a new savings account."""
    savings_account = SavingsAccount(
        id=0,
        account_number=account.account_number,
        account_holder_name=account.account_holder_name,
        balance=account.balance,
        interest_rate=account.interest_rate,
    )
    service.create_account(savings_account)
    return None


@router.put("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def update_account(
    id: int,
    account: SavingsAccountCreate,
    service: SavingsAccountService = Depends(get_savings_account_service),
):
    """Update an existing savings account."""
    try:
        existing = service.get_account_by_id(id)
        existing.account_number = account.account_number
        existing.account_holder_name = account.account_holder_name
        existing.balance = account.balance
        existing.interest_rate = account.interest_rate
        service.update_account(existing)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(id: int, service: SavingsAccountService = Depends(get_savings_account_service)):
    """Delete a savings account."""
    try:
        service.delete_account(id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)
