"""Pydantic schemas for API request/response validation."""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


# Bank Account Schemas
class BankAccountBase(BaseModel):
    """Base schema for bank account data."""

    account_number: str = Field(alias="accountNumber")
    account_holder_name: str = Field(alias="accountHolderName")
    balance: float = 0.0

    model_config = ConfigDict(populate_by_name=True)


class BankAccountCreate(BankAccountBase):
    """Schema for creating a bank account."""

    pass


class BankAccountResponse(BankAccountBase):
    """Schema for bank account response."""

    id: int

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)


# Savings Account Schemas
class SavingsAccountBase(BankAccountBase):
    """Base schema for savings account data."""

    interest_rate: float = Field(default=0.05, alias="interestRate")


class SavingsAccountCreate(SavingsAccountBase):
    """Schema for creating a savings account."""

    pass


class SavingsAccountResponse(SavingsAccountBase):
    """Schema for savings account response."""

    id: int
    created_at: datetime = Field(alias="createdAt")
    last_interest_date: Optional[datetime] = Field(default=None, alias="lastInterestDate")

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)


# Transaction Schemas
class TransactionBase(BaseModel):
    """Base schema for transaction data."""

    type: Literal["Opening", "Credit", "Debit", "Transfer-Out", "Transfer-In"]
    amount: float
    description: str


class TransactionResponse(TransactionBase):
    """Schema for transaction response."""

    id: int
    account_id: int = Field(alias="accountId")
    timestamp: str
    balance_after: float = Field(alias="balanceAfter")
    counterparty_account_id: Optional[int] = Field(default=None, alias="counterpartyAccountId")

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)


class TransactionHistoryResponse(BaseModel):
    """Schema for transaction history response."""

    account_id: int = Field(alias="accountId")
    transactions: list[TransactionResponse]

    model_config = ConfigDict(populate_by_name=True)


# Transfer Schemas
class TransferRequest(BaseModel):
    """Schema for transfer request."""

    from_id: int = Field(alias="fromId")
    to_id: int = Field(alias="toId")
    amount: float

    model_config = ConfigDict(populate_by_name=True)


class TransferResponse(BaseModel):
    """Schema for transfer response."""

    message: str
    from_id: int = Field(alias="fromId")
    to_id: int = Field(alias="toId")
    amount: float

    model_config = ConfigDict(populate_by_name=True)


# Total Balance Schemas
class TotalBalanceResponse(BaseModel):
    """Schema for total balance response."""

    total_balance: float = Field(alias="totalBalance")

    model_config = ConfigDict(populate_by_name=True)


class CombinedBalanceResponse(BaseModel):
    """Schema for combined balance response."""

    total_balance: float = Field(alias="totalBalance")
    bank_accounts_total: float = Field(alias="bankAccountsTotal")
    savings_accounts_total: float = Field(alias="savingsAccountsTotal")

    model_config = ConfigDict(populate_by_name=True)
