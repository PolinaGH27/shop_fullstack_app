# Імпортуємо функцію path для опису URL-маршрутів у Django
from django.urls import path

# Імпортуємо наші три APIView-класи з поточного додатка cart
from .views import CartDetailView, CartItemAddView, CartItemDetailView

# Список маршрутів, що належать додатку cart (будуть додані після префікса /api/cart/)
urlpatterns = [
    # Порожній шлях "" тут означає корінь підключеного префікса, тобто /api/cart/ (GET або DELETE)
    path("", CartDetailView.as_view(), name="cart-detail"),
    # Маршрут /api/cart/items/ (POST — додати товар у кошик)
    path("items/", CartItemAddView.as_view(), name="cart-item-add"),
    # Динамічний маршрут /api/cart/items/<int:item_id>/, де <int:item_id> захоплює ціле число
    # та передає його як аргумент item_id у методи patch() і delete() в'юхи CartItemDetailView
    path("items/<int:item_id>/", CartItemDetailView.as_view(), name="cart-item-detail"),
]