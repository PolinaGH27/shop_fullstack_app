from django.contrib import admin

# Імпортуємо моделі категорії, коментаря та товару з поточного додатка products
from .models import Category, Comment, Product


# Реєструємо модель Category в адмінці
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
  # Показуємо у списку категорій назву та її URL-слаг
  list_display = ("name", "slug")
  # Автоматично заповнює поле slug на основі введеного поля name під час створення/редагування
  prepopulated_fields = {"slug": ("name",)}


# Реєструємо модель Product в адмінці
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
  # Колонки у списку товарів: назва, категорія, ціна, залишок, чи активний, дата створення
  list_display = (
      "title",
      "category",
      "price",
      "stock",
      "is_active",
      "created_at",
  )
  # Фільтри праворуч: за активністю товару та за категорією
  list_filter = ("is_active", "category")
  # Поля, за якими працює рядок пошуку вгорі списку товарів
  search_fields = ("title", "description")


# Реєструємо модель Comment в адмінці
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
  # Колонки у списку коментарів: товар, автор, оцінка та дата публікації
  list_display = ("product", "author", "rating", "created_at")
  # Фільтри за оцінкою та датою створення
  list_filter = ("rating", "created_at")
  # Пошук по тексту коментаря, імені автора (__username) та назві товару (__title)
  search_fields = ("text", "author__username", "product__title")

  