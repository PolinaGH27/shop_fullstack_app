import React, { useEffect, useState } from "react";
import { productsApi } from "./api/products";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { CartProvider, useCart } from "./context/CartContext";
import type { Category, Comment, Product } from "./types/shop";
import { CatalogPage } from "./pages/CatalogPage";


type Tab = "catalog" | "cart" | "auth";

const ShopContent: React.FC = () => {
  const { user, loading: authLoading, login, register, logout } = useAuth();
  const {
    cart,
    loading: cartLoading,
    addToCart,
    updateQuantity,
    removeItem,
    clearCart,
  } = useCart();

  const [activeTab, setActiveTab] = useState<Tab>("catalog");

  // Стан каталогу та категорій
  const [categories, setCategories] = useState<Category[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [catalogLoading, setCatalogLoading] = useState<boolean>(true);
  const [catalogError, setCatalogError] = useState<string | null>(null);

  // Стан коментарів обраного товару
  const [selectedProductId, setSelectedProductId] = useState<number | null>(null);
  const [comments, setComments] = useState<Comment[]>([]);
  const [commentText, setCommentText] = useState<string>("");
  const [commentRating, setCommentRating] = useState<number>(5);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  // Стан форми логіну / реєстрації
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState<string>("");
  const [email, setEmail] = useState<string>("");
  const [password, setPassword] = useState<string>("");
  const [passwordConfirm, setPasswordConfirm] = useState<string>("");
  const [authError, setAuthError] = useState<string | null>(null);

  // Завантаження категорій
  useEffect(() => {
    productsApi
      .getCategories()
      .then(setCategories)
      .catch(() => {
        // Категорії можуть бути порожніми або недоступними — не блокуємо каталог
      });
  }, []);

  // Завантаження товарів з урахуванням обраної категорії
  useEffect(() => {
    setCatalogLoading(true);
    setCatalogError(null);
    const params = selectedCategory ? { category: selectedCategory } : undefined;
    productsApi
      .getProducts(params)
      .then((data) => {
        setProducts(data);
        if (data.length > 0 && selectedProductId === null) {
          setSelectedProductId(data[0].id);
        }
      })
      .catch(() => {
        setCatalogError(
          "Не вдалося завантажити товари з API. Перевірте, чи запущено бекенд і CORS."
        );
      })
      .finally(() => setCatalogLoading(false));
  }, [selectedCategory, selectedProductId]);

  // Завантаження коментарів для активного товару
  useEffect(() => {
    if (!selectedProductId) return;
    productsApi
      .getComments(selectedProductId)
      .then(setComments)
      .catch(() => setComments([]));
  }, [selectedProductId]);

  const handleAddToCart = async (productId: number) => {
    setStatusMessage(null);
    if (!user) {
      setActiveTab("auth");
      setAuthError("Щоб додати товар у кошик, увійдіть в акаунт.");
      return;
    }
    try {
      await addToCart(productId, 1);
      setStatusMessage("Товар додано до кошика.");
    } catch (err: unknown) {
      const detail =
        (err as { response?: { data?: { detail?: string; non_field_errors?: string[] } } })
          ?.response?.data?.detail ||
        (err as { response?: { data?: { non_field_errors?: string[] } } })?.response?.data
          ?.non_field_errors?.[0] ||
        "Не вдалося додати товар у кошик.";
      setStatusMessage(detail);
    }
  };

  const handleCommentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProductId || !commentText.trim()) return;
    if (!user) {
      setActiveTab("auth");
      setAuthError("Увійдіть, щоб залишити коментар.");
      return;
    }
    try {
      const created = await productsApi.addComment(selectedProductId, {
        text: commentText.trim(),
        rating: commentRating,
      });
      setComments((prev) => [created, ...prev]);
      setCommentText("");
      setStatusMessage("Коментар додано.");
    } catch {
      setStatusMessage("Не вдалося додати коментар.");
    }
  };

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    console.log("1. Натиснуто Увійти:", { authMode, username }); // <-- додайте для перевірки
    try {
      if (authMode === "login") {
        await login({ username, password });
        setPassword("");
        setActiveTab("catalog");
      } else {
        await register({
          username,
          email,
          password,
          password_confirm: passwordConfirm,
        });
        await login({ username, password });
        setPassword("");
        setPasswordConfirm("");
        setActiveTab("catalog");
      }
    } catch (err: any) {
      console.error("ДЕТАЛІ ПОМИЛКИ:", err);
      console.error("СТАТУС:", err?.response?.status);
      console.error("ВІДПОВІДЬ СЕРВЕРА:", err?.response?.data);
      setAuthError("Помилка входу або реєстрації. Перевірте введені дані.");
    }
  };

  const selectedProduct =
    products.find((item) => item.id === selectedProductId) || null;

  return (
    <div style={{ maxWidth: 1040, margin: "0 auto", padding: 24, fontFamily: "sans-serif" }}>
      <header
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: "1px solid #444",
          paddingBottom: 16,
          marginBottom: 24,
        }}
      >
        <h1 style={{ margin: 0, fontSize: 24 }}>Fullstack Магазин: Django + React</h1>
        <nav style={{ display: "flex", gap: 12 }}>
          <button type="button" onClick={() => setActiveTab("catalog")}>
            Каталог
          </button>
          <button type="button" onClick={() => setActiveTab("cart")}>
            Кошик ({cart?.total_items ?? 0})
          </button>
          <button type="button" onClick={() => setActiveTab("auth")}>
            {authLoading ? "..." : user ? `Профіль (${user.username})` : "Увійти"}
          </button>
        </nav>
      </header>

      {statusMessage && (
        <div
          style={{
            padding: 12,
            marginBottom: 16,
            border: "1px solid #666",
            borderRadius: 6,
          }}
        >
          {statusMessage}
        </div>
      )}

      {activeTab === "catalog" && (
        <div>
          <CatalogPage
            selectedProductId={selectedProductId}
            onSelectProduct={(id) => setSelectedProductId(id)}
            onRequireLogin={() => {
              setAuthError("Увійдіть в акаунт, щоб додавати товари в кошик.");
              setActiveTab("auth");
            }}
            onNotify={(message) => setStatusMessage(message)}
          />

          {selectedProduct && (
            <section style={{ marginTop: 32, borderTop: "1px solid #444", paddingTop: 20 }}>
              <h3>Коментарі до товару: {selectedProduct.title}</h3>
              <form
                onSubmit={handleCommentSubmit}
                style={{ display: "grid", gap: 8, maxWidth: 480, marginBottom: 16 }}
              >
                <label>
                  Оцінка (1–5):{" "}
                  <select
                    value={commentRating}
                    onChange={(e) => setCommentRating(Number(e.target.value))}
                  >
                    {[5, 4, 3, 2, 1].map((n) => (
                      <option key={n} value={n}>
                        {n}
                      </option>
                    ))}
                  </select>
                </label>
                <textarea
                  rows={3}
                  placeholder="Напишіть ваш відгук..."
                  value={commentText}
                  onChange={(e) => setCommentText(e.target.value)}
                />
                <button type="submit">Надіслати коментар</button>
              </form>

              {comments.length === 0 ? (
                <p style={{ opacity: 0.75 }}>Коментарів поки немає.</p>
              ) : (
                <ul style={{ listStyle: "none", padding: 0, display: "grid", gap: 10 }}>
                  {comments.map((c) => (
                    <li key={c.id} style={{ border: "1px solid #333", padding: 12, borderRadius: 6 }}>
                      <strong>{c.author_username}</strong>{" "}
                      {c.rating !== null && <span>• Оцінка: {c.rating}/5</span>}
                      <p style={{ margin: "6px 0 0" }}>{c.text}</p>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          )}
        </div>
      )}

      {activeTab === "cart" && (
        <div>
          <h2>Кошик</h2>
          {!user && <p>Увійдіть в акаунт, щоб переглядати та змінювати кошик.</p>}
          {user && cartLoading && <p>Завантаження кошика...</p>}
          {user && cart && (
            <div>
              {cart.items.length === 0 ? (
                <p>Кошик порожній.</p>
              ) : (
                <div style={{ display: "grid", gap: 12 }}>
                  {cart.items.map((item) => (
                    <div
                      key={item.id}
                      style={{
                        display: "flex",
                        justifyContent: "space-between",
                        alignItems: "center",
                        border: "1px solid #444",
                        padding: 12,
                        borderRadius: 6,
                      }}
                    >
                      <div>
                        <strong>{item.product.title}</strong> — {item.product.price} грн за шт.
                        <div>Сума за позицію: {item.subtotal} грн</div>
                      </div>
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        <button
                          type="button"
                          onClick={() =>
                            item.quantity > 1
                              ? updateQuantity(item.id, item.quantity - 1)
                              : removeItem(item.id)
                          }
                        >
                          -
                        </button>
                        <span>{item.quantity}</span>
                        <button
                          type="button"
                          onClick={() => updateQuantity(item.id, item.quantity + 1)}
                        >
                          +
                        </button>
                        <button type="button" onClick={() => removeItem(item.id)}>
                          Видалити
                        </button>
                      </div>
                    </div>
                  ))}
                  <div style={{ fontWeight: "bold", fontSize: 18 }}>
                    Разом до сплати: {cart.total_price} грн (товарів: {cart.total_items})
                  </div>
                  <button
                    type="button"
                    onClick={() => clearCart()}
                    style={{ width: "fit-content" }}
                  >
                    Очистити кошик
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {activeTab === "auth" && (
        <div style={{ maxWidth: 420 }}>
          {user ? (
            <div style={{ border: "1px solid #444", padding: 16, borderRadius: 8 }}>
              <h2>Профіль користувача</h2>
              <p>
                <strong>Логін:</strong> {user.username}
              </p>
              <p>
                <strong>Email:</strong> {user.email}
              </p>
              <p>
                <strong>Роль:</strong> {user.role}
              </p>
              <button type="button" onClick={logout}>
                Вийти
              </button>
            </div>
          ) : (
            <div>
              <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
                <button
                  type="button"
                  onClick={() => setAuthMode("login")}
                  style={{ fontWeight: authMode === "login" ? "bold" : "normal" }}
                >
                  Вхід
                </button>
                <button
                  type="button"
                  onClick={() => setAuthMode("register")}
                  style={{ fontWeight: authMode === "register" ? "bold" : "normal" }}
                >
                  Реєстрація
                </button>
              </div>

              {authError && <p style={{ color: "#f87171" }}>{authError}</p>}

              <form onSubmit={handleAuthSubmit} style={{ display: "grid", gap: 10 }}>
                <input
                  type="text"
                  placeholder="Логін (username)"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                />
                {authMode === "register" && (
                  <input
                    type="email"
                    placeholder="Email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                  />
                )}
                <input
                  type="password"
                  placeholder="Пароль"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
                {authMode === "register" && (
                  <input
                    type="password"
                    placeholder="Підтвердження пароля"
                    value={passwordConfirm}
                    onChange={(e) => setPasswordConfirm(e.target.value)}
                    required
                  />
                )}
                <button type="submit">
                  {authMode === "login" ? "Увійти" : "Зареєструватися"}
                </button>
              </form>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
export function App() {
  return (
    <AuthProvider>
      <CartProvider>
        <ShopContent />
      </CartProvider>
    </AuthProvider>
  );
}

export default App;