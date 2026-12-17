// Імпортуємо axios — бібліотеку для HTTP-запитів, а також типи AxiosError та InternalAxiosRequestConfig
// для коректної типізації перехоплювачів запитів і відповідей у TypeScript
import axios from "axios";
import type { AxiosError, InternalAxiosRequestConfig } from "axios";

// Ключі, під якими ми зберігаємо пару JWT-токенів у localStorage браузера
const ACCESS_TOKEN_KEY = "access_token";
const REFRESH_TOKEN_KEY = "refresh_token";

// Об'єкт-обгортка для зручної та централізованої роботи з токенами в localStorage
export const tokenStorage = {
  // Отримуємо поточний access-токен (використовується для заголовка Authorization: Bearer ...)
  getAccess: () => localStorage.getItem(ACCESS_TOKEN_KEY),
  // Отримуємо поточний refresh-токен (використовується для оновлення access-токена)
  getRefresh: () => localStorage.getItem(REFRESH_TOKEN_KEY),
  // Зберігаємо обидва токени одразу після успішного входу через /api/auth/login/
  setTokens: (access: string, refresh: string) => {
    localStorage.setItem(ACCESS_TOKEN_KEY, access);
    localStorage.setItem(REFRESH_TOKEN_KEY, refresh);
  },
  // Видаляємо обидва токени при виході з акаунта або якщо refresh-токен теж недійсний
  clear: () => {
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
  },
};

// Створюємо окремий екземпляр axios з базовою адресою нашого API та стандартним JSON-заголовком
export const apiClient = axios.create({
  // Беремо URL зі змінної середовища VITE_API_URL, а якщо її раптом немає — підставляємо локальний бекенд
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000/api",
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor (перехоплювач запиту): спрацьовує ПЕРЕД відправкою кожного запиту через apiClient.
// Дозволяє автоматично прикріпити JWT access-токен до захищених запитів, не дублюючи цей код у кожній функції.
apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  // Перевіряємо, чи є збережений access-токен у localStorage
  const token = tokenStorage.getAccess();
  // Якщо токен існує і є об'єкт заголовків config.headers — додаємо заголовок формату Bearer <token>,
  // який очікує djangorestframework-simplejwt на бекенді
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  // Обов'язково повертаємо конфігурацію запиту далі по ланцюжку
  return config;
});

// Розширюємо тип конфігурації запиту прапорцем _retry, щоб знати, чи ми вже намагалися повторити
// цей конкретний запит після оновлення токена (захист від нескінченного циклу повторів при 401)
interface RetryableConfig extends InternalAxiosRequestConfig {
  _retry?: boolean;
}

// Response interceptor (перехоплювач відповіді): приймає два колбеки —
// перший для успішних відповідей (2xx), другий для помилок (4xx, 5xx)
apiClient.interceptors.response.use(
  // Якщо відповідь успішна — просто повертаємо її без змін
  (response) => response,
  // Якщо сталася помилка — перевіряємо, чи не протух access-токен (HTTP 401 Unauthorized)
  async (error: AxiosError) => {
    // Отримуємо конфігурацію вихідного запиту, який завершився помилкою
    const originalRequest = error.config as RetryableConfig | undefined;
    // Дістаємо refresh-токен, щоб спробувати отримати новий access-токен
    const refreshToken = tokenStorage.getRefresh();

    // Перевіряємо умови для автоматичного оновлення токена:
    // 1) статус відповіді саме 401;
    // 2) відомий вихідний запит originalRequest;
    // 3) ми ще не робили повторну спробу для цього запиту (!_retry);
    // 4) є збережений refreshToken;
    // 5) помилка виникла не під час самого логіну чи оновлення токена (щоб не зациклитися на /auth/login/ або /auth/refresh/)
    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      refreshToken &&
      !originalRequest.url?.includes("/auth/login/") &&
      !originalRequest.url?.includes("/auth/refresh/")
    ) {
      // Позначаємо запит як такий, що вже проходить повторну спробу
      originalRequest._retry = true;
      try {
        // Використовуємо чистий axios.post (не apiClient), щоб уникнути повторного спрацювання інтерсепторів
        const res = await axios.post<{ access: string }>(
          `${apiClient.defaults.baseURL}/auth/refresh/`,
          { refresh: refreshToken }
        );
        // Зберігаємо свіжий access-токен у localStorage
        localStorage.setItem(ACCESS_TOKEN_KEY, res.data.access);
        // Підставляємо новий токен у заголовок Authorization вихідного запиту
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${res.data.access}`;
        }
        // Повторюємо вихідний запит уже з новим access-токеном і повертаємо результат викликаючому коду
        return apiClient(originalRequest);
      } catch {
        // Якщо refresh-токен теж недійсний або протух — чистимо сховище токенів і перенаправляємо на /login
        tokenStorage.clear();
        window.location.href = "/login";
      }
    }

    // Якщо оновити токен не вдалося або помилка інша (наприклад, 400 чи 403) — прокидаємо помилку далі
    return Promise.reject(error);
  }
);