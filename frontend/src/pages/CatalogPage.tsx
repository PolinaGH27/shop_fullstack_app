import React, { useEffect, useState } from "react";
import { productsApi } from "../api/products";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import type { Category, Product } from "../types/shop";

interface CatalogPageProps {
  selectedProductId: number | null;
  onSelectProduct: (productId: number) => void;
  onRequireLogin: () => void;
  onNotify: (message: string) => void;
}

export const CatalogPage: React.FC<CatalogPageProps> = ({
  selectedProductId,
  onSelectProduct,
  onRequireLogin,
  onNotify,
}) => {
  const { user } = useAuth();
  const { addToCart } = useCart();

  // Список категорій і поточний обраний slug (порожній рядок = усі категорії)
  const [categories, setCategories] = useState<Category[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("");

  // Список товарів, стани завантаження та помилок
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // ID товару, який зараз додається у кошик (щоб заблокувати кнопку на час запиту)
  const [addingProductId, setAddingProductId] = useState<number | null>(null);

  // Завантажуємо категорії один раз при монтуванні компонента
  useEffect(() => {
    let cancelled = false;

    productsApi
      .getCategories()
      .then((data) => {
        if (!cancelled) {
          setCategories(data);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setCategories([]);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  // Перезавантажуємо товари щоразу, коли змінюється обрана категорія
  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);

    const params = selectedCategory ? { category: selectedCategory } : undefined;

    productsApi
      .getProducts(params)
      .then((data) => {
        if (cancelled) return;
        setProducts(data);
        if (data.length > 0 && selectedProductId === null) {
          onSelectProduct(data[0].id);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setError("Не вдалося завантажити каталог товарів.");
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [selectedCategory, selectedProductId, onSelectProduct]);

  const handleAddClick = async (product: Product) => {
    if (!user) {
      onRequireLogin();
      return;
    }

    if (product.stock <= 0) {
      onNotify(`Товару «${product.title}» немає на складі.`);
      return;
    }

    setAddingProductId(product.id);
    try {
      await addToCart(product.id, 1);
      onNotify(`Додано до кошика: ${product.title}`);
    } catch (err: unknown) {
      const apiErr = err as {
        response?: { data?: { detail?: string; non_field_errors?: string[] } };
      };
      const message =
        apiErr.response?.data?.detail ||
        apiErr.response?.data?.non_field_errors?.[0] ||
        "Не вдалося додати товар до кошика.";
      onNotify(message);
    } finally {
      setAddingProductId(null);
    }
  };

  return (
    <section>
      {/* Панель фільтрації за категоріями */}
      <div
        style={{
          display: "flex",
          gap: 8,
          marginBottom: 20,
          flexWrap: "wrap",
          alignItems: "center",
        }}
      >
        <button
          type="button"
          onClick={() => setSelectedCategory("")}
          style={{ fontWeight: selectedCategory === "" ? "bold" : "normal" }}
        >
          Усі категорії
        </button>

        {categories.map((category) => {
          const isActive = selectedCategory === category.slug;
          return (
            <button
              key={category.id}
              type="button"
              onClick={() => setSelectedCategory(category.slug)}
              style={{ fontWeight: isActive ? "bold" : "normal" }}
            >
              {category.name}
            </button>
          );
        })}
      </div>

      {loading && <p>Завантаження товарів...</p>}
      {error && <p style={{ color: "#f87171" }}>{error}</p>}

      {!loading && !error && products.length === 0 && (
        <p>У вибраній категорії поки немає товарів.</p>
      )}

      {!loading && !error && products.length > 0 && (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))",
            gap: 16,
          }}
        >
          {products.map((product) => {
            const isOutOfStock = product.stock <= 0;
            const isAdding = addingProductId === product.id;
            const isSelected = selectedProductId === product.id;

            return (
              <article
                key={product.id}
                style={{
                  border: isSelected ? "2px solid #60a5fa" : "1px solid #444",
                  borderRadius: 8,
                  padding: 16,
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                  gap: 12,
                }}
              >
                <div>
                  <div style={{ fontSize: 12, opacity: 0.75 }}>
                    {product.category?.name ?? "Без категорії"} • На складі: {product.stock} шт.
                  </div>
                  <h2 style={{ margin: "6px 0", fontSize: 18 }}>{product.title}</h2>
                  <p style={{ margin: "0 0 8px", fontSize: 14, opacity: 0.9 }}>
                    {product.description}
                  </p>
                  <div style={{ fontWeight: "bold", fontSize: 16 }}>{product.price} грн</div>
                </div>

                <div style={{ display: "flex", gap: 8 }}>
                  <button
                    type="button"
                    disabled={isOutOfStock || isAdding}
                    onClick={() => handleAddClick(product)}
                  >
                    {isOutOfStock
                      ? "Немає на складі"
                      : isAdding
                      ? "Додавання..."
                      : "У кошик"}
                  </button>

                  <button type="button" onClick={() => onSelectProduct(product.id)}>
                    Коментарі
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
};