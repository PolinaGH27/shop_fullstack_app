# include дозволяє підключати набори URL-шляхів з інших модулів, а path — описувати конкретні маршрути
from django.urls import include, path

# DefaultRouter у DRF автоматично генерує всі стандартні REST-шляхи для ViewSet-ів
# (наприклад, /products/ та /products/<pk>/), а також створює кореневу сторінку зі списком ендпоїнтів API
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ProductViewSet

# Створюємо екземпляр роутера
router = DefaultRouter()

# Реєструємо префікс "categories" для CategoryViewSet.
# basename="category" задає базове ім'я для генерації імен маршрутів (reverse/URL names: category-list, category-detail).
router.register(r"categories", CategoryViewSet, basename="category")

# Реєструємо префікс "products" для ProductViewSet (імена маршрутів будуть product-list, product-detail тощо).
router.register(r"products", ProductViewSet, basename="product")

# Django шукає у кожному urls.py список urlpatterns, щоб визначити доступні адреси
urlpatterns = [
    # Підключаємо всі згенеровані роутером URL-шляхи у поточний простір імен
    path("", include(router.urls)),
]