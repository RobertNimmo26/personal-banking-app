import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  IconButton,
  Chip,
  Skeleton,
  Alert,
  useTheme,
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import SavingsIcon from '@mui/icons-material/Savings';
import PageLayout from '../components/PageLayout';
import TransactionList from '../components/TransactionList';
import { accountColors } from '../theme';
import { fetchBankAccountById, BankAccount } from '../api/bankAccountApi';
import { fetchSavingsAccountById, SavingsAccount } from '../api/savingsAccountApi';
import { fetchTransactionHistory, Transaction } from '../api/transactionApi';

const AccountDetailPage: React.FC = () => {
  const { type, id } = useParams<{ type: string; id: string }>();
  const navigate = useNavigate();
  const theme = useTheme();
  const isDark = theme.palette.mode === 'dark';

  const [account, setAccount] = useState<BankAccount | SavingsAccount | null>(null);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingTransactions, setLoadingTransactions] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [transactionError, setTransactionError] = useState<string | null>(null);

  const isSavings = type === 'savings';
  const accountId = parseInt(id || '0', 10);

  useEffect(() => {
    const loadAccount = async () => {
      try {
        setLoading(true);
        setError(null);

        if (isSavings) {
          const data = await fetchSavingsAccountById(accountId);
          setAccount(data);
        } else {
          const data = await fetchBankAccountById(accountId);
          setAccount(data);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load account');
      } finally {
        setLoading(false);
      }
    };

    if (accountId) {
      loadAccount();
    }
  }, [accountId, isSavings]);

  useEffect(() => {
    const loadTransactions = async () => {
      if (!isSavings && accountId) {
        try {
          setLoadingTransactions(true);
          setTransactionError(null);
          const data = await fetchTransactionHistory(accountId);
          // Backend returns transactions sorted by timestamp descending (most recent first)
          setTransactions(data.transactions);
        } catch (err) {
          setTransactionError(err instanceof Error ? err.message : 'Failed to load transactions');
        } finally {
          setLoadingTransactions(false);
        }
      }
    };

    if (!isSavings && accountId) {
      loadTransactions();
    }
  }, [accountId, isSavings]);

  const formatBalance = (amount: number) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
    }).format(amount);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-GB', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
    });
  };

  const savingsAccount = account as SavingsAccount;
  const color = isSavings ? accountColors.savings : accountColors.bank;
  const Icon = isSavings ? SavingsIcon : AccountBalanceIcon;

  return (
    <PageLayout maxWidth="md">
      {/* Back button */}
      <Box sx={{ mb: 3, display: 'flex', alignItems: 'center', gap: 1 }}>
        <IconButton
          onClick={() => navigate('/')}
          aria-label="Back to accounts"
          sx={{
            color: isDark ? '#a0a4b8' : '#68717a',
            '&:hover': {
              color: 'text.primary',
              backgroundColor: isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(17, 18, 54, 0.04)',
            },
          }}
        >
          <ArrowBackIcon />
        </IconButton>
        <Typography variant="body2" sx={{ color: isDark ? '#a0a4b8' : '#68717a', fontWeight: 500 }}>
          Back to accounts
        </Typography>
      </Box>

      {loading ? (
        <Box>
          <Skeleton variant="rounded" height={180} sx={{ borderRadius: 3, mb: 3 }} />
          <Skeleton variant="text" width={200} height={32} sx={{ mb: 2 }} />
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} variant="rounded" height={72} sx={{ borderRadius: 2, mb: 1 }} />
          ))}
        </Box>
      ) : error ? (
        <Alert severity="error">
          {error}
        </Alert>
      ) : account ? (
        <>
          {/* Account Header Card */}
          <Box
            sx={{
              backgroundColor: isDark ? '#1a1a2e' : '#ffffff',
              borderRadius: 3,
              p: 3,
              mb: 3,
              boxShadow: isDark
                ? '0 1px 3px rgba(0, 0, 0, 0.3)'
                : '0 1px 3px rgba(17, 18, 54, 0.08)',
            }}
          >
            {/* Icon and type */}
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 3 }}>
              <Box
                sx={{
                  width: 48,
                  height: 48,
                  borderRadius: 2,
                  backgroundColor: color,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Icon sx={{ color: '#fff', fontSize: 24 }} />
              </Box>
              <Box>
                <Typography
                  variant="body2"
                  sx={{
                    color: isDark ? '#a0a4b8' : '#68717a',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em',
                    fontSize: '0.75rem',
                    fontWeight: 600,
                  }}
                >
                  {isSavings ? 'Savings Account' : 'Current Account'}
                </Typography>
                <Typography variant="h5" sx={{ fontWeight: 600, color: 'text.primary' }}>
                  {account.accountHolderName}
                </Typography>
              </Box>
            </Box>

            {/* Account number */}
            <Typography
              variant="body2"
              sx={{
                color: isDark ? '#a0a4b8' : '#68717a',
                fontFamily: 'monospace',
                mb: 2,
                fontSize: '0.875rem',
                fontWeight: 500,
              }}
            >
              Account: {account.accountNumber}
            </Typography>

            {/* Balance */}
            <Typography variant="h2" sx={{ fontWeight: 700, mb: 2, color: 'text.primary' }}>
              {formatBalance(account.balance)}
            </Typography>

            {/* Savings badges */}
            {isSavings && (
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                <Chip
                  label={`${savingsAccount.interestRate}% APY`}
                  size="small"
                  aria-label={`Annual percentage yield ${savingsAccount.interestRate} percent`}
                  sx={{
                    backgroundColor: isDark ? `${color}30` : `${color}20`,
                    color: isDark ? '#4a9ff5' : color,
                    fontWeight: 600,
                  }}
                />
                <Chip
                  label={savingsAccount.lastInterestDate
                    ? `Last interest: ${formatDate(savingsAccount.lastInterestDate)}`
                    : 'No interest applied yet'}
                  size="small"
                  sx={{
                    backgroundColor: savingsAccount.lastInterestDate
                      ? (isDark ? '#00a69830' : '#00a69820')
                      : (isDark ? '#ffb54d30' : '#ffb54d20'),
                    color: savingsAccount.lastInterestDate
                      ? (isDark ? '#33b8ac' : '#008577')
                      : (isDark ? '#ffc670' : '#996b2d'),
                    fontWeight: 600,
                  }}
                />
              </Box>
            )}
          </Box>

          {/* Transaction History */}
          <Box>
            <Typography variant="h6" sx={{ mb: 2, fontWeight: 600, color: 'text.primary' }}>
              Recent Activity
            </Typography>

            {loadingTransactions ? (
              <Box sx={{ backgroundColor: isDark ? '#1a1a2e' : '#ffffff', borderRadius: 3, p: 2 }}>
                {[1, 2, 3].map((i) => (
                  <Skeleton key={i} variant="rounded" height={56} sx={{ mb: 1, borderRadius: 2 }} />
                ))}
              </Box>
            ) : transactionError ? (
              <Alert severity="error">
                {transactionError}
              </Alert>
            ) : (
              <Box sx={{
                backgroundColor: isDark ? '#1a1a2e' : '#ffffff',
                borderRadius: 3,
                overflow: 'hidden',
                boxShadow: isDark
                  ? '0 1px 3px rgba(0, 0, 0, 0.3)'
                  : '0 1px 3px rgba(17, 18, 54, 0.08)'
              }}>
                <TransactionList transactions={transactions} />
              </Box>
            )}
          </Box>
        </>
      ) : null}
    </PageLayout>
  );
};

export default AccountDetailPage;
