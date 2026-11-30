from django.shortcuts import render

# Create your views here.
# Імпортуємо transaction, щоб групувати кілька операцій з БД в одну атомарну транзакцію
# (або все виконається успішно, або жодна зміна не збережеться при збої)
from django.db import transaction

# get_object_or_404 шукає об'єкт у БД і, якщо не знаходить, автоматично повертає HTTP 404 Not Found
from django.shortcuts import get_object_or_404

# Імпортуємо класи прав доступу, HTTP-статуси, базовий клас APIView та Response для повернення JSON
from rest_framework import permissions, status, views
from rest_framework.response import Response

# Імпортуємо моделі кошика та позиції кошика
from .models import Cart, CartItem

# Імпортуємо наші серіалізатори
from .serializers import CartItemCreateUpdateSerializer, CartSerializer


# В'юха для роботи з самим кошиком поточного користувача:
# GET /api/cart/ — отримати кошик; DELETE /api/cart/ — очистити кошик
class CartDetailView(views.APIView):
  """Отримання поточного кошика користувача та повне очищення кошика."""

  # Доступ лише для автентифікованих користувачів (неавторизований отримає 401 Unauthorized)
  permission_classes = [permissions.IsAuthenticated]

  # Допоміжний "приватний" метод (починається з _) для отримання або створення кошика юзера
  def _get_or_create_cart(self, user):
    # prefetch_related("items__product__category") заздалегідь підтягує пов'язані позиції,
    # товари та їхні категорії окремими оптимізованими запитами замість десятків дрібних запитів у циклі.
    # get_or_create(user=user) повертає кортеж (cart_obj, created_bool), де created_bool нам не потрібен (використовуємо _).
    cart, _ = Cart.objects.prefetch_related(
        "items__product__category"
    ).get_or_create(user=user)
    # Повертаємо об'єкт кошика
    return cart

  # Обробник GET-запиту: повертає актуальний стан кошика авторизованого користувача
  def get(self, request):
    # Отримуємо або створюємо кошик для request.user (користувача з поточного запиту/JWT-токена)
    cart = self._get_or_create_cart(request.user)
    # Перетворюємо об'єкт Cart на JSON через CartSerializer
    serializer = CartSerializer(cart)
    # Повертаємо JSON-відповідь зі статусом 200 OK
    return Response(serializer.data, status=status.HTTP_200_OK)

  # Обробник DELETE-запиту: видаляє всі позиції з кошика, залишаючи сам порожній кошик
  def delete(self, request):
    # Дістаємо кошик поточного користувача
    cart = self._get_or_create_cart(request.user)
    # Видаляємо всі пов'язані позиції CartItem у цьому кошику одним SQL-запитом
    cart.items.all().delete()
    # Оновлюємо поле updated_at у кошика, щоб зафіксувати час зміни
    cart.save(update_fields=["updated_at"])
    # Серіалізуємо вже порожній кошик і повертаємо його актуальний стан у відповіді
    serializer = CartSerializer(cart)
    return Response(serializer.data, status=status.HTTP_200_OK)


