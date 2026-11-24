# Імпортуємо модуль admin для реєстрації моделей у панелі адміністратора Django
from django.contrib import admin

# Імпортуємо стандартний клас UserAdmin під псевдонімом BaseUserAdmin, щоб зберегти всю стандартну логіку роботи з паролями та правами
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

# Імпортуємо нашу кастомну модель користувача з поточного додатка users
from .models import User


# Декоратор @admin.register(User) реєструє модель User та прив'язує до неї клас налаштувань UserAdmin
@admin.register(User)
class UserAdmin(BaseUserAdmin):
  # Додаємо до стандартних секцій редагування користувача новий блок із полем "role"
  fieldsets = BaseUserAdmin.fieldsets + (
      ("Роль у магазині", {"fields": ("role",)}),
  )
  # Додаємо поле "role" також у форму створення нового користувача в адмінці
  add_fieldsets = BaseUserAdmin.add_fieldsets + (
      ("Роль у магазині", {"fields": ("role",)}),
  )
  # Задаємо колонки, які відображатимуться у загальному списку користувачів
  list_display = ("username", "email", "role", "is_staff", "is_active")
  # Додаємо праву панель фільтрів за роллю, статусом персоналу та активністю акаунта
  list_filter = ("role", "is_staff", "is_active")