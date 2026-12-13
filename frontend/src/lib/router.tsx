import { createBrowserRouter, RouterProvider } from 'react-router-dom';
import App from '../App';
import Login from '../pages/Login';
import Dashboard from '../pages/Dashboard';
import ItemsPage from '../pages/ItemsPage';
import SettingsPage from '../pages/SettingsPage';
import ProtectedRoute from './ProtectedRoute';
import MainLayout from './layout/MainLayout';

const router = createBrowserRouter([
  { path: '/', element: <App /> },
  { path: '/login', element: <Login /> },
  {
    path: '/dashboard',
    element: (
      <ProtectedRoute>
        <MainLayout><Dashboard /></MainLayout>
      </ProtectedRoute>
    ),
  },
  {
    path: '/dashboard/items',
    element: (
      <ProtectedRoute>
        <MainLayout><ItemsPage /></MainLayout>
      </ProtectedRoute>
    ),
  },
  {
    path: '/dashboard/settings',
    element: (
      <ProtectedRoute>
        <MainLayout><SettingsPage /></MainLayout>
      </ProtectedRoute>
    ),
  },
]);

export function AppRouter() {
  return <RouterProvider router={router} />;
}
