import { useAuth } from '@/lib/context/AuthContext';
import { Navigate } from 'react-router-dom';

export default function AdminOnly({ children }: { children: JSX.Element }) {
  const { hasPermission } = useAuth();
  if (!hasPermission('admin')) return <Navigate to="/dashboard" replace />;
  return children;
}
