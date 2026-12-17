// Імпортуємо тип User для типізації відповідей бекенду
import type { User } from "../types/shop";
// Імпортуємо налаштований клієнт apiClient та помічник роботи з токенами tokenStorage
import { apiClient, tokenStorage } from "./client";

// Дані, необхідні для входу в систему через POST /api/auth/login/
export interface LoginPayload {
  username: string;
  password: string;
}

// Дані для реєстрації нового покупця через POST /api/auth/register/
export interface RegisterPayload {
  username: string;
  email: string;
  password: string;
  password_confirm: string;
  // Необов'язкові поля імені та прізвища
  first_name?: string;
  last_name?: string;
}

// Групуємо всі методи роботи з автентифікацією та профілем користувача в одному сервісі authApi
export const authApi = {
  // Вхід: спочатку отримуємо пару access + refresh токенів, зберігаємо їх і одразу завантажуємо профіль користувача
  async login(payload: LoginPayload): Promise<User> {
    const { data } = await apiClient.post<{ access: string; refresh: string }>(
      "/auth/login/",
      payload
    );
    tokenStorage.setTokens(data.access, data.refresh);
    return authApi.getMe();
  },

  // Реєстрація нового покупця на бекенді (роль звичайного користувача призначається на стороні Django)
  async register(payload: RegisterPayload): Promise<User> {
    const { data } = await apiClient.post<User>("/auth/register/", payload);
    return data;
  },

  // Отримання профілю поточного авторизованого користувача (GET /api/auth/me/)
  async getMe(): Promise<User> {
    const { data } = await apiClient.get<User>("/auth/me/");
    return data;
  },

  // Часткове оновлення профілю користувача (PATCH /api/auth/me/):
  // Partial<Pick<User, ...>> дозволяє передати лише одне або кілька з дозволених полів (email, first_name, last_name)
  async updateMe(
    payload: Partial<Pick<User, "email" | "first_name" | "last_name">>
  ): Promise<User> {
    const { data } = await apiClient.patch<User>("/auth/me/", payload);
    return data;
  },

  // Вихід з акаунта: очищаємо JWT-токени в браузері
  logout() {
    tokenStorage.clear();
  },
};