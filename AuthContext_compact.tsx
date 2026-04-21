import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { apiRequest, setAuthToken, removeAuthToken, getAuthToken } from '../utils/api';

interface User {
  user_id: string;
  username: string;
  role: 'admin' | 'doctor' | 'radiologist' | 'patient';
  email?: string;
}

interface AuthContextType {
  user: User | null;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string, role: string) => Promise<void>;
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

  // Verify token on mount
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
    const response = await apiRequest('/auth/login', {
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

  const register = async (username: string, email: string, password: string, role: string) => {
    const response = await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username, email, password, role }),
    });

    if (response.success) {
      setAuthToken(response.token);
      setUser({
        user_id: response.user_id,
        username,
        email,
        role: response.role as User['role'],
      });
    }
  };

  const logout = () => {
    // Invalidate on backend
    apiRequest('/auth/logout', { method: 'POST' }).catch(() => {});
    
    // Clear local state
    removeAuthToken();
    setUser(null);
    localStorage.clear();
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
};
