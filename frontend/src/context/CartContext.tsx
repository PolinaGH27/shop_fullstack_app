// Імпортуємо хуки та типи React
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";
// Імпортуємо сервіс запитів до кошика
import { cartApi } from "../api/cart";
// Імпортуємо тип кошика Cart
import type { Cart } from "../types/shop";
// Підключаємо useAuth, щоб знати, чи авторизований користувач (кошик доступний лише авторизованим)
import { useAuth } from "./AuthContext";

// Описуємо інтерфейс стану та дій, доступних через CartContext
interface CartContextValue {
  // Поточний кошик користувача або null, якщо користувач не авторизований чи кошик ще не завантажено
  cart: Cart | null;
  // Індикатор завантаження даних кошика
  loading: boolean;
  // Текст помилки (якщо виникла проблема при завантаженні кошика)
  error: string | null;
  // Повторне завантаження кошика з бекенду
  reloadCart: () => Promise<void>;
  // Додавання товару до кошика (або збільшення його кількості)
  addToCart: (productId: number, quantity?: number) => Promise<void>;
  // Зміна кількості конкретної позиції в кошику
  updateQuantity: (itemId: number, quantity: number) => Promise<void>;
  // Видалення позиції з кошика
  removeItem: (itemId: number) => Promise<void>;
  // Повне очищення кошика
  clearCart: () => Promise<void>;
}

// Створюємо контекст кошика
const CartContext = createContext<CartContextValue | undefined>(undefined);

// Провайдер стану кошика (має бути вкладений всередину AuthProvider, щоб мати доступ до useAuth())
export const CartProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  // Отримуємо поточного користувача з контексту авторизації
  const { user } = useAuth();
  // Стан об'єкта кошика
  const [cart, setCart] = useState<Cart | null>(null);
  // Стан завантаження
  const [loading, setLoading] = useState(false);
  // Стан помилки
  const [error, setError] = useState<string | null>(null);

  // Функція завантаження/оновлення кошика з сервера
  const reloadCart = useCallback(async () => {
    // Якщо користувач не авторизований — очищаємо локальний стан кошика і не робимо запит до /api/cart/
    if (!user) {
      setCart(null);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const data = await cartApi.getCart();
      setCart(data);
    } catch {
      setError("Не вдалося завантажити кошик.");
    } finally {
      setLoading(false);
    }
  }, [user]);

  // Щоразу, коли змінюється user (увійшов, вийшов або оновився профіль), синхронізуємо кошик
  useEffect(() => {
    reloadCart();
  }, [reloadCart]);

  // Додаємо товар у кошик через API і одразу записуємо оновлений кошик (з новими items та total_price) у state
  const addToCart = async (productId: number, quantity = 1) => {
    setError(null);
    const updated = await cartApi.addItem(productId, quantity);
    setCart(updated);
  };

  // Оновлюємо кількість позиції та оновлюємо стан кошика
  const updateQuantity = async (itemId: number, quantity: number) => {
    setError(null);
    const updated = await cartApi.updateItemQuantity(itemId, quantity);
    setCart(updated);
  };

  // Видаляємо позицію з кошика та оновлюємо стан кошика
  const removeItem = async (itemId: number) => {
    setError(null);
    const updated = await cartApi.removeItem(itemId);
    setCart(updated);
  };

  // Очищаємо весь кошик та оновлюємо стан кошика
  const clearCart = async () => {
    setError(null);
    const updated = await cartApi.clearCart();
    setCart(updated);
  };

  // Віддаємо стан і методи кошика дочірнім компонентам
  return (
    <CartContext.Provider
      value={{
        cart,
        loading,
        error,
        reloadCart,
        addToCart,
        updateQuantity,
        removeItem,
        clearCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
};

// Кастомний хук для зручного звернення до кошика в компонентах сторінок і шапки
export const useCart = () => {
  const ctx = useContext(CartContext);
  if (!ctx) {
    throw new Error("useCart має використовуватися всередині CartProvider");
  }
  return ctx;
};