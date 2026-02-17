/**
 * Authentication context for managing user state.
 */
import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User } from '@client-lib/types';
import { apiClient, clearToken, saveToken } from '../lib/apiClient';

interface AuthContextType {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string, fullName?: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuthContext = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuthContext must be used within AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check if user is already logged in
    const savedToken = localStorage.getItem('auth_token');
    if (savedToken) {
      apiClient.setToken(savedToken);
      setToken(savedToken);
      // Try to fetch current user
      apiClient.auth
        .getCurrentUser()
        .then((currentUser) => {
          setUser(currentUser);
        })
        .catch(() => {
          // Token invalid, clear it
          clearToken();
          setToken(null);
        })
        .finally(() => {
          setIsLoading(false);
        });
    } else {
      setIsLoading(false);
    }
  }, []);

  const login = async (username: string, password: string): Promise<void> => {
    const tokenResponse = await apiClient.auth.login(username, password);
    saveToken(tokenResponse.access_token);
    setToken(tokenResponse.access_token);

    const currentUser = await apiClient.auth.getCurrentUser();
    setUser(currentUser);
  };

  const register = async (
    username: string,
    email: string,
    password: string,
    fullName?: string,
  ): Promise<void> => {
    await apiClient.auth.register({
      username,
      email,
      password,
      full_name: fullName || null,
    });
    // Auto-login after registration
    await login(username, password);
  };

  const logout = (): void => {
    clearToken();
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, isLoading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

