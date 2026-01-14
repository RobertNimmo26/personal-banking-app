export interface SavingsAccount {
  id: number;
  accountNumber: string;
  accountHolderName: string;
  balance: number;
  interestRate: number;
  createdAt: string;
  lastInterestDate: string | null;
}

const API_BASE_URL = "http://localhost:3000/api/SavingsAccount";

export const fetchSavingsAccounts = async (): Promise<SavingsAccount[]> => {
  const response = await fetch(API_BASE_URL);
  if (!response.ok) {
    throw new Error("Failed to fetch savings accounts");
  }
  return response.json();
};

export const fetchSavingsAccountById = async (id: number): Promise<SavingsAccount> => {
  const response = await fetch(`${API_BASE_URL}/${id}`);
  if (!response.ok) {
    throw new Error("Failed to fetch savings account");
  }
  return response.json();
};

export const createSavingsAccount = async (account: Omit<SavingsAccount, 'id'>): Promise<void> => {
  const response = await fetch(API_BASE_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(account),
  });
  if (!response.ok) {
    throw new Error("Failed to create savings account");
  }
};
