import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Box,
  Alert,
  CircularProgress,
  InputAdornment,
  IconButton,
  Typography,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import { createBankAccount } from '../api/bankAccountApi';

interface CreateAccountModalProps {
  open: boolean;
  onClose: () => void;
  onAccountCreated: () => void;
}

const CreateAccountModal: React.FC<CreateAccountModalProps> = ({
  open,
  onClose,
  onAccountCreated,
}) => {
  const [accountNumber, setAccountNumber] = useState<string>('');
  const [accountHolderName, setAccountHolderName] = useState<string>('');
  const [balance, setBalance] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (!open) {
      setAccountNumber('');
      setAccountHolderName('');
      setBalance('');
      setError(null);
      setSuccess(false);
    }
  }, [open]);

  const balanceValue = parseFloat(balance) || 0;

  const isValid =
    accountNumber.trim() !== '' &&
    accountHolderName.trim() !== '' &&
    balance !== '' &&
    balanceValue >= 0;

  const formatBalance = (bal: number) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
    }).format(bal);
  };

  const handleCreate = async () => {
    if (!isValid) return;

    setLoading(true);
    setError(null);

    try {
      await createBankAccount({
        accountNumber: accountNumber.trim(),
        accountHolderName: accountHolderName.trim(),
        balance: balanceValue,
      });
      setSuccess(true);
      setTimeout(() => {
        onAccountCreated();
        onClose();
      }, 1000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create account');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && isValid && !loading && !success) {
      handleCreate();
    }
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
        },
      }}
    >
      <DialogTitle sx={{ pb: 1, pr: 6 }}>
        <Typography variant="h5" sx={{ fontWeight: 600 }}>
          Create Account
        </Typography>
        <IconButton
          onClick={onClose}
          sx={{
            position: 'absolute',
            right: 12,
            top: 12,
            color: 'text.secondary',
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
            Account created successfully!
          </Alert>
        )}

        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2.5 }}>
          <TextField
            label="Account Number"
            value={accountNumber}
            onChange={(e) => setAccountNumber(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={loading || success}
            fullWidth
            placeholder="e.g., 12345678"
          />

          <TextField
            label="Account Holder Name"
            value={accountHolderName}
            onChange={(e) => setAccountHolderName(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={loading || success}
            fullWidth
            placeholder="e.g., John Smith"
          />

          <TextField
            label="Initial Balance"
            type="number"
            value={balance}
            onChange={(e) => setBalance(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={loading || success}
            fullWidth
            InputProps={{
              startAdornment: <InputAdornment position="start">£</InputAdornment>,
            }}
            inputProps={{
              min: 0,
              step: 0.01,
              'aria-invalid': balance !== '' && balanceValue < 0,
            }}
            error={balance !== '' && balanceValue < 0}
            helperText={balance !== '' && balanceValue < 0 ? 'Balance must be positive' : ''}
          />

          {/* Preview */}
          {isValid && (
            <Box
              sx={{
                p: 2,
                borderRadius: 2,
                backgroundColor: '#f1f2f8',
              }}
            >
              <Typography variant="body2" sx={{ color: 'text.secondary', mb: 1.5, fontWeight: 500 }}>
                Preview
              </Typography>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                <Typography variant="body2" sx={{ color: 'text.secondary' }}>Account</Typography>
                <Typography variant="body2" sx={{ fontWeight: 500 }}>{accountNumber}</Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                <Typography variant="body2" sx={{ color: 'text.secondary' }}>Name</Typography>
                <Typography variant="body2" sx={{ fontWeight: 500 }}>{accountHolderName}</Typography>
              </Box>
              <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                <Typography variant="body2" sx={{ color: 'text.secondary' }}>Balance</Typography>
                <Typography variant="body2" sx={{ fontWeight: 600, color: '#0770e3' }}>
                  {formatBalance(balanceValue)}
                </Typography>
              </Box>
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
            color: 'text.secondary',
            borderColor: 'divider',
            '&:hover': {
              borderColor: 'text.secondary',
              backgroundColor: 'transparent',
            },
          }}
        >
          Cancel
        </Button>
        <Button
          onClick={handleCreate}
          variant="contained"
          disabled={!isValid || loading || success}
          sx={{
            flex: 1,
            backgroundColor: '#0770e3',
            '&:hover': {
              backgroundColor: '#0557b0',
            },
          }}
        >
          {loading ? (
            <CircularProgress size={22} color="inherit" />
          ) : success ? (
            'Created!'
          ) : (
            'Create'
          )}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default CreateAccountModal;