# В'юха для додавання товару в кошик: POST /api/cart/items/
class CartItemAddView(views.APIView):
  """Додавання товару до кошика (або збільшення кількості, якщо товар уже є в кошику)."""

  # Тільки авторизований користувач може додавати товари до свого кошика
  permission_classes = [permissions.IsAuthenticated]

  # @transaction.atomic гарантує цілісність даних при одночасних запитах або помилках:
  # усередині цього блоку читання/оновлення/створення записів виконується як єдина транзакція.
  @transaction.atomic
  def post(self, request):
    # Передаємо вхідні дані запиту (request.data) у серіалізатор валідації
    serializer = CartItemCreateUpdateSerializer(data=request.data)
    # Якщо дані невалідні, raise_exception=True автоматично поверне 400 Bad Request з описом помилок
    serializer.is_valid(raise_exception=True)

    # Дістаємо провалідований об'єкт Product і кількість added_quantity
    product = serializer.validated_data["product"]
    added_quantity = serializer.validated_data["quantity"]

    # Отримуємо або створюємо кошик поточного користувача
    cart, _ = Cart.objects.get_or_create(user=request.user)

    # Шукаємо позицію з цим товаром у цьому кошику або створюємо нову з quantity=added_quantity.
    # Це узгоджується з обмеженням unique_product_in_cart: один товар у кошику = один рядок CartItem.
    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={"quantity": added_quantity},
    )

    # Якщо позиція вже існувала (created == False), не створюємо дублікат, а збільшуємо кількість
    if not created:
      # Нова сумарна кількість = поточна в кошику + та, що додається зараз
      new_quantity = item.quantity + added_quantity

      # Повторно перевіряємо залишок на складі вже для сумарної кількості (item.quantity + added_quantity),
      # адже початкова перевірка в серіалізаторі могла бачити лише added_quantity
      if (
          getattr(product, "stock", None) is not None
          and new_quantity > product.stock
      ):
        # Якщо сумарно перевищуємо склад — повертаємо 400 Bad Request і не змінюємо запис у БД
        return Response(
            {
                "detail": (
                    "Недостатньо товару на складі. Доступно:"
                    f" {product.stock} шт."
                )
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

      # Оновлюємо кількість у позиції та зберігаємо лише поле quantity у БД
      item.quantity = new_quantity
      item.save(update_fields=["quantity"])

    # Оновлюємо мітку часу останньої зміни кошика
    cart.save(update_fields=["updated_at"])

    # Повертаємо повний оновлений кошик (з усіма позиціями та новою загальною сумою)
    return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)


# В'юха для зміни кількості або видалення конкретної позиції:
# PATCH /api/cart/items/<item_id>/ та DELETE /api/cart/items/<item_id>/
class CartItemDetailView(views.APIView):
  """Зміна кількості конкретної позиції (PATCH) або її видалення з кошика (DELETE)."""

  # Доступ лише для авторизованих користувачів
  permission_classes = [permissions.IsAuthenticated]

  # Допоміжний метод знаходить позицію item_id виключно в кошику поточного request.user.
  # Завдяки цьому користувач А не зможе змінити або видалити позицію з кошика користувача Б (отримає 404).
  def _get_user_cart_item(self, user, item_id):
    cart = get_object_or_404(Cart, user=user)
    return get_object_or_404(CartItem, id=item_id, cart=cart)

  # Часткове оновлення позиції (наприклад, зміна кількості: {"quantity": 3})
  def patch(self, request, item_id):
    # Знаходимо позицію кошика поточного користувача
    item = self._get_user_cart_item(request.user, item_id)
    # Дістаємо нове значення quantity з тіла запиту
    quantity = request.data.get("quantity")

    # Перевіряємо, чи передано поле quantity взагалі
    if quantity is None:
      return Response(
          {"quantity": ["Це поле є обов'язковим."]},
          status=status.HTTP_400_BAD_REQUEST,
      )

    # Намагаємося привести отримане значення до цілого числа int;
    # якщо передали рядок типу "abc" або нечисловий тип — ловимо виняток і повертаємо 400
    try:
      quantity = int(quantity)
    except (TypeError, ValueError):
      return Response(
          {"quantity": ["Кількість має бути цілим числом."]},
          status=status.HTTP_400_BAD_REQUEST,
      )

    # Перевіряємо, щоб нова кількість була не меншою за 1 (для видалення є окремий DELETE-запит)
    if quantity < 1:
      return Response(
          {"quantity": ["Кількість товару має бути не меншою за 1."]},
          status=status.HTTP_400_BAD_REQUEST,
      )

    # Перевіряємо, чи вистачає товару на складі для заданої кількості
    if (
        getattr(item.product, "stock", None) is not None
        and quantity > item.product.stock
    ):
      return Response(
          {
              "detail": (
                  "Недостатньо товару на складі. Доступно:"
                  f" {item.product.stock} шт."
              )
          },
          status=status.HTTP_400_BAD_REQUEST,
      )

    # Записуємо нову кількість, зберігаємо позицію та оновлюємо updated_at кошика
    item.quantity = quantity
    item.save(update_fields=["quantity"])
    item.cart.save(update_fields=["updated_at"])

    # Повертаємо оновлений стан усього кошика
    return Response(CartSerializer(item.cart).data, status=status.HTTP_200_OK)

  # Видалення конкретної позиції з кошика
  def delete(self, request, item_id):
    # Знаходимо позицію, яка належить саме кошику поточного користувача
    item = self._get_user_cart_item(request.user, item_id)
    # Зберігаємо посилання на батьківський кошик до видалення позиції
    cart = item.cart
    # Видаляємо позицію CartItem з бази даних
    item.delete()
    # Фіксуємо час оновлення кошика
    cart.save(update_fields=["updated_at"])

    # Повертаємо актуальний кошик без видаленої позиції та з перерахованою сумою
    return Response(CartSerializer(cart).data, status=status.HTTP_200_OK)