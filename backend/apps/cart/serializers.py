# Імпортуємо модуль serializers з Django REST Framework (DRF).
# Він відповідає за конвертацію між моделями Django/Python та JSON-структурами для API,
# а також за перевірку (валідацію) вхідних даних від клієнта.
from rest_framework import serializers

# Імпортуємо модель Product з додатка products, щоб прив'язувати позиції кошика до реальних товарів
from apps.products.models import Product

# Імпортуємо ProductSerializer, щоб у відповіді кошика віддавати повну інформацію про товар
from apps.products.serializers import ProductSerializer

# Імпортуємо моделі Cart та CartItem з поточного додатка cart
from .models import Cart, CartItem


# Серіалізатор однієї позиції у кошику (наприклад, "2 шт. товару X")
class CartItemSerializer(serializers.ModelSerializer):
  # Поле product використовується для виводу даних (GET): read_only=True означає,
  # що при записі клієнт не передає повний об'єкт товару, а сервер сам підставляє його
  # та серіалізує у JSON за допомогою ProductSerializer.
  product = ProductSerializer(read_only=True)

  # Поле product_id використовується лише для запису (write_only=True): клієнт передає ID товару,
  # наприклад {"product_id": 5, "quantity": 2}.
  # PrimaryKeyRelatedField перевіряє, чи існує такий ID у queryset (тут — лише серед активних товарів).
  # source="product" вказує DRF записати знайдений об'єкт Product в атрибут item.product моделі.
  product_id = serializers.PrimaryKeyRelatedField(
      queryset=Product.objects.filter(is_active=True),
      source="product",
      write_only=True,
  )

  # DecimalField із read_only=True виводить обчислювану властивість subtotal (quantity * price)
  # з моделі CartItem у точному десятковому форматі без втрат точності, характерних для float.
  subtotal = serializers.DecimalField(
      max_digits=12, decimal_places=2, read_only=True
  )

  # Внутрішній клас Meta визначає базову модель та перелік полів для серіалізації
  class Meta:
    model = CartItem
    # Список усіх полів, які беруть участь у вхідному/вихідному форматі цього серіалізатора
    fields = [
        "id",
        "product",
        "product_id",
        "quantity",
        "subtotal",
    ]
    # Поля id та subtotal генеруються/обчислюються системою і не можуть бути змінені клієнтом напряму
    read_only_fields = ["id", "subtotal"]

  # Метод валідації конкретного поля quantity: DRF автоматично запускає validate_<field_name>
  # під час виклику serializer.is_valid().
  def validate_quantity(self, value):
    # Перевіряємо, щоб користувач не міг задати кількість 0 або від'ємне число
    if value < 1:
      # ValidationError перериває валідацію й формує відповідь 400 Bad Request із текстом помилки
      raise serializers.ValidationError(
          "Кількість товару має бути не меншою за 1."
      )
    # Повертаємо валідне значення, щоб DRF зберіг його у validated_data
    return value


# Окремий серіалізатор для перевірки вхідних даних при додаванні товару в кошик.
# Наслідується від базового serializers.Serializer (не ModelSerializer), бо це payload дії
# "додати товар у кількості N", а не пряме створення рядка CartItem без перевірки дублів у кошику.
class CartItemCreateUpdateSerializer(serializers.Serializer):
  # Очікуємо ID активного товару; source="product" одразу перетворить ID на об'єкт Product
  product_id = serializers.PrimaryKeyRelatedField(
      queryset=Product.objects.filter(is_active=True),
      source="product",
  )
  # Ціле число не менше 1; якщо клієнт не передав quantity, за замовчуванням підставиться 1
  quantity = serializers.IntegerField(min_value=1, default=1)

  # Загальний метод validate(self, attrs) викликається після перевірки кожного окремого поля.
  # Тут зручно робити перевірки, які залежать одразу від кількох полів або стану об'єкта.
  def validate(self, attrs):
    # Дістаємо провалідований об'єкт товару зі словника attrs
    product = attrs["product"]
    # Дістаємо запитану кількість товару
    quantity = attrs["quantity"]

    # Перевіряємо залишок на складі (stock), якщо він задано на моделі товару:
    # якщо користувач хоче додати більше штук, ніж є на складі, повертаємо помилку валідації.
    if getattr(product, "stock", None) is not None and quantity > product.stock:
      raise serializers.ValidationError(
          f"Недостатньо товару на складі. Доступно: {product.stock} шт."
      )

    # Повертаємо словник перевірених даних attrs
    return attrs


# Серіалізатор усього кошика користувача (його позиції, кількість одиниць, загальна сума)
class CartSerializer(serializers.ModelSerializer):
  # Вкладений список позицій кошика. У моделі CartItem на полі cart має бути related_name="items",
  # щоб obj.items повертав усі позиції цього кошика. many=True вказує, що позицій багато,
  # а read_only=True — що вони віддаються лише у відповіді.
  items = CartItemSerializer(many=True, read_only=True)

  # Загальна вартість усіх товарів у кошику, яка обчислюється на моделі Cart через @property total_price
  total_price = serializers.DecimalField(
      max_digits=12, decimal_places=2, read_only=True
  )

  # SerializerMethodField дозволяє додати кастомне обчислюване поле, якого немає напряму як колонки в БД.
  # DRF автоматично шукатиме метод з іменем get_<field_name>, тобто get_total_items(self, obj).
  total_items = serializers.SerializerMethodField()

  class Meta:
    model = Cart
    # Поля кошика, які повертатиме API у JSON
    fields = [
        "id",
        "user",
        "items",
        "total_items",
        "total_price",
        "updated_at",
    ]
    # Усі ці поля формуються на стороні сервера/БД, тому клієнт не може змінювати їх напряму
    read_only_fields = [
        "id",
        "user",
        "items",
        "total_items",
        "total_price",
        "updated_at",
    ]

  # Метод обчислення поля total_items: obj — це поточний екземпляр моделі Cart
  def get_total_items(self, obj):
    # Проходимо по всіх позиціях кошика (obj.items.all()) і підсумовуємо їхню кількість quantity
    return sum(item.quantity for item in obj.items.all())