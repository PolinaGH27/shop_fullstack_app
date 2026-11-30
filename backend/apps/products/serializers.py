# Імпортуємо модуль serializers з Django REST Framework (DRF).
# Серіалізатор виконує дві головні ролі:
# 1) перетворює Python-об'єкти моделей (Category, Product) у JSON для відправки на React;
# 2) приймає вхідний JSON від клієнта, перевіряє (валідує) дані й перетворює їх на об'єкт моделі для збереження в MySQL.
from rest_framework import serializers

# Імпортуємо наші моделі Category та Product з поточного додатка products
from .models import Category, Product


# ModelSerializer автоматично генерує поля та базову валідацію на основі вказаної моделі Django
class CategorySerializer(serializers.ModelSerializer):
    # Внутрішній клас Meta описує, з якою моделлю працює серіалізатор і які поля включати в API
    class Meta:
        model = Category
        # Список полів, які з'являтимуться у відповідях API та прийматимуться при створенні/оновленні
        fields = ["id", "name", "slug"]
        # Поле id генерується базою даних автоматично, тому клієнт не повинен змінювати його вручну
        read_only_fields = ["id"]


# Серіалізатор для товарів з різною логікою для читання (GET) і запису (POST / PUT / PATCH) категорії
class ProductSerializer(serializers.ModelSerializer):
    # При GET-запитах хочемо віддати фронтенду повний об'єкт категорії (id, name, slug),
    # щоб React одразу міг вивести назву категорії без додаткових запитів.
    # read_only=True означає, що це поле використовується лише для виводу даних у відповіді.
    category = CategorySerializer(read_only=True)

    # При POST / PUT / PATCH клієнту зручно передати просто ID категорії, наприклад: {"title": "...", "category_id": 2}.
    # PrimaryKeyRelatedField автоматично перевіряє, чи існує категорія з таким ID у таблиці Category.
    # source="category" вказує DRF записати знайдений об'єкт Category саме в атрибут product.category моделі.
    # write_only=True означає, що окреме поле category_id не повертатиметься у JSON-відповіді (там вже є category).
    # required=False та allow_null=True дозволяють створити товар без категорії або передати null.
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source="category",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Product
        # Усі поля, які братимуть участь у серіалізації/десеріалізації товару
        fields = [
            "id",
            "title",
            "description",
            "price",
            "stock",
            "is_active",
            "category",
            "category_id",
            "created_at",
            "updated_at",
        ]
        # Ці поля заповнює сама система/БД (id, created_at, updated_at), тому користувач не може їх перезаписати напряму
        read_only_fields = ["id", "created_at", "updated_at"]

    # Метод валідації конкретного поля: DRF автоматично викликає методи формату validate_<назва_поля>
    # під час перевірки вхідних даних (serializer.is_valid())
    def validate_price(self, value):
        # Перевіряємо, щоб ціна товару не була нульовою або від'ємною
        if value <= 0:
            # ValidationError поверне клієнту зрозумілу помилку зі статусом 400 Bad Request
            raise serializers.ValidationError("Ціна товару має бути більшою за нуль.")
        # Обов'язково повертаємо перевірене (або відформатоване) значення далі
        return value