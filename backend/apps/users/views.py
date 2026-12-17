from django.shortcuts import render

# Create your views here.
# Імпортуємо get_user_model для роботи з моделлю користувача
from django.contrib.auth import get_user_model

# Імпортуємо класи прав доступу, HTTP-статуси, базовий APIView та Response для повернення JSON
from rest_framework import permissions, status, views
from rest_framework.response import Response

# Імпортуємо серіалізатори реєстрації та профілю
from .serializers import UserProfileSerializer, UserRegisterSerializer

User = get_user_model()


# В'юха реєстрації нового покупця: POST /api/auth/register/
class RegisterView(views.APIView):
  """Реєстрація нового користувача з роллю звичайного покупця."""

  # Дозволяємо звертатися до реєстрації всім (навіть неавторизованим гостям без JWT-токена)
  permission_classes = [permissions.AllowAny]

  # Обробник POST-запиту: приймає username, email, password, password_confirm (та опційно ім'я/прізвище)
  def post(self, request):
    # Передаємо вхідні дані запиту у серіалізатор реєстрації
    serializer = UserRegisterSerializer(data=request.data)
    # Перевіряємо поля, збіг паролів та правила складності пароля; при помилці поверне 400 Bad Request
    serializer.is_valid(raise_exception=True)

    # Викликає UserRegisterSerializer.create() та зберігає нового користувача в базі MySQL
    user = serializer.save()

    # Повертаємо дані створеного акаунта (без пароля, оскільки він write_only) зі статусом 201 Created
    return Response(
        UserRegisterSerializer(user).data,
        status=status.HTTP_201_CREATED,
    )


# В'юха для перегляду та оновлення профілю поточного авторизованого користувача:
# GET /api/auth/me/ — отримати свій профіль
# PATCH /api/auth/me/ — частково оновити поля профілю (наприклад, email, first_name, last_name)
# PUT /api/auth/me/ — оновити дані профілю
class UserProfileView(views.APIView):
  """Перегляд (GET) та оновлення (PATCH / PUT) профілю поточного користувача."""

  # Тільки автентифікований користувач (з валідним Bearer JWT-токеном) може працювати зі своїм профілем
  permission_classes = [permissions.IsAuthenticated]

  # Обробник GET-запиту: повертає дані поточного користувача з request.user
  def get(self, request):
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)

  # Обробник PATCH-запиту: часткове оновлення (partial=True дозволяє передати лише частину полів,
  # наприклад лише {"first_name": "Олена"}, не передаючи email чи last_name)
  def patch(self, request):
    serializer = UserProfileSerializer(
        instance=request.user,
        data=request.data,
        partial=True,
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_200_OK)

  # Обробник PUT-запиту: оновлення даних профілю за тим самим серіалізатором
  def put(self, request):
    serializer = UserProfileSerializer(
        instance=request.user,
        data=request.data,
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data, status=status.HTTP_200_OK)