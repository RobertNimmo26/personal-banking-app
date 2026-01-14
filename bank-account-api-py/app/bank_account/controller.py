"""Bank account API controller."""

from fastapi import APIRouter, Depends, HTTPException, Response, status

from ..dependencies import get_bank_account_service
from ..exceptions import (
    AccountNotFoundException,
    InsufficientFundsException,
    InvalidTransactionException,
)
from ..schemas import (
    BankAccountCreate,
    BankAccountResponse,
    TotalBalanceResponse,
    TransactionHistoryResponse,
    TransactionResponse,
    TransferRequest,
    TransferResponse,
)
from .model import BankAccount
from .service import BankAccountService

router = APIRouter(prefix="/api/BankAccount", tags=["BankAccount"])


@router.get("", response_model=list[BankAccountResponse])
def get_all_accounts(service: BankAccountService = Depends(get_bank_account_service)):
    """Get all bank accounts."""
    accounts = service.get_all_accounts()
    return [
        BankAccountResponse(
            id=acc.id,
            accountNumber=acc.account_number,
            accountHolderName=acc.account_holder_name,
            balance=acc.balance,
        )
        for acc in accounts
    ]


@router.get("/search", response_model=list[BankAccountResponse])
def search_accounts(
    name: str = "", service: BankAccountService = Depends(get_bank_account_service)
):
    """Search for accounts by account holder name."""
    accounts = service.search_accounts(name)
    return [
        BankAccountResponse(
            id=acc.id,
            accountNumber=acc.account_number,
            accountHolderName=acc.account_holder_name,
            balance=acc.balance,
        )
        for acc in accounts
    ]


@router.get("/total-balance", response_model=TotalBalanceResponse)
def get_total_balance(service: BankAccountService = Depends(get_bank_account_service)):
    """Get the total balance across all accounts."""
    total = service.get_total_balance()
    return TotalBalanceResponse(totalBalance=total)


@router.get("/{id}", response_model=BankAccountResponse)
def get_account_by_id(id: int, service: BankAccountService = Depends(get_bank_account_service)):
    """Get a bank account by ID."""
    try:
        account = service.get_account_by_id(id)
        return BankAccountResponse(
            id=account.id,
            accountNumber=account.account_number,
            accountHolderName=account.account_holder_name,
            balance=account.balance,
        )
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_account(
    account: BankAccountCreate, service: BankAccountService = Depends(get_bank_account_service)
):
    """Create a new bank account."""
    bank_account = BankAccount(
        id=0,
        account_number=account.account_number,
        account_holder_name=account.account_holder_name,
        balance=account.balance,
    )
    service.create_account(bank_account)
    return None


@router.put("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def update_account(
    id: int,
    account: BankAccountCreate,
    service: BankAccountService = Depends(get_bank_account_service),
):
    """Update an existing bank account."""
    try:
        bank_account = BankAccount(
            id=id,
            account_number=account.account_number,
            account_holder_name=account.account_holder_name,
            balance=account.balance,
        )
        service.update_account(bank_account)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(id: int, service: BankAccountService = Depends(get_bank_account_service)):
    """Delete a bank account."""
    try:
        service.delete_account(id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post("/transfer", response_model=TransferResponse)
def transfer_funds(
    transfer: TransferRequest, service: BankAccountService = Depends(get_bank_account_service)
):
    """Transfer funds from one account to another."""
    try:
        service.transfer_funds(transfer.from_id, transfer.to_id, transfer.amount)
        return TransferResponse(
            message="Transfer successful",
            fromId=transfer.from_id,
            toId=transfer.to_id,
            amount=transfer.amount,
        )
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)
    except (InsufficientFundsException, InvalidTransactionException) as e:
        raise HTTPException(status_code=400, detail=e.message)


@router.get("/{id}/transactions", response_model=TransactionHistoryResponse)
def get_transactions(id: int, service: BankAccountService = Depends(get_bank_account_service)):
    """Get transaction history for a bank account."""
    try:
        # Verify account exists
        service.get_account_by_id(id)

        # Retrieve transactions
        transactions = service.get_transactions_for_account(id)

        return TransactionHistoryResponse(
            accountId=id,
            transactions=[
                TransactionResponse(
                    id=tx.id,
                    accountId=tx.account_id,
                    type=tx.type,
                    amount=tx.amount,
                    description=tx.description,
                    timestamp=tx.timestamp,
                    balanceAfter=tx.balance_after,
                    counterpartyAccountId=tx.counterparty_account_id,
                )
                for tx in transactions
            ],
        )
    except AccountNotFoundException as e:
        raise HTTPException(status_code=404, detail=e.message)
