/**
 * API client for transaction history operations.
 */

const API_BASE_URL = 'http://localhost:3000/api/BankAccount';

/**
 * Represents a single financial activity on a bank account.
 */
export interface Transaction {
  id: number;
  accountId: number;
  type: 'Opening' | 'Credit' | 'Debit' | 'Transfer-Out' | 'Transfer-In';
  amount: number;
  description: string;
  timestamp: string; // ISO 8601 format
  balanceAfter: number;
  counterpartyAccountId?: number; // Only present for Transfer-Out and Transfer-In
}

/**
 * Response structure for transaction history API endpoint.
 */
export interface TransactionHistoryResponse {
  accountId: number;
  transactions: Transaction[];
}

/**
 * Fetch transaction history for a bank account.
 * 
 * @param accountId - ID of the account to retrieve transactions for
 * @returns Promise resolving to TransactionHistoryResponse
 * @throws Error if the request fails or account not found
 */
export const fetchTransactionHistory = async (accountId: number): Promise<TransactionHistoryResponse> => {
  const response = await fetch(`${API_BASE_URL}/${accountId}/transactions`);
  
  if (!response.ok) {
    if (response.status === 404) {
      throw new Error(`Account with ID ${accountId} not found`);
    }
    throw new Error(`Failed to fetch transaction history: ${response.statusText}`);
  }
  
  const data: TransactionHistoryResponse = await response.json();
  return data;
};
