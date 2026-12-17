// Імпортуємо типи сутностей каталогу та коментарів
import type { Category, Comment, Product } from "../types/shop";
// Імпортуємо базовий клієнт axios
import { apiClient } from "./client";

// Сервісний модуль для запитів до категорій, товарів та коментарів
export const productsApi = {
  // Отримуємо повний список категорій (GET /api/categories/)
  async getCategories(): Promise<Category[]> {
    const { data } = await apiClient.get<Category[]>("/categories/");
    return data;
  },

  // Отримуємо список товарів (GET /api/products/) з опціональними параметрами фільтрації
  // (наприклад, { category: "smartphones" } або { category_id: 2 })
  async getProducts(params?: {
    category?: string;
    category_id?: number;
  }): Promise<Product[]> {
    const { data } = await apiClient.get<Product[]>("/products/", { params });
    return data;
  },

  // Отримуємо детальну інформацію про один товар за його ID (GET /api/products/<id>/)
  async getProduct(id: number): Promise<Product> {
    const { data } = await apiClient.get<Product>(`/products/${id}/`);
    return data;
  },

  // Отримуємо всі коментарі до конкретного товару (GET /api/products/<productId>/comments/)
  async getComments(productId: number): Promise<Comment[]> {
    const { data } = await apiClient.get<Comment[]>(
      `/products/${productId}/comments/`
    );
    return data;
  },

  // Додаємо новий коментар до товару від імені авторизованого користувача
  // (POST /api/products/<productId>/comments/)
  async addComment(
    productId: number,
    payload: { text: string; rating?: number | null }
  ): Promise<Comment> {
    const { data } = await apiClient.post<Comment>(
      `/products/${productId}/comments/`,
      payload
    );
    return data;
  },

  // Видаляємо коментар (DELETE /api/products/<productId>/comments/<commentId>/)
  async deleteComment(productId: number, commentId: number): Promise<void> {
    await apiClient.delete(`/products/${productId}/comments/${commentId}/`);
  },
};