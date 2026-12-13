import React from 'react';
import ReactDOM from 'react-dom/client';
import { AppRouter } from './lib/router';
import './lib/styles/global.css';
import { AuthProvider } from './lib/context/AuthContext';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <AuthProvider>
      <AppRouter />
    </AuthProvider>
  </React.StrictMode>
);
