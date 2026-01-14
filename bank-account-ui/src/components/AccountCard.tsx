import React from 'react';
import { Box, Typography, Chip, useTheme } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import SavingsIcon from '@mui/icons-material/Savings';
import ChevronRightIcon from '@mui/icons-material/ChevronRight';
import { accountColors } from '../theme';

export interface AccountCardProps {
  id: number;
  accountNumber: string;
  accountHolderName: string;
  balance: number;
  type: 'bank' | 'savings';
  interestRate?: number;
  interestApplied?: boolean;
}

const AccountCard: React.FC<AccountCardProps> = ({
  id,
  accountNumber,
  accountHolderName,
  balance,
  type,
  interestRate,
  interestApplied,
}) => {
  const navigate = useNavigate();
  const theme = useTheme();
  const isDark = theme.palette.mode === 'dark';

  const handleClick = () => {
    navigate(`/account/${type}/${id}`);
  };

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      handleClick();
    }
  };

  const maskAccountNumber = (num: string) => {
    if (num.length <= 4) return num;
    return '•••• ' + num.slice(-4);
  };

  const formatBalance = (amount: number) => {
    return new Intl.NumberFormat('en-GB', {
      style: 'currency',
      currency: 'GBP',
      minimumFractionDigits: 2,
    }).format(amount);
  };

  const color = type === 'bank' ? accountColors.bank : accountColors.savings;
  const Icon = type === 'bank' ? AccountBalanceIcon : SavingsIcon;

  const accountTypeLabel = type === 'bank' ? 'Current Account' : 'Savings Account';
  const ariaLabel = `View ${accountHolderName} ${accountTypeLabel}, balance ${formatBalance(balance)}`;

  return (
    <Box
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      tabIndex={0}
      role="button"
      aria-label={ariaLabel}
      sx={{
        backgroundColor: isDark ? '#1a1a2e' : '#ffffff',
        borderRadius: 3,
        p: 2.5,
        cursor: 'pointer',
        transition: 'all 0.2s ease',
        boxShadow: isDark
          ? '0 1px 3px rgba(0, 0, 0, 0.3)'
          : '0 1px 3px rgba(17, 18, 54, 0.08)',
        '&:hover': {
          boxShadow: isDark
            ? '0 4px 12px rgba(0, 0, 0, 0.4)'
            : '0 4px 12px rgba(17, 18, 54, 0.12)',
          transform: 'translateY(-2px)',
        },
        '&:active': {
          transform: 'translateY(0)',
        },
      }}
    >
      {/* Top row: Icon + Account type + Arrow */}
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          <Box
            sx={{
              width: 40,
              height: 40,
              borderRadius: 2,
              backgroundColor: color,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Icon sx={{ color: '#fff', fontSize: 20 }} />
          </Box>
          <Box>
            <Typography
              variant="body2"
              sx={{
                color: isDark ? '#a0a4b8' : '#68717a',
                fontSize: '0.75rem',
                fontWeight: 600,
                textTransform: 'uppercase',
                letterSpacing: '0.05em',
              }}
            >
              {type === 'bank' ? 'Current Account' : 'Savings'}
            </Typography>
            <Typography
              variant="body1"
              sx={{
                color: 'text.primary',
                fontWeight: 600,
                fontSize: '0.9375rem',
                maxWidth: 180,
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
              }}
            >
              {accountHolderName}
            </Typography>
          </Box>
        </Box>
        <ChevronRightIcon sx={{ color: isDark ? '#a0a4b8' : '#68717a', fontSize: 20 }} />
      </Box>

      {/* Account number */}
      <Typography
        variant="body2"
        sx={{
          color: isDark ? '#a0a4b8' : '#68717a',
          fontSize: '0.8125rem',
          fontFamily: 'monospace',
          fontWeight: 500,
          mb: 1.5,
        }}
      >
        {maskAccountNumber(accountNumber)}
      </Typography>

      {/* Balance and badges */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
        <Typography
          variant="h5"
          sx={{
            color: 'text.primary',
            fontWeight: 700,
            fontSize: '1.375rem',
          }}
        >
          {formatBalance(balance)}
        </Typography>
        {type === 'savings' && interestRate !== undefined && (
          <Box sx={{ display: 'flex', gap: 0.5 }}>
            <Chip
              label={`${interestRate}% APY`}
              size="small"
              sx={{
                backgroundColor: isDark ? `${color}30` : `${color}20`,
                color: isDark ? '#4a9ff5' : color,
                fontSize: '0.6875rem',
                fontWeight: 600,
                height: 22,
              }}
            />
            {interestApplied && (
              <Chip
                label="Applied"
                size="small"
                sx={{
                  backgroundColor: isDark ? '#00a69830' : '#00a69820',
                  color: isDark ? '#33b8ac' : '#008577',
                  fontSize: '0.6875rem',
                  fontWeight: 600,
                  height: 22,
                }}
              />
            )}
          </Box>
        )}
      </Box>
    </Box>
  );
};

export default AccountCard;
