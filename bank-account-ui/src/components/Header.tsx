import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Avatar,
  Box,
} from '@mui/material';
import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import LightModeIcon from '@mui/icons-material/LightMode';
import DarkModeIcon from '@mui/icons-material/DarkMode';
import { useThemeMode } from '../context/ThemeContext';

const Header: React.FC = () => {
  const navigate = useNavigate();
  const { mode, toggleTheme } = useThemeMode();

  const handleLogoClick = () => {
    navigate('/');
  };

  const handleLogoKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      handleLogoClick();
    }
  };

  return (
    <AppBar
      position="fixed"
      sx={{
        backgroundColor: mode === 'light' ? '#ffffff' : '#1a1a2e',
        borderBottom: '1px solid',
        borderColor: 'divider',
      }}
    >
      <Toolbar sx={{ justifyContent: 'space-between', px: { xs: 2, sm: 3 }, minHeight: { xs: 56, sm: 64 } }}>
        {/* Logo */}
        <Box
          onClick={handleLogoClick}
          onKeyDown={handleLogoKeyDown}
          tabIndex={0}
          role="button"
          aria-label="Go to dashboard"
          sx={{
            display: 'flex',
            alignItems: 'center',
            gap: 1.5,
            cursor: 'pointer',
            '&:hover': {
              opacity: 0.8,
            },
          }}
        >
          <Box
            sx={{
              width: 36,
              height: 36,
              borderRadius: 2,
              backgroundColor: '#0770e3',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <AccountBalanceIcon sx={{ color: '#fff', fontSize: 20 }} />
          </Box>
          <Typography
            variant="h6"
            sx={{
              fontWeight: 700,
              color: 'text.primary',
              fontSize: '1.125rem',
              display: { xs: 'none', sm: 'block' },
            }}
          >
            SkyBank
          </Typography>
        </Box>

        {/* Right side controls */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          {/* Theme Toggle */}
          <IconButton
            onClick={toggleTheme}
            sx={{
              p: 1,
              color: 'text.secondary',
              '&:hover': {
                backgroundColor: mode === 'light' ? 'rgba(17, 18, 54, 0.04)' : 'rgba(255, 255, 255, 0.08)',
              },
            }}
            aria-label={mode === 'light' ? 'Switch to dark mode' : 'Switch to light mode'}
          >
            {mode === 'light' ? <DarkModeIcon /> : <LightModeIcon />}
          </IconButton>

          {/* User Avatar */}
          <IconButton
            aria-label="User account menu"
            sx={{
              p: 0.5,
              '&:hover': {
                backgroundColor: mode === 'light' ? 'rgba(17, 18, 54, 0.04)' : 'rgba(255, 255, 255, 0.08)',
              },
            }}
          >
            <Avatar
              sx={{
                width: 36,
                height: 36,
                backgroundColor: '#00a698',
                fontSize: '0.875rem',
                fontWeight: 600,
              }}
            >
              JD
            </Avatar>
          </IconButton>
        </Box>
      </Toolbar>
    </AppBar>
  );
};

export default Header;
