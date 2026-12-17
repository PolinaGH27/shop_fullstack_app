// Описуємо TypeScript-інтерфейс користувача, який відповідає полям UserProfileSerializer та UserRegisterSerializer у Django
export interface User {
  // Унікальний числовий ідентифікатор користувача з бази даних MySQL
  id: number;
  // Логін користувача для входу в систему
  username: string;
  // Електронна пошта користувача
  email: string;
  // Ім'я користувача
  first_name: string;
  // Прізвище користувача
  last_name: string;
  // Роль користувача (наприклад, звичайний покупець або адміністратор; задається на сервері)
  role: string;
  // Необов'язкове поле (?) дати реєстрації — воно є у відповіді /api/auth/me/, але відсутнє при реєстрації
  date_joined?: string;
}

// Інтерфейс категорії товарів, що відповідає CategorySerializer
export interface Category {
  // Первинний ключ категорії в БД
  id: number;
  // Назва категорії (наприклад, "Смартфони")
  name: string;
  // Унікальний слаг для URL та фільтрації (наприклад, "smartphones")
  slug: string;
}

// Інтерфейс товару, що відповідає ProductSerializer
export interface Product {
  // Унікальний ID товару
  id: number;
  // Назва товару
  title: string;
  // Опис товару
  description: string;
  // Ціна у вигляді рядка: DRF серіалізує DecimalField у JSON як рядок (наприклад, "19999.00"),
  // щоб уникнути втрати точності дрібних чисел у JavaScript Number / IEEE-754
  price: string;
  // Кількість одиниць товару на складі (використовується для перевірки доступності при додаванні в кошик)
  stock: number;
  // Чи активний товар для вітрини (неактивні товари бачить лише адміністратор)
  is_active: boolean;
  // Вкладений об'єкт категорії або null, якщо категорію не вказано / видалено (SET_NULL)
  category: Category | null;
  // Дата та час створення запису в ISO-форматі
  created_at: string;
  // Дата та час останнього оновлення запису
  updated_at: string;
}

// Інтерфейс коментаря до товару, що відповідає CommentSerializer
export interface Comment {
  // ID коментаря
  id: number;
  // ID товару, до якого залишено коментар
  product: number;
  // ID автора коментаря (користувача)
  author: number;
  // Ім'я/логін автора, яке сервер підставляє через source="author.username"
  author_username: string;
  // Оцінка товару (наприклад, від 1 до 5) або null, якщо оцінку не поставили
  rating: number | null;
  // Текст відгуку/коментаря
  text: string;
  // Дата та час створення коментаря
  created_at: string;
}

// Інтерфейс однієї позиції всередині кошика, що відповідає CartItemSerializer
export interface CartItem {
  // ID запису позиції в кошику (потрібен для PATCH /api/cart/items/<item_id>/ та DELETE /api/cart/items/<item_id>/)
  id: number;
  // Повний об'єкт товару, який лежить у цій позиції кошика
  product: Product;
  // Кількість цього товару в кошику
  quantity: number;
  // Сума за цю позицію (quantity * price) у вигляді рядка з бекенда (DecimalField)
  subtotal: string;
}

// Інтерфейс усього кошика покупця, що відповідає CartSerializer
export interface Cart {
  // ID кошика
  id: number;
  // ID користувача-власника кошика
  user: number;
  // Масив позицій (товар + кількість + subtotal) у кошику
  items: CartItem[];
  // Загальна кількість одиниць усіх товарів у кошику (сума quantity по всіх items)
  total_items: number;
  // Загальна сума кошика у вигляді рядка (DecimalField)
  total_price: string;
  // Час останнього оновлення кошика
  updated_at: string;
}