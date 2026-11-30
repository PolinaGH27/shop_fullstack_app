from django.shortcuts import render

# Create your views here.
# Імпортуємо permissions (класи контролю доступу) та viewsets (готові набори обробників CRUD-операцій) з DRF
from rest_framework import permissions, viewsets

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


# Створюємо власний клас дозволу (Permission), наслідуючи permissions.BasePermission.
# Його логіка: переглядати каталог можуть усі, а створювати, редагувати чи видаляти — лише адміністратори.
class IsAdminOrReadOnly(permissions.BasePermission):
    """Дозволяє читання (GET, HEAD, OPTIONS) усім, а зміну даних — лише адмінам."""

    # Метод has_permission викликається DRF перед виконанням дій над в'юхою (список, створення, оновлення, видалення)
    def has_permission(self, request, view):
        # SAFE_METHODS — це безпечні методи, які не змінюють стан даних: GET, HEAD, OPTIONS.
        # Якщо це запит на читання — дозволяємо доступ будь-кому (навіть без авторизації).
        if request.method in permissions.SAFE_METHODS:
            return True

        # Для всіх інших методів (POST, PUT, PATCH, DELETE) дістаємо поточного користувача із запиту
        user = request.user

        # Якщо користувач не увійшов у систему (AnonymousUser) — одразу забороняємо зміну даних (401/403)
        if not user or not user.is_authenticated:
            return False

        # Перевіряємо, чи є користувач адміном магазину за нашою властивістю is_shop_admin або стандартним прапором is_staff.
        # getattr(..., False) безпечно повертає False, якщо раптом використається інша модель користувача без is_shop_admin.
        return bool(getattr(user, "is_shop_admin", False) or user.is_staff)


# ModelViewSet автоматично реалізує стандартні CRUD-дії:
# - list() -> GET /api/categories/ (список усіх категорій)
# - retrieve() -> GET /api/categories/<lookup>/ (одна категорія)
# - create() -> POST /api/categories/ (створення категорії)
# - update() / partial_update() -> PUT / PATCH /api/categories/<lookup>/ (оновлення)
# - destroy() -> DELETE /api/categories/<lookup>/ (видалення)
class CategoryViewSet(viewsets.ModelViewSet):
    # Базовий набір записів з бази даних, відсортований за назвою категорії в алфавітному порядку
    queryset = Category.objects.all().order_by("name")
    # Яким серіалізатором перетворювати дані категорії
    serializer_class = CategorySerializer
    # Підключаємо наш кастомний клас прав доступу
    permission_classes = [IsAdminOrReadOnly]
    # За замовчуванням DRF шукає окремий об'єкт по 'pk' (ID).
    # Вказавши lookup_field = "slug", ми кажемо шукати категорію за її слагом у URL (наприклад, /api/categories/electronics/).
    lookup_field = "slug"


# ViewSet для товарів інтернет-магазину
class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    # Замість статичного атрибута queryset перевизначаємо метод get_queryset(),
    # щоб динамічно формувати SQL-запит залежно від ролі користувача та query-параметрів в URL
    def get_queryset(self):
        # select_related("category") робить SQL JOIN із таблицею категорій одним запитом,
        # щоб при серіалізації кожного товару Django не робив окремий запит у БД за категорією (захист від N+1).
        queryset = Product.objects.select_related("category").all()

        # Перевіряємо, чи поточний запит робить адміністратор
        user = self.request.user
        is_admin = bool(
            user
            and user.is_authenticated
            and (getattr(user, "is_shop_admin", False) or user.is_staff)
        )

        # Звичайним покупцям і гостям показуємо лише активні товари (is_active=True),
        # приховані/архівні товари (is_active=False) бачить тільки адміністратор
        if not is_admin:
            queryset = queryset.filter(is_active=True)

        # Перевіряємо, чи передано в URL параметр фільтрації за слагом категорії, наприклад: /api/products/?category=phones
        category_slug = self.request.query_params.get("category")
        if category_slug:
            # Фільтруємо товари через зв'язок ForeignKey: product -> category -> slug
            queryset = queryset.filter(category__slug=category_slug)

        # Додатково підтримуємо фільтрацію за числовим ID категорії: /api/products/?category_id=3
        category_id = self.request.query_params.get("category_id")
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # Повертаємо сформований QuerySet (він «лінивий» і виконається в MySQL лише коли знадобляться дані)
        return queryset