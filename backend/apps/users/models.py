from django.db import models

# Create your models here.
# Імпортуємо базовий клас користувача Django, який уже містить поля username, password, email, first_name, last_name тощо
from django.contrib.auth.models import AbstractUser
# Імпортуємо модуль models для опису полів та поведінки таблиці в базі даних
from django.db import models


# Створюємо власну модель користувача замість стандартної, щоб додати поле ролі
class User(AbstractUser):
    # Внутрішній клас TextChoices задає безпечний набір допустимих ролей у БД
    class Role(models.TextChoices):
        USER = "user", "Покупець"          # Перше значення — у БД, друге — читабельна назва
        ADMIN = "admin", "Адміністратор"

    # Поле ролі: рядок до 20 символів, обмежений варіантами Role.choices, за замовчуванням — покупець
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER,
        verbose_name="Роль",  # Людська назва поля для адмінки та форм
    )

    # @property дозволяє звертатися до методу як до звичайного атрибута: user.is_shop_admin (без дужок)
    @property
    def is_shop_admin(self) -> bool:
        # Повертає True, якщо користувач має роль адміна магазину або є суперкористувачем Django
        return self.role == self.Role.ADMIN or self.is_superuser