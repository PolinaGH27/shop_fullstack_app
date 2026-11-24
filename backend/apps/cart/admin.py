from django.contrib import admin

# Імпортуємо моделі кошика та позиції кошика з поточного додатка cart
from .models import Cart, CartItem


# TabularInline дозволяє редагувати позиції кошика прямо всередині картки самого кошика у вигляді таблиці
class CartItemInline(admin.TabularInline):
  model = CartItem
  # extra = 0 означає, що не додавати порожніх зайвих рядків для нових товарів за замовчуванням
  extra = 0


# Реєструємо модель Cart в адмінці
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
  # Показуємо власника кошика, обчислювану загальну суму (property total_price) та дату оновлення
  list_display = ("user", "total_price", "updated_at")
  # Підключаємо таблицю товарів усередині сторінки редагування кошика
  inlines = [CartItemInline]


# Окремо реєструємо модель CartItem, щоб позиції можна було переглядати й фільтрувати самостійно
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
  # Показуємо кошик, товар, кількість і підсумок за позицією (property subtotal)
  list_display = ("cart", "product", "quantity", "subtotal")