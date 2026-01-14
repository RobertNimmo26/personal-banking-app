import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { CssBaseline } from '@mui/material';
import { ThemeProvider } from './context/ThemeContext';
import DashboardPage from './pages/DashboardPage';
import AccountDetailPage from './pages/AccountDetailPage';

function App() {
  return (
    <ThemeProvider>
      <CssBaseline />
      <a href="#main-content" className="skip-link">
        Skip to main content
      </a>
      <Router>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/account/:type/:id" element={<AccountDetailPage />} />
        </Routes>
      </Router>
    </ThemeProvider>
  );
}

export default App;
