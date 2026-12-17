# include дозволяє підключати набори URL-шляхів з інших модулів, а path — описувати конкретні маршрути
from django.urls import include, path

# DefaultRouter у DRF автоматично генерує всі стандартні REST-шляхи для ViewSet-ів
# (наприклад, /products/ та /products/<pk>/), а також створює кореневу сторінку зі списком ендпоїнтів API
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    ProductCommentDetailView,
    ProductCommentListCreateView,
    ProductViewSet,
)

# Створюємо екземпляр роутера
router = DefaultRouter()

# Реєструємо префікс "categories" для CategoryViewSet.
# basename="category" задає базове ім'я для генерації імен маршрутів (reverse/URL names: category-list, category-detail).
router.register(r"categories", CategoryViewSet, basename="category")

# Реєструємо префікс "products" для ProductViewSet (імена маршрутів будуть product-list, product-detail тощо).
router.register(r"products", ProductViewSet, basename="product")

# Django шукає у кожному urls.py список urlpatterns, щоб визначити доступні адреси
# Оскільки цей файл уже підключено у backend/core/urls.py через path("api/", include("apps.products.urls")),
# усі шляхи тут автоматично отримують префікс /api/
urlpatterns = [
    # Підключаємо згенеровані роутером маршрути для категорій і товарів
    path("", include(router.urls)),
    # Вкладений маршрут для списку та створення коментарів конкретного товару:
    # GET або POST на /api/products/<int:product_id>/comments/
    path(
        "products/<int:product_id>/comments/",
        ProductCommentListCreateView.as_view(),
        name="product-comment-list-create",
    ),
    # Вкладений маршрут для видалення конкретного коментаря конкретного товару:
    # DELETE на /api/products/<int:product_id>/comments/<int:comment_id>/
    path(
        "products/<int:product_id>/comments/<int:comment_id>/",
        ProductCommentDetailView.as_view(),
        name="product-comment-detail",
    ),
]