# Імпортуємо path для опису URL-шляхів
from django.urls import path

# Імпортуємо в'юхи реєстрації та профілю з поточного додатка users
from .views import RegisterView, UserProfileView

# Маршрути додатка users (будуть підключені у core/urls.py під префіксом /api/auth/)
urlpatterns = [
    # POST /api/auth/register/ — реєстрація нового покупця
    path("register/", RegisterView.as_view(), name="auth-register"),
    # GET / PATCH / PUT /api/auth/me/ — перегляд і редагування профілю поточного користувача
    path("me/", UserProfileView.as_view(), name="auth-me"),
]
