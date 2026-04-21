import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User, AuthResponse, UserRole } from '../types';
import { apiRequest, setAuthToken, removeAuthToken, getAuthToken } from '../utils/api';

interface AuthContextType {
  user: User | null;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string, role: UserRole) => Promise<void>;
  logout: () => void;
  isLoading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const verifyToken = async () => {
      const token = getAuthToken();
      if (token) {
        try {
          const response = await apiRequest('/auth/verify', {
            method: 'POST',
          });
          if (response.success) {
            setUser({
              user_id: response.user_id,
              username: response.username,
              role: response.role,
            });
          }
        } catch (error) {
          removeAuthToken();
        }
      }
      setIsLoading(false);
    };

    verifyToken();
  }, []);

  const login = async (username: string, password: string) => {
    const response: AuthResponse = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });

    if (response.success) {
      setAuthToken(response.token);
      setUser({
        user_id: response.user_id,
        username,
        role: response.role,
      });
    }
  };

  const register = async (username: string, email: string, password: string, role: UserRole) => {
    const response: AuthResponse = await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username, email, password, role }),
    });

    if (response.success) {
      setAuthToken(response.token);
      setUser({
        user_id: response.user_id,
        username,
        email,
        role: response.role,
      });
    }
  };

  const logout = () => {
    // Call logout endpoint to invalidate token on backend
    apiRequest('/auth/logout', {
      method: 'POST',
    }).catch(error => {
      console.error('Logout endpoint error (non-critical):', error);
    });
    
    // Clear local state and storage
    removeAuthToken();
    setUser(null);
    localStorage.clear(); // Clear all local storage to ensure clean logout
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
};
