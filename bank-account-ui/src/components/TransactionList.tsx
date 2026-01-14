import React from 'react';
import {
  List,
  ListItem,
  Box,
  Typography,
  useTheme,
} from '@mui/material';
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward';
import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward';
import SwapHorizIcon from '@mui/icons-material/SwapHoriz';
import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import { Transaction } from '../api/transactionApi';

interface TransactionListProps {
  transactions: Transaction[];
}

const formatAmount = (transaction: Transaction): string => {
  const isPositive = transaction.type === 'Credit' || transaction.type === 'Transfer-In' || transaction.type === 'Opening';
  const sign = isPositive ? '+' : '-';
  return `${sign}£${transaction.amount.toFixed(2)}`;
};

const formatDate = (timestamp: string): string => {
  const date = new Date(timestamp);
  const now = new Date();
  const diffDays = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24));

  if (diffDays === 0) {
    return date.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  } else if (diffDays === 1) {
    return 'Yesterday';
  } else if (diffDays < 7) {
    return date.toLocaleDateString('en-GB', { weekday: 'long' });
  } else {
    return date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
  }
};

const getTransactionIcon = (type: Transaction['type'], isDark: boolean) => {
  const iconProps = { fontSize: 18 as const };
  switch (type) {
    case 'Credit':
      return <ArrowDownwardIcon sx={{ ...iconProps, color: isDark ? '#33b8ac' : '#00a698' }} />;
    case 'Debit':
      return <ArrowUpwardIcon sx={{ ...iconProps, color: isDark ? '#db6b7d' : '#d1435b' }} />;
    case 'Transfer-Out':
      return <SwapHorizIcon sx={{ ...iconProps, color: isDark ? '#db6b7d' : '#d1435b' }} />;
    case 'Transfer-In':
      return <SwapHorizIcon sx={{ ...iconProps, color: isDark ? '#33b8ac' : '#00a698' }} />;
    case 'Opening':
      return <AccountBalanceIcon sx={{ ...iconProps, color: isDark ? '#4a9ff5' : '#0770e3' }} />;
    default:
      return <AccountBalanceIcon sx={iconProps} />;
  }
};

const getAmountColor = (type: Transaction['type'], isDark: boolean): string => {
  switch (type) {
    case 'Credit':
    case 'Transfer-In':
    case 'Opening':
      return isDark ? '#33b8ac' : '#008577';
    case 'Debit':
    case 'Transfer-Out':
      return isDark ? '#db6b7d' : '#c13a50';
    default:
      return isDark ? '#f1f2f8' : '#111236';
  }
};

const TransactionList: React.FC<TransactionListProps> = ({ transactions }) => {
  const theme = useTheme();
  const isDark = theme.palette.mode === 'dark';

  if (transactions.length === 0) {
    return (
      <Box sx={{ textAlign: 'center', py: 6, px: 3 }}>
        <Typography variant="body2" sx={{ color: isDark ? '#a0a4b8' : '#68717a', fontWeight: 500 }}>
          No transactions yet
        </Typography>
      </Box>
    );
  }

  return (
    <List sx={{ width: '100%', p: 0 }}>
      {transactions.map((transaction, index) => (
        <ListItem
          key={transaction.id}
          sx={{
            py: 2,
            px: 2.5,
            borderBottom: index < transactions.length - 1 ? '1px solid' : 'none',
            borderColor: 'divider',
            '&:hover': {
              backgroundColor: isDark ? 'rgba(255, 255, 255, 0.02)' : 'rgba(17, 18, 54, 0.02)',
            },
          }}
        >
          {/* Left side: Icon + Description */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flex: 1, minWidth: 0 }}>
            <Box
              sx={{
                width: 40,
                height: 40,
                borderRadius: 2,
                backgroundColor: isDark ? 'rgba(255, 255, 255, 0.08)' : 'rgba(17, 18, 54, 0.04)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
              }}
            >
              {getTransactionIcon(transaction.type, isDark)}
            </Box>
            <Box sx={{ minWidth: 0, flex: 1 }}>
              <Typography
                variant="body1"
                sx={{
                  fontWeight: 600,
                  color: 'text.primary',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap',
                }}
              >
                {transaction.description}
              </Typography>
              <Typography
                variant="body2"
                sx={{
                  color: isDark ? '#a0a4b8' : '#68717a',
                  fontSize: '0.8125rem',
                  fontWeight: 500,
                }}
              >
                {formatDate(transaction.timestamp)}
              </Typography>
            </Box>
          </Box>

          {/* Right side: Amount */}
          <Box sx={{ textAlign: 'right', flexShrink: 0, ml: 2 }}>
            <Typography
              variant="body1"
              sx={{
                fontWeight: 600,
                color: getAmountColor(transaction.type, isDark),
              }}
            >
              {formatAmount(transaction)}
            </Typography>
            <Typography
              variant="body2"
              sx={{
                color: isDark ? '#a0a4b8' : '#68717a',
                fontSize: '0.75rem',
                fontWeight: 500,
              }}
            >
              £{transaction.balanceAfter.toFixed(2)}
            </Typography>
          </Box>
        </ListItem>
      ))}
    </List>
  );
};

export default TransactionList;
