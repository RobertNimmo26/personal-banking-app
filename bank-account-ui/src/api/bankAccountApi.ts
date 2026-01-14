export interface BankAccount {
    id: number;
    accountNumber: string;
    accountHolderName: string;
    balance: number;
  }
  
  const API_BASE_URL = "http://localhost:3000/api/BankAccount"; 
  
  export const fetchBankAccounts = async (): Promise<BankAccount[]> => {
    const response = await fetch(API_BASE_URL);
    if (!response.ok) {
      throw new Error("Failed to fetch bank accounts");
    }
    return response.json();
  };

  export const searchBankAccounts = async (nameQuery: string): Promise<BankAccount[]> => {
    const response = await fetch(`${API_BASE_URL}/search?name=${encodeURIComponent(nameQuery)}`);
    if (!response.ok) {
      throw new Error("Failed to search bank accounts");
    }
    return response.json();
  };
export interface TotalBalances {
  totalBalance: number;
  bankAccountsTotal: number;
  savingsAccountsTotal: number;
}

export const fetchTotalBalances = async (): Promise<TotalBalances> => {
  const response = await fetch("http://localhost:3000/api/total-balance");
  if (!response.ok) {
    throw new Error("Failed to fetch total balances");
  }
  return response.json();
};

export const fetchBankAccountTotal = async (): Promise<{totalBalance: number}> => {
  const response = await fetch(`${API_BASE_URL}/total-balance`);
  if (!response.ok) {
    throw new Error("Failed to fetch bank account total");
  }
  return response.json();
};

export const fetchSavingsAccountTotal = async (): Promise<{totalBalance: number}> => {
  const response = await fetch("http://localhost:3000/api/SavingsAccount/total-balance");
  if (!response.ok) {
    throw new Error("Failed to fetch savings account total");
  }
  return response.json();
};

export interface CreateBankAccountRequest {
  accountNumber: string;
  accountHolderName: string;
  balance: number;
}

export interface TransferRequest {
  fromId: number;
  toId: number;
  amount: number;
}

export interface TransferResponse {
  message: string;
  fromId: number;
  toId: number;
  amount: number;
}

export const createBankAccount = async (account: CreateBankAccountRequest): Promise<void> => {
  const response = await fetch(API_BASE_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(account),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Failed to create bank account");
  }
};

export const transferFunds = async (transfer: TransferRequest): Promise<TransferResponse> => {
  const response = await fetch(`${API_BASE_URL}/transfer`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(transfer),
  });
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Failed to transfer funds");
  }
  return response.json();
};

export const fetchBankAccountById = async (id: number): Promise<BankAccount> => {
  const response = await fetch(`${API_BASE_URL}/${id}`);
  if (!response.ok) {
    throw new Error("Failed to fetch bank account");
  }
  return response.json();
};  