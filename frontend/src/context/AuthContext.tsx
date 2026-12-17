// Імпортуємо хуки та типи React для створення глобального стану авторизації
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";
// Імпортуємо методи API для логіну, реєстрації, отримання профілю та виходу
import { authApi } from "../api/auth";
import type { LoginPayload, RegisterPayload } from "../api/auth";
// Імпортуємо утиліту перевірки/очищення токенів
import { tokenStorage } from "../api/client";
// Імпортуємо тип User
import type { User } from "../types/shop";

// Описуємо форму даних та функцій, які надаватиме AuthContext усім дочірнім компонентам
interface AuthContextValue {
  // Поточний авторизований користувач або null, якщо гість / не увійшов
  user: User | null;
  // Прапор первинного завантаження стану користувача при старті застосунку
  loading: boolean;
  // Функція входу, яка зберігає токени, завантажує профіль і оновлює стан user
  login: (payload: LoginPayload) => Promise<User>;
  // Функція реєстрації нового покупця
  register: (payload: RegisterPayload) => Promise<User>;
  // Функція виходу з акаунта
  logout: () => void;
  // Функція примусового оновлення даних поточного користувача з бекенду (наприклад, після редагування профілю)
  refreshUser: () => Promise<void>;
}

// Створюємо контекст із початковим значенням undefined (щоб зловити використання поза провайдером)
const AuthContext = createContext<AuthContextValue | undefined>(undefined);

// Компонент-провайдер, яким обгортаємо кореневий застосунок у App.tsx
export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  // Стан поточного користувача
  const [user, setUser] = useState<User | null>(null);
  // Поки перевіряємо токен і запитуємо /api/auth/me/ — loading залишається true
  const [loading, setLoading] = useState(true);

  // useCallback мемоізує функцію, щоб її можна було безпечно передати в залежності useEffect
  const refreshUser = useCallback(async () => {
    // Якщо в localStorage немає access-токена — запит на /api/auth/me/ робити не потрібно
    if (!tokenStorage.getAccess()) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      // Намагаємося отримати профіль поточного користувача з бекенду
      const me = await authApi.getMe();
      setUser(me);
    } catch {
      // Якщо токен недійсний або запит провалився — чистимо токени та скидаємо user у null
      tokenStorage.clear();
      setUser(null);
    } finally {
      // У будь-якому випадку завершуємо стан початкового завантаження
      setLoading(false);
    }
  }, []);

  // При першому монтуванні AuthProvider перевіряємо, чи вже авторизований користувач
  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  // Викликає authApi.login(), записує отриманого користувача в state та повертає його
  const login = async (payload: LoginPayload) => {
    const me = await authApi.login(payload);
    setUser(me);
    return me;
  };

  // Викликає реєстрацію на бекенді
  const register = async (payload: RegisterPayload) => {
    return authApi.register(payload);
  };

  // Очищає токени та скидає user у null
  const logout = () => {
    authApi.logout();
    setUser(null);
  };

  // Передаємо значення контексту всім компонентам всередині дерева
  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, logout, refreshUser }}
    >
      {children}
    </AuthContext.Provider>
  );
};

// Кастомний хук для зручного доступу до контексту авторизації в будь-якому компоненті
export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth має використовуватися всередині AuthProvider");
  }
  return ctx;
};