import React from 'react';
import { Box, Typography, Link } from '@mui/material';

const Footer: React.FC = () => {
  return (
    <Box
      component="footer"
      sx={{
        py: 2,
        px: 3,
        textAlign: 'center',
        borderTop: '1px solid',
        borderColor: 'divider',
        backgroundColor: '#ffffff',
      }}
    >
      <Typography variant="body2" sx={{ color: 'text.secondary', fontSize: '0.8125rem' }}>
        © {new Date().getFullYear()} SkyBank •{' '}
        <Link
          href="#"
          aria-label="View privacy policy"
          sx={{
            color: 'text.secondary',
            textDecoration: 'none',
            '&:hover': {
              color: '#0770e3',
            },
          }}
        >
          Privacy
        </Link>
        {' • '}
        <Link
          href="#"
          aria-label="View terms and conditions"
          sx={{
            color: 'text.secondary',
            textDecoration: 'none',
            '&:hover': {
              color: '#0770e3',
            },
          }}
        >
          Terms
        </Link>
      </Typography>
    </Box>
  );
};

export default Footer;
