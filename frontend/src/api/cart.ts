// Імпортуємо тип Cart, який повертається після кожної операції з кошиком
import type { Cart } from "../types/shop";
// Імпортуємо налаштований клієнт з автоматичним Bearer-токеном
import { apiClient } from "./client";

// Сервісний модуль для всіх операцій із кошиком поточного користувача
export const cartApi = {
  // Отримуємо актуальний стан кошика користувача (GET /api/cart/)
  async getCart(): Promise<Cart> {
    const { data } = await apiClient.get<Cart>("/cart/");
    return data;
  },

  // Додаємо товар у кошик або збільшуємо його кількість, якщо товар уже там є
  // (POST /api/cart/items/ з тілом { product_id, quantity })
  async addItem(productId: number, quantity = 1): Promise<Cart> {
    const { data } = await apiClient.post<Cart>("/cart/items/", {
      product_id: productId,
      quantity,
    });
    return data;
  },

  // Змінюємо кількість конкретної позиції в кошику (PATCH /api/cart/items/<itemId>/)
  async updateItemQuantity(itemId: number, quantity: number): Promise<Cart> {
    const { data } = await apiClient.patch<Cart>(`/cart/items/${itemId}/`, {
      quantity,
    });
    return data;
  },

  // Видаляємо конкретну позицію з кошика (DELETE /api/cart/items/<itemId>/)
  async removeItem(itemId: number): Promise<Cart> {
    const { data } = await apiClient.delete<Cart>(`/cart/items/${itemId}/`);
    return data;
  },

  // Повністю очищаємо кошик користувача (DELETE /api/cart/)
  async clearCart(): Promise<Cart> {
    const { data } = await apiClient.delete<Cart>("/cart/");
    return data;
  },
};