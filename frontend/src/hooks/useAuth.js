import { useState, useEffect } from 'react';

export const useAuth = () => {
  const [user, setUser] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      try {
        // Декодируем JWT токен (базовая реализация)
        const payload = JSON.parse(atob(token.split('.')[1]));
        setUser(payload);
      } catch (error) {
        console.error('Ошибка декодирования токена:', error);
        localStorage.removeItem('access_token');
      }
    }
  }, []);

  const hasRole = (role) => user?.role === role;
  const isAuthenticated = !!localStorage.getItem('access_token');

  return { user, hasRole, isAuthenticated };
};
