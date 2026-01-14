# Bank Account UI

Modern React 19 + TypeScript frontend for the Bank Account Management System, built with Vite and Material-UI.

## Features

- **Dashboard View**: Overview of all bank accounts with account cards
- **Account Details**: Detailed view of individual accounts with transaction history
- **Account Management**: Create new accounts with auto-generated account numbers
- **Transactions**: Perform deposits, withdrawals, and transfers between accounts
- **Transaction History**: View detailed transaction logs for each account
- **Responsive Design**: Material-UI components with mobile-friendly layout
- **Theme Support**: Light/dark theme toggle with React Context
- **Type Safety**: Full TypeScript implementation for robust code

## Prerequisites

- **Node.js 18+**: Required for running the development server
- **npm**: Node package manager (comes with Node.js)
- **Backend API**: The FastAPI backend must be running on `http://localhost:3000`

## Quick Start

### 1. Install Dependencies
```bash
cd bank-account-ui
npm install
```

### 2. Start Development Server
```bash
npm run dev
```

The application will be available at: http://localhost:5173

### 3. Ensure Backend is Running
The UI requires the backend API to be running. In a separate terminal:
```bash
cd ../bank-account-api-py
make dev
```

## Available Scripts

### Development
```bash
npm run dev        # Start Vite dev server with hot reload
npm run preview    # Preview production build locally
```

### Build
```bash
npm run build      # Build for production (outputs to dist/)
```

### Code Quality
```bash
npm run lint       # Run ESLint on all source files
```

### Testing
```bash
npm run test:ui    # Run Selenium UI tests (requires API + UI running)
```

## Project Structure

```
src/
├── api/                    # API client layer
│   ├── bankAccountApi.ts   # Bank account endpoints
│   ├── savingsAccountApi.ts # Savings account endpoints
│   └── transactionApi.ts   # Transaction endpoints
├── components/             # Reusable UI components
│   ├── AccountCard.tsx     # Account summary card
│   ├── CreateAccountModal.tsx # New account form
│   ├── Footer.tsx          # Application footer
│   ├── Header.tsx          # Navigation header
│   ├── PageLayout.tsx      # Common page layout wrapper
│   ├── TransactionList.tsx # Transaction history table
│   └── TransferModal.tsx   # Transfer funds form
├── context/                # React Context providers
│   └── ThemeContext.tsx    # Theme state management
├── pages/                  # Top-level page components
│   ├── DashboardPage.tsx   # Main dashboard with all accounts
│   └── AccountDetailPage.tsx # Individual account details
├── App.tsx                 # Root component with routing
├── main.tsx                # Application entry point
└── theme.ts                # MUI theme configuration
```

## Architecture

### Component Hierarchy
```
App
├── Header (with theme toggle)
├── Router
│   ├── DashboardPage
│   │   ├── CreateAccountModal
│   │   └── AccountCard (multiple)
│   └── AccountDetailPage
│       ├── TransactionList
│       └── TransferModal
└── Footer
```

### API Layer
All HTTP requests are centralized in the `api/` directory:
- Uses native `fetch()` for HTTP calls
- Handles JSON serialization/deserialization
- Converts between camelCase (frontend) and backend format
- Base URL: `http://localhost:3000/api`

### State Management
- **React Context**: Theme state (light/dark mode)
- **Local State**: Component-level state with `useState`
- **No Redux**: Keeps the application simple and lightweight

## API Integration

### Proxy Configuration
Vite dev server proxies `/api` requests to the backend (configured in vite.config.ts):
```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:3000',
      changeOrigin: true,
      secure: false,
    },
  },
}
```

### API Endpoints Used
- `GET /api/BankAccount` - Fetch all accounts
- `POST /api/BankAccount` - Create new account
- `GET /api/BankAccount/{id}` - Get account details
- `POST /api/BankAccount/{id}/deposit` - Deposit funds
- `POST /api/BankAccount/{id}/withdraw` - Withdraw funds
- `POST /api/BankAccount/transfer` - Transfer between accounts
- `GET /api/BankAccount/{id}/transactions` - Get transaction history
- `GET /api/TotalBalance` - Get total balance across all accounts

## Development

### Hot Module Replacement (HMR)
Vite provides instant HMR for React components. Changes are reflected immediately without full page reloads.

### Type Checking
TypeScript is configured for strict mode. Run type checking:
```bash
npx tsc --noEmit
```

### Linting
ESLint is configured with React-specific rules:
```bash
npm run lint
```

Fix auto-fixable issues:
```bash
npm run lint -- --fix
```

## Testing

### UI Tests with Selenium
End-to-end tests use Mocha + Selenium WebDriver:

1. **Start the backend** (Terminal 1):
```bash
cd ../bank-account-api-py
make dev
```

2. **Start the frontend** (Terminal 2):
```bash
npm run dev
```

3. **Run tests** (Terminal 3):
```bash
npm run test:ui
```

### ChromeDriver Issues
If tests fail with ChromeDriver version mismatch:
```bash
npm uninstall chromedriver
npm install --save-dev chromedriver@latest
rm -rf node_modules package-lock.json
npm install
```

## Technologies

- **React 19**: Latest React with modern features
- **TypeScript 5.7**: Type-safe JavaScript
- **Vite 6**: Fast build tool and dev server
- **Material-UI (MUI) v6**: Modern React component library
- **React Router v7**: Client-side routing
- **Emotion**: CSS-in-JS styling for MUI components
- **Mocha + Selenium**: End-to-end testing framework
- **ESLint**: Code linting with React rules

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Environment Variables

Currently, no environment variables are required. The API URL is hardcoded to `http://localhost:3000`.

For production deployments, consider using Vite's environment variables:
```typescript
// Add to .env.production
VITE_API_URL=https://your-api-domain.com
```

## Build for Production

```bash
npm run build
```

This creates an optimized production build in the `dist/` directory:
- Minified JavaScript and CSS
- Code splitting for optimal loading
- Source maps for debugging
- Ready for deployment to static hosting (Netlify, Vercel, etc.)

Preview the production build locally:
```bash
npm run preview
```

## Troubleshooting

### Port Already in Use
If port 5173 is already in use, Vite will automatically try the next available port (5174, 5175, etc.).

### API Connection Issues
- Ensure the backend API is running on port 3000
- Check the browser console for CORS errors
- Verify proxy configuration in vite.config.ts

### Build Errors
- Clear node_modules and reinstall: `rm -rf node_modules package-lock.json && npm install`
- Check Node.js version: `node --version` (should be 18+)
- Clear Vite cache: `rm -rf node_modules/.vite`

## Contributing

When contributing to the UI:

1. Follow the existing component structure
2. Use TypeScript for all new files
3. Follow Material-UI theming patterns
4. Add proper TypeScript types (avoid `any`)
5. Test components with both light and dark themes
6. Ensure responsive design on mobile devices
7. Run `npm run lint` before committing
8. Add UI tests for new features

## Related Documentation

- [Main Project README](../README.md)
- [Backend API README](../bank-account-api-py/README.md)
- [React Documentation](https://react.dev/)
- [Material-UI Documentation](https://mui.com/)
- [Vite Documentation](https://vitejs.dev/)
