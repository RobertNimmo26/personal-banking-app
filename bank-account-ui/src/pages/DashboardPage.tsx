import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Tabs,
  Tab,
  Skeleton,
  Alert,
  TextField,
  InputAdornment,
  Fab,
  useMediaQuery,
  useTheme,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import AddIcon from '@mui/icons-material/Add';
import SwapHorizIcon from '@mui/icons-material/SwapHoriz';
import PageLayout from '../components/PageLayout';
import AccountCard from '../components/AccountCard';
import TransferModal from '../components/TransferModal';
import CreateAccountModal from '../components/CreateAccountModal';
import { fetchBankAccounts, fetchTotalBalances, BankAccount, TotalBalances } from '../api/bankAccountApi';
import { fetchSavingsAccounts, SavingsAccount } from '../api/savingsAccountApi';

type TabValue = 'all' | 'bank' | 'savings';

const DashboardPage: React.FC = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));

  const [bankAccounts, setBankAccounts] = useState<BankAccount[]>([]);
  const [savingsAccounts, setSavingsAccounts] = useState<SavingsAccount[]>([]);
  const [totals, setTotals] = useState<TotalBalances | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<TabValue>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [transferModalOpen, setTransferModalOpen] = useState(false);
  const [createAccountModalOpen, setCreateAccountModalOpen] = useState(false);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [bankData, savingsData, totalsData] = await Promise.all([
        fetchBankAccounts(),
        fetchSavingsAccounts(),
        fetchTotalBalances(),
      ]);
      setBankAccounts(bankData);
      setSavingsAccounts(savingsData);
      setTotals(totalsData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load accounts');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const formatBalance = (amount: number) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
      minimumFractionDigits: 2,
    }).format(amount);
  };

  // Filter accounts based on search
  const filterAccounts = <T extends { accountHolderName: string }>(accounts: T[]): T[] => {
    if (!searchQuery) return accounts;
    return accounts.filter((acc) =>
      acc.accountHolderName.toLowerCase().includes(searchQuery.toLowerCase())
    );
  };

  const filteredBankAccounts = filterAccounts(bankAccounts);
  const filteredSavingsAccounts = filterAccounts(savingsAccounts);

  const displayedAccounts = {
    all: [
      ...filteredBankAccounts.map((acc) => ({ ...acc, type: 'bank' as const })),
      ...filteredSavingsAccounts.map((acc) => ({ ...acc, type: 'savings' as const })),
    ],
    bank: filteredBankAccounts.map((acc) => ({ ...acc, type: 'bank' as const })),
    savings: filteredSavingsAccounts.map((acc) => ({ ...acc, type: 'savings' as const })),
  };

  return (
    <PageLayout maxWidth="lg">
      {/* Total Balance Section */}
      {loading ? (
        <Box sx={{ mb: 4, pt: 2 }}>
          <Skeleton variant="text" width={120} height={24} sx={{ mb: 1 }} />
          <Skeleton variant="text" width={200} height={48} />
        </Box>
      ) : totals ? (
        <Box sx={{ mb: 4, pt: 2 }}>
          <Typography
            variant="body2"
            sx={{
              color: 'text.secondary',
              fontWeight: 500,
              mb: 0.5,
            }}
          >
            Total Balance
          </Typography>
          <Typography
            variant="h1"
            sx={{
              fontWeight: 700,
              fontSize: { xs: '2rem', sm: '2.5rem' },
              color: 'text.primary',
              mb: 2,
            }}
          >
            {formatBalance(totals.totalBalance)}
          </Typography>

          {/* Balance breakdown */}
          <Box sx={{ display: 'flex', gap: { xs: 3, sm: 4 }, flexWrap: 'wrap' }}>
            <Box>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                <Box
                  sx={{
                    width: 10,
                    height: 10,
                    borderRadius: '50%',
                    backgroundColor: '#0770e3',
                  }}
                />
                <Typography variant="body2" sx={{ color: 'text.secondary', fontSize: '0.8125rem' }}>
                  Current
                </Typography>
              </Box>
              <Typography variant="h5" sx={{ fontWeight: 600, color: 'text.primary' }}>
                {formatBalance(totals.bankAccountsTotal)}
              </Typography>
            </Box>
            <Box>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                <Box
                  sx={{
                    width: 10,
                    height: 10,
                    borderRadius: '50%',
                    backgroundColor: '#00a698',
                  }}
                />
                <Typography variant="body2" sx={{ color: 'text.secondary', fontSize: '0.8125rem' }}>
                  Savings
                </Typography>
              </Box>
              <Typography variant="h5" sx={{ fontWeight: 600, color: 'text.primary' }}>
                {formatBalance(totals.savingsAccountsTotal)}
              </Typography>
            </Box>
          </Box>
        </Box>
      ) : null}

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Search */}
      <TextField
        label="Search accounts"
        placeholder="Search by account holder name..."
        value={searchQuery}
        onChange={(e) => setSearchQuery(e.target.value)}
        size="small"
        fullWidth
        sx={{
          mb: 3,
          maxWidth: 400,
          '& .MuiOutlinedInput-root': {
            backgroundColor: '#ffffff',
          },
        }}
        InputProps={{
          startAdornment: (
            <InputAdornment position="start">
              <SearchIcon sx={{ color: 'text.secondary', fontSize: 20 }} />
            </InputAdornment>
          ),
        }}
      />

      {/* Tabs */}
      <Box sx={{ mb: 3 }}>
        <Tabs
          value={activeTab}
          onChange={(_, value) => setActiveTab(value)}
          aria-label="Account type filter"
          sx={{
            minHeight: 40,
            '& .MuiTab-root': {
              minHeight: 40,
              px: 2,
              color: 'text.secondary',
              '&.Mui-selected': {
                color: 'primary.main',
              },
            },
          }}
        >
          <Tab value="all" label={`All (${bankAccounts.length + savingsAccounts.length})`} />
          <Tab value="bank" label={`Current (${bankAccounts.length})`} />
          <Tab value="savings" label={`Savings (${savingsAccounts.length})`} />
        </Tabs>
      </Box>

      {/* Screen reader announcement for tab changes */}
      <Box
        role="status"
        aria-live="polite"
        aria-atomic="true"
        sx={{
          position: 'absolute',
          left: -10000,
          width: 1,
          height: 1,
          overflow: 'hidden',
        }}
      >
        {activeTab === 'all' ? 'Showing all accounts' :
         activeTab === 'bank' ? 'Showing current accounts' :
         'Showing savings accounts'}
      </Box>

      {/* Account Cards Grid */}
      {loading ? (
        <Box
          sx={{
            display: 'grid',
            gridTemplateColumns: {
              xs: '1fr',
              sm: 'repeat(2, 1fr)',
              md: 'repeat(3, 1fr)',
            },
            gap: 2,
          }}
        >
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <Skeleton key={i} variant="rounded" height={160} sx={{ borderRadius: 3 }} />
          ))}
        </Box>
      ) : (
        <Box
          sx={{
            display: 'grid',
            gridTemplateColumns: {
              xs: '1fr',
              sm: 'repeat(2, 1fr)',
              md: 'repeat(3, 1fr)',
            },
            gap: 2,
            pb: 12, // Space for FABs
          }}
        >
          {displayedAccounts[activeTab].length === 0 ? (
            <Box
              sx={{
                gridColumn: '1 / -1',
                textAlign: 'center',
                py: 8,
              }}
            >
              <Typography variant="h6" sx={{ color: 'text.secondary', mb: 1 }}>
                No accounts found
              </Typography>
              <Typography variant="body2" sx={{ color: 'text.secondary' }}>
                {searchQuery ? 'Try a different search term' : 'Create your first account to get started'}
              </Typography>
            </Box>
          ) : (
            displayedAccounts[activeTab].map((account) => (
              <AccountCard
                key={`${account.type}-${account.id}`}
                id={account.id}
                accountNumber={account.accountNumber}
                accountHolderName={account.accountHolderName}
                balance={account.balance}
                type={account.type}
                interestRate={account.type === 'savings' ? (account as SavingsAccount).interestRate : undefined}
                interestApplied={account.type === 'savings' ? (account as SavingsAccount).interestApplied : undefined}
              />
            ))
          )}
        </Box>
      )}

      {/* Floating Action Buttons */}
      <Box
        sx={{
          position: 'fixed',
          bottom: { xs: 24, sm: 32 },
          right: { xs: 16, sm: 32 },
          display: 'flex',
          flexDirection: 'column',
          gap: 1.5,
        }}
      >
        <Fab
          size={isMobile ? 'medium' : 'large'}
          onClick={() => setTransferModalOpen(true)}
          aria-label="Transfer funds between accounts"
          sx={{
            backgroundColor: '#ffffff',
            color: '#0770e3',
            boxShadow: '0 2px 12px rgba(17, 18, 54, 0.15)',
            '&:hover': {
              backgroundColor: '#f8f9fa',
            },
          }}
        >
          <SwapHorizIcon />
        </Fab>
        <Fab
          size={isMobile ? 'medium' : 'large'}
          color="primary"
          onClick={() => setCreateAccountModalOpen(true)}
          aria-label="Create new account"
          sx={{
            boxShadow: '0 4px 12px rgba(7, 112, 227, 0.3)',
          }}
        >
          <AddIcon />
        </Fab>
      </Box>

      {/* Modals */}
      <CreateAccountModal
        open={createAccountModalOpen}
        onClose={() => setCreateAccountModalOpen(false)}
        onAccountCreated={loadData}
      />
      <TransferModal
        open={transferModalOpen}
        onClose={() => setTransferModalOpen(false)}
        accounts={bankAccounts}
        onTransferComplete={loadData}
      />
    </PageLayout>
  );
};

export default DashboardPage;
