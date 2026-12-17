"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# Імпортуємо вбудований об'єкт admin для маршруту панелі адміністратора Django
from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

# Головний список URL-шляхів усього бекенду
urlpatterns = [
# Усі запити на http://localhost:8000/admin/ йдуть в адмінку Django
    path("admin/", admin.site.urls),
# Усі запити, що починаються з http://localhost:8000/api/, передаються далі у файл apps/products/urls.py.
# Наприклад, /api/products/ потрапить у ProductViewSet, а /api/categories/ — у CategoryViewSet.
    path("api/", include("apps.products.urls")),
# Усі маршрути кошика підключаються під префіксом /api/cart/
# (наприклад, /api/cart/, /api/cart/items/, /api/cart/items/<int:item_id>/)
    path("api/cart/", include("apps.cart.urls")),
# Кастомні маршрути користувачів (реєстрація та профіль) за адресою /api/auth/register/ та /api/auth/me/
    path("api/auth/", include("apps.users.urls")),
# Ендпоїнти JWT-автентифікації для отримання та оновлення токенів
    path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

]