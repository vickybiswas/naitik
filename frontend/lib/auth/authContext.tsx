'use client';

import { createContext, useContext, useState, ReactNode, useEffect } from 'react';
import { getDataService } from '@/lib/services/dataService';
import type { User, LoginRequest } from '@/lib/types/generated';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  loginAs: (userId: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Initialize from localStorage
  useEffect(() => {
    const initAuth = async () => {
      const savedUserId = localStorage.getItem('naitik_user_id');
      const savedUser = localStorage.getItem('naitik_user_data');
      const savedToken = localStorage.getItem('naitik_auth_token');

      if (savedToken && savedUserId && savedUser) {
        try {
          const userData = JSON.parse(savedUser);
          setUser(userData);

          // Refetch to ensure data is fresh
          const dataService = getDataService();
          if (dataService.getMode()) {
            try {
              const allUsers = await dataService.getUsers();
              const freshUser = allUsers.find(u => u.id === savedUserId);
              if (freshUser) {
                setUser(freshUser);
                localStorage.setItem('naitik_user_data', JSON.stringify(freshUser));
              }
            } catch (e) {
              console.error('Failed to refresh user profile', e);
            }
          }
        } catch (e) {
          console.error('Failed to load user from localStorage', e);
        }
      } else if (!savedToken) {
        handleLogout();
      }
      setIsLoading(false);
    };

    initAuth();
  }, []);

  const handleLogin = async (credentials: LoginRequest) => {
    const dataService = getDataService();
    const result = await dataService.login(credentials);

    if (result.access_token) {
      localStorage.setItem('naitik_auth_token', result.access_token);

      // Fetch user details (in mock mode this is immediate)
      const allUsers = await dataService.getUsers();
      const userData = allUsers.find(u => u.id === result.user_id || u.email === credentials.email);

      if (userData) {
        setUser(userData);
        localStorage.setItem('naitik_user_id', userData.id);
        localStorage.setItem('naitik_user_data', JSON.stringify(userData));
      } else {
        throw new Error('User data not found after login');
      }
    }
  };

  const handleLoginAs = async (userId: string) => {
    const dataService = getDataService();
    const allUsers = await dataService.getUsers();
    const userData = allUsers.find(u => u.id === userId);

    if (userData) {
      // Simulate login for demo buttons
      const credentials: LoginRequest = { email: userData.email, password: 'demo' };
      await handleLogin(credentials);
    }
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('naitik_user_id');
    localStorage.removeItem('naitik_user_data');
    localStorage.removeItem('naitik_auth_token');
  };

  const value: AuthContextType = {
    user,
    isLoading,
    isAuthenticated: !!user,
    login: handleLogin,
    loginAs: handleLoginAs,
    logout: handleLogout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
}
