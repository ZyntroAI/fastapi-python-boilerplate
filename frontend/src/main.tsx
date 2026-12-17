import React from 'react';
import ReactDOM from 'react-dom/client';
import * as Sentry from '@sentry/react';
import { AppRouter } from './lib/router';
import './lib/styles/global.css';
import { AuthProvider } from './lib/context/AuthContext';

Sentry.init({
   dsn: import.meta.env.VITE_SENTRY_DSN,
   integrations: [Sentry.browserTracingIntegration()],
   tracesSampleRate: 1.0,
 });

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Sentry.ErrorBoundary fallback={<p>An error has occurred</p>}>
    <AuthProvider>
      <AppRouter />
    </AuthProvider>
      </Sentry.ErrorBoundary>
  </React.StrictMode>
);
