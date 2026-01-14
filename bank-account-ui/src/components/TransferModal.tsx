import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Box,
  Typography,
  Alert,
  CircularProgress,
  InputAdornment,
  IconButton,
  useTheme,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import SwapVertIcon from '@mui/icons-material/SwapVert';
import { BankAccount, transferFunds } from '../api/bankAccountApi';

interface TransferModalProps {
  open: boolean;
  onClose: () => void;
  accounts: BankAccount[];
  onTransferComplete: () => void;
}

const TransferModal: React.FC<TransferModalProps> = ({
  open,
  onClose,
  accounts,
  onTransferComplete,
}) => {
  const theme = useTheme();
  const isDark = theme.palette.mode === 'dark';

  const [fromAccountId, setFromAccountId] = useState<number | ''>('');
  const [toAccountId, setToAccountId] = useState<number | ''>('');
  const [amount, setAmount] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (!open) {
      setFromAccountId('');
      setToAccountId('');
      setAmount('');
      setError(null);
      setSuccess(false);
    }
  }, [open]);

  const fromAccount = accounts.find((a) => a.id === fromAccountId);
  const toAccount = accounts.find((a) => a.id === toAccountId);
  const amountValue = parseFloat(amount) || 0;

  const isValid =
    fromAccountId !== '' &&
    toAccountId !== '' &&
    fromAccountId !== toAccountId &&
    amountValue > 0 &&
    fromAccount &&
    amountValue <= fromAccount.balance;

  const formatBalance = (bal: number) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
    }).format(bal);
  };

  const handleSwapAccounts = () => {
    const temp = fromAccountId;
    setFromAccountId(toAccountId);
    setToAccountId(temp);
  };

  const handleTransfer = async () => {
    if (!isValid || typeof fromAccountId !== 'number' || typeof toAccountId !== 'number') return;

    setLoading(true);
    setError(null);

    try {
      await transferFunds({
        fromId: fromAccountId,
        toId: toAccountId,
        amount: amountValue,
      });
      setSuccess(true);
      setTimeout(() => {
        onTransferComplete();
        onClose();
      }, 1000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Transfer failed');
    } finally {
      setLoading(false);
    }
  };

  // Common styles for form controls in dark mode
  const formControlStyles = {
    '& .MuiInputLabel-root': {
      color: isDark ? '#a0a4b8' : '#68717a',
      '&.Mui-focused': {
        color: isDark ? '#4a9ff5' : '#0770e3',
      },
    },
    '& .MuiOutlinedInput-root': {
      backgroundColor: isDark ? '#2a2a3e' : '#ffffff',
      '& fieldset': {
        borderColor: isDark ? 'rgba(255, 255, 255, 0.2)' : 'rgba(17, 18, 54, 0.15)',
      },
      '&:hover fieldset': {
        borderColor: isDark ? 'rgba(255, 255, 255, 0.3)' : 'rgba(17, 18, 54, 0.3)',
      },
      '&.Mui-focused fieldset': {
        borderColor: isDark ? '#4a9ff5' : '#0770e3',
      },
    },
    '& .MuiSelect-icon': {
      color: isDark ? '#a0a4b8' : '#68717a',
    },
    '& .MuiInputAdornment-root': {
      color: isDark ? '#a0a4b8' : '#68717a',
    },
  };

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="sm"
      fullWidth
      PaperProps={{
        sx: {
          borderRadius: 3,
          backgroundColor: isDark ? '#1a1a2e' : '#ffffff',
        },
      }}
    >
      <DialogTitle sx={{ pb: 1, pr: 6 }}>
        <Typography variant="h5" sx={{ fontWeight: 600, color: 'text.primary' }}>
          Transfer
        </Typography>
        <IconButton
          onClick={onClose}
          sx={{
            position: 'absolute',
            right: 12,
            top: 12,
            color: isDark ? '#a0a4b8' : '#68717a',
            '&:hover': {
              backgroundColor: isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(17, 18, 54, 0.04)',
            },
          }}
        >
          <CloseIcon />
        </IconButton>
      </DialogTitle>

      <DialogContent sx={{ pt: 2 }}>
        {error && (
          <Alert severity="error" role="status" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {success && (
          <Alert severity="success" role="status" sx={{ mb: 2 }}>
            Transfer successful!
          </Alert>
        )}

        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
          {/* From Account */}
          <FormControl fullWidth sx={formControlStyles}>
            <InputLabel>From</InputLabel>
            <Select
              value={fromAccountId}
              label="From"
              onChange={(e) => setFromAccountId(e.target.value as number)}
              disabled={loading || success}
            >
              {accounts.map((account) => (
                <MenuItem
                  key={account.id}
                  value={account.id}
                  disabled={account.id === toAccountId}
                >
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', width: '100%' }}>
                    <Typography sx={{ color: 'text.primary' }}>{account.accountHolderName}</Typography>
                    <Typography sx={{ color: isDark ? '#a0a4b8' : '#68717a', ml: 2 }}>
                      {formatBalance(account.balance)}
                    </Typography>
                  </Box>
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {/* Swap Button */}
          <Box sx={{ display: 'flex', justifyContent: 'center' }}>
            <IconButton
              onClick={handleSwapAccounts}
              disabled={loading || success}
              aria-label="Swap from and to accounts"
              sx={{
                backgroundColor: isDark ? 'rgba(255, 255, 255, 0.08)' : '#f1f2f8',
                color: isDark ? '#a0a4b8' : '#68717a',
                '&:hover': {
                  backgroundColor: isDark ? 'rgba(255, 255, 255, 0.12)' : '#e5e6ed',
                },
              }}
            >
              <SwapVertIcon />
            </IconButton>
          </Box>

          {/* To Account */}
          <FormControl fullWidth sx={formControlStyles}>
            <InputLabel>To</InputLabel>
            <Select
              value={toAccountId}
              label="To"
              onChange={(e) => setToAccountId(e.target.value as number)}
              disabled={loading || success}
            >
              {accounts.map((account) => (
                <MenuItem
                  key={account.id}
                  value={account.id}
                  disabled={account.id === fromAccountId}
                >
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', width: '100%' }}>
                    <Typography sx={{ color: 'text.primary' }}>{account.accountHolderName}</Typography>
                    <Typography sx={{ color: isDark ? '#a0a4b8' : '#68717a', ml: 2 }}>
                      {formatBalance(account.balance)}
                    </Typography>
                  </Box>
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {/* Amount */}
          <TextField
            label="Amount"
            type="number"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            disabled={loading || success}
            fullWidth
            sx={formControlStyles}
            InputProps={{
              startAdornment: <InputAdornment position="start">£</InputAdornment>,
            }}
            inputProps={{
              min: 0,
              step: 0.01,
              'aria-invalid': fromAccount !== undefined && amountValue > fromAccount.balance,
            }}
            error={fromAccount !== undefined && amountValue > fromAccount.balance}
            helperText={
              fromAccount && amountValue > fromAccount.balance
                ? `Insufficient funds (max: ${formatBalance(fromAccount.balance)})`
                : fromAccount
                ? `Available: ${formatBalance(fromAccount.balance)}`
                : ''
            }
            FormHelperTextProps={{
              sx: { color: isDark ? '#a0a4b8' : '#68717a' },
            }}
          />

          {/* Preview */}
          {isValid && (
            <Box
              sx={{
                p: 2,
                borderRadius: 2,
                backgroundColor: isDark ? 'rgba(255, 255, 255, 0.05)' : '#f1f2f8',
              }}
            >
              <Typography variant="body2" sx={{ color: isDark ? '#a0a4b8' : '#68717a', mb: 1 }}>
                {fromAccount?.accountHolderName} → {toAccount?.accountHolderName}
              </Typography>
              <Typography variant="h5" sx={{ color: isDark ? '#4a9ff5' : '#0770e3', fontWeight: 700 }}>
                {formatBalance(amountValue)}
              </Typography>
            </Box>
          )}
        </Box>
      </DialogContent>

      <DialogActions sx={{ px: 3, pb: 3, gap: 1.5 }}>
        <Button
          onClick={onClose}
          variant="outlined"
          disabled={loading}
          sx={{
            flex: 1,
            color: isDark ? '#a0a4b8' : '#68717a',
            borderColor: isDark ? 'rgba(255, 255, 255, 0.2)' : 'divider',
            '&:hover': {
              borderColor: isDark ? 'rgba(255, 255, 255, 0.3)' : 'text.secondary',
              backgroundColor: isDark ? 'rgba(255, 255, 255, 0.05)' : 'transparent',
            },
          }}
        >
          Cancel
        </Button>
        <Button
          onClick={handleTransfer}
          variant="contained"
          disabled={!isValid || loading || success}
          sx={{
            flex: 1,
            backgroundColor: isDark ? '#4a9ff5' : '#0770e3',
            color: '#ffffff',
            '&:hover': {
              backgroundColor: isDark ? '#7bb8f8' : '#0557b0',
            },
            '&.Mui-disabled': {
              backgroundColor: isDark ? 'rgba(74, 159, 245, 0.3)' : 'rgba(7, 112, 227, 0.3)',
              color: isDark ? 'rgba(255, 255, 255, 0.5)' : 'rgba(255, 255, 255, 0.7)',
            },
          }}
        >
          {loading ? (
            <CircularProgress size={22} color="inherit" />
          ) : success ? (
            'Done!'
          ) : (
            'Transfer'
          )}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default TransferModal;
