import React from 'react';
import { Box, Container } from '@mui/material';
import Header from './Header';
import Footer from './Footer';

interface PageLayoutProps {
  children: React.ReactNode;
  maxWidth?: 'xs' | 'sm' | 'md' | 'lg' | 'xl' | false;
  noPadding?: boolean;
}

const PageLayout: React.FC<PageLayoutProps> = ({ 
  children, 
  maxWidth = 'lg',
  noPadding = false,
}) => {
  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        minHeight: '100vh',
        bgcolor: 'background.default',
      }}
    >
      <Header />
      <Box
        component="main"
        id="main-content"
        sx={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          pt: { xs: 8, sm: 9 }, // Account for fixed header
          pb: { xs: 2, sm: 3 },
        }}
      >
        {maxWidth ? (
          <Container 
            maxWidth={maxWidth} 
            sx={{ 
              flex: 1,
              px: noPadding ? 0 : { xs: 2, sm: 3 },
            }}
          >
            {children}
          </Container>
        ) : (
          <Box sx={{ flex: 1, px: noPadding ? 0 : { xs: 2, sm: 3 } }}>
            {children}
          </Box>
        )}
      </Box>
      <Footer />
    </Box>
  );
};

export default PageLayout;
