import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import apiClient from '../services/api';

export type UserRole = 'admin' | 'user' | 'guest';

interface User {
  id: number;
  email: string;
  role: UserRole;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  loading: boolean;
  hasPermission: (requiredRole: UserRole) => boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(localStorage.getItem('access_token'));
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (token) {
      localStorage.setItem('access_token', token);
      fetchUser();
    } else {
      localStorage.removeItem('access_token');
      setUser(null);
      setLoading(false);
    }
  }, [token]);

  const fetchUser = async () => {
    try {
      const res = await apiClient.get('/api/v1/users/me');
      setUser(res.data);
    } catch {
      setToken(null);
    } finally {
      setLoading(false);
    }
  };

  const login = async (email: string, password: string) => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    const res = await apiClient.post('/api/v1/auth/login', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    setToken(res.data.access_token);
  };

  const logout = () => {
    setToken(null);
  };

  const rolePriority: Record<UserRole, number> = { admin: 3, user: 2, guest: 1 };
  const hasPermission = (requiredRole: UserRole): boolean => {
    if (!user) return false;
    return rolePriority[user.role] >= rolePriority[requiredRole];
  };

  return (
    <AuthContext.Provider value={{ user, token, login, logout, loading, hasPermission }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
