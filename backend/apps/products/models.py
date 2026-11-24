from django.db import models

# Create your models here.
# settings дозволяє безпечно посилатися на активну модель користувача (AUTH_USER_MODEL)
from django.conf import settings
from django.db import models


# Модель категорії товарів (створює окрему таблицю products_category у MySQL)
class Category(models.Model):
    # unique=True забороняє дві категорії з однаковою назвою
    name = models.CharField(max_length=120, unique=True, verbose_name="Категорія")
    # SlugField зберігає URL-дружній ідентифікатор (наприклад, "noutbuky-ta-pk") для посилань і фільтрів
    slug = models.SlugField(max_length=140, unique=True)

    # Внутрішній клас Meta задає додаткові налаштування таблиці та відображення в адмінці
    class Meta:
        verbose_name = "Категорія"
        verbose_name_plural = "Категорії"

    # Визначає, як об'єкт категорії відображатиметься у вигляді рядка (наприклад, у випадаючих списках адмінки)
    def __str__(self) -> str:
        return self.name


# Модель товару інтернет-магазину
class Product(models.Model):
    # Зв'язок «багато товарів до однієї категорії» (ForeignKey)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,  # Якщо видалити категорію, товар не видалиться, а category стане NULL
        null=True,                  # Дозволяє зберігати NULL у базі даних
        blank=True,                 # Дозволяє залишати поле порожнім у формах/адмінці
        related_name="products",    # Дозволяє з категорії отримати всі її товари: category.products.all()
        verbose_name="Категорія",
    )
    # Коротка назва товару
    title = models.CharField(max_length=255, verbose_name="Назва")
    # TextField підходить для довгих описів без жорсткого ліміту довжини
    description = models.TextField(blank=True, verbose_name="Опис")
    # DecimalField обов'язковий для грошей: 10 цифр загалом, 2 знаки після коми (без похибок float)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Ціна")
    # PositiveIntegerField гарантує, що кількість на складі не може бути від'ємною
    stock = models.PositiveIntegerField(default=0, verbose_name="Залишок")
    # Прапорець доступності товару: дозволяє приховати товар із вітрини без видалення з БД
    is_active = models.BooleanField(default=True, verbose_name="Активний")
    # auto_now_add=True автоматично записує дату й час створення лише під час першого збереження запису
    created_at = models.DateTimeField(auto_now_add=True)
    # auto_now=True автоматично оновлює дату й час щоразу, коли запис зберігається заново
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товари"
        # Сортування за замовчуванням: спочатку найновіші товари (мінус означає зворотний порядок)
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


# Модель коментаря / відгуку користувача до товару
class Comment(models.Model):
    # Прив'язка коментаря до конкретного товару
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,  # Якщо видалити товар, автоматично видаляться і всі коментарі до нього
        related_name="comments",   # Дозволяє звертатися: product.comments.all()
        verbose_name="Товар",
    )
    # Прив'язка коментаря до автора (користувача з AUTH_USER_MODEL)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,  # Якщо видалити акаунт користувача, видаляться його коментарі
        related_name="comments",   # Дозволяє звертатися: user.comments.all()
        verbose_name="Автор",
    )
    # Текст самого коментаря
    text = models.TextField(verbose_name="Коментар")
    # Оцінка товару (мале ціле невід'ємне число, за замовчуванням 5)
    rating = models.PositiveSmallIntegerField(default=5, verbose_name="Оцінка (1-5)")
    # Час публікації коментаря
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Коментар"
        verbose_name_plural = "Коментарі"
        # Нові коментарі показуватимуться першими
        ordering = ["-created_at"]

    def __str__(self) -> str:
        # Формує короткий підпис у форматі «автор -> товар»
        return f"{self.author} -> {self.product}"