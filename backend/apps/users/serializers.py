# Імпортуємо get_user_model — рекомендований у Django спосіб отримати активну модель користувача
# (нашу кастомну User), замість жорсткого імпорту з django.contrib.auth.models.
from django.contrib.auth import get_user_model

# Імпортуємо password_validation, щоб застосовувати стандартні правила складності паролів з settings.py
# (мінімальна довжина, несхожість на логін/email, не надто простий пароль тощо).
from django.contrib.auth.password_validation import validate_password

# Імпортуємо винятки Django та DRF для коректного повернення помилок валідації
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

# Отримуємо клас нашої кастомної моделі User
User = get_user_model()


# Серіалізатор для реєстрації нового покупця (POST /api/auth/register/)
class UserRegisterSerializer(serializers.ModelSerializer):
  # Окреме поле підтвердження пароля, яке використовується лише при реєстрації (write_only=True)
  # і не записується як окрема колонка в таблицю users_user.
  password = serializers.CharField(
      write_only=True,
      required=True,
      style={"input_type": "password"},
  )
  password_confirm = serializers.CharField(
      write_only=True,
      required=True,
      style={"input_type": "password"},
  )

  # Внутрішній клас Meta описує модель та поля, які приймає і повертає серіалізатор
  class Meta:
    model = User
    # Включаємо стандартні та корисні поля профілю; якщо у вашій моделі User є додаткові поля
    # (наприклад, phone або avatar), їх теж можна додати сюди за потреби.
    fields = [
        "id",
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "password",
        "password_confirm",
    ]
    # id та role доступні лише для читання у відповіді: клієнт не може передати role="admin" при реєстрації
    read_only_fields = ["id", "role"]

  # Перевірка того, що пароль і підтвердження пароля збігаються.
  # Метод validate(attrs) спрацьовує після перевірки окремих полів.
  def validate(self, attrs):
    if attrs["password"] != attrs["password_confirm"]:
      # Повертаємо помилку прив'язану до поля password_confirm (400 Bad Request)
      raise serializers.ValidationError(
          {"password_confirm": "Паролі не збігаються."}
      )

    # Формуємо тимчасовий екземпляр користувача (без збереження в БД), щоб валідатори пароля
    # могли перевірити, чи пароль не збігається з username, email або ім'ям користувача
    temp_user = User(
        username=attrs.get("username", ""),
        email=attrs.get("email", ""),
        first_name=attrs.get("first_name", ""),
        last_name=attrs.get("last_name", ""),
    )

    # Запускаємо всі валідатори паролів із AUTH_PASSWORD_VALIDATORS у settings.py
    try:
      validate_password(attrs["password"], user=temp_user)
    except DjangoValidationError as exc:
      # Перетворюємо помилку валідації Django на DRF ValidationError
      raise serializers.ValidationError({"password": list(exc.messages)})

    return attrs

  # Метод create() викликається при serializer.save(), коли створюється новий запис у базі даних
  def create(self, validated_data):
    # Прибираємо допоміжне поле password_confirm, оскільки у моделі User такої колонки немає
    validated_data.pop("password_confirm", None)
    # Дістаємо відкритий пароль, щоб захешувати його через create_user(), а не зберегти відкритим текстом
    raw_password = validated_data.pop("password")

    # Визначаємо роль звичайного покупця: якщо у моделі є константа ROLE_USER або Role.USER —
    # підставте відповідне значення (наприклад, "user"), гарантовано не даючи прав адміністратора.
    default_role = getattr(User, "ROLE_USER", "user")

    # Створюємо користувача через create_user(), який коректно хешує пароль (PBKDF2 / Argon2 тощо)
    # і зберігає запис у таблиці users_user у MySQL.
    user = User.objects.create_user(
        password=raw_password,
        role=default_role,
        **validated_data,
    )
    return user


# Серіалізатор для перегляду та оновлення профілю поточного користувача (GET / PATCH / PUT /api/auth/me/)
class UserProfileSerializer(serializers.ModelSerializer):
  class Meta:
    model = User
    # Поля профілю, які бачить користувач і частину яких може оновлювати
    fields = [
        "id",
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "date_joined",
    ]
    # Захищаємо системні поля та роль від самостійної зміни через профільний ендпоїнт.
    # Якщо хочете дозволити зміну username — приберіть його з read_only_fields.
    read_only_fields = ["id", "username", "role", "date_joined"]