from django.shortcuts import render

# Create your views here.
# get_object_or_404 шукає запис у базі даних за вказаними умовами і, якщо запису немає,
# автоматично викидає Http404, що у DRF перетворюється на відповідь 404 Not Found.
from django.shortcuts import get_object_or_404
# Імпортуємо permissions (класи контролю доступу) та viewsets (готові набори обробників CRUD-операцій) з DRF
from rest_framework import permissions, viewsets, status, views

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from rest_framework.response import Response
from .models import Category, Comment, Product
from .serializers import CategorySerializer, CommentSerializer, ProductSerializer


# Створюємо власний клас дозволу (Permission), наслідуючи permissions.BasePermission.
# Його логіка: переглядати каталог можуть усі, а створювати, редагувати чи видаляти — лише адміністратори.
class IsAdminOrReadOnly(permissions.BasePermission):
    """Дозволяє читання (GET, HEAD, OPTIONS) усім, а зміну даних — лише адмінам."""

    # Метод has_permission викликається DRF перед виконанням дій над в'юхою (список, створення, оновлення, видалення)
    def has_permission(self, request, view):
        # SAFE_METHODS — це безпечні методи, які не змінюють стан даних: GET, HEAD, OPTIONS.
        # Якщо це запит на читання — дозволяємо доступ будь-кому (навіть без авторизації).
        if request.method in permissions.SAFE_METHODS:
            return True

        # Для всіх інших методів (POST, PUT, PATCH, DELETE) дістаємо поточного користувача із запиту
        user = request.user

        # Якщо користувач не увійшов у систему (AnonymousUser) — одразу забороняємо зміну даних (401/403)
        if not user or not user.is_authenticated:
            return False

        # Перевіряємо, чи є користувач адміном магазину за нашою властивістю is_shop_admin або стандартним прапором is_staff.
        # getattr(..., False) безпечно повертає False, якщо раптом використається інша модель користувача без is_shop_admin.
        return bool(getattr(user, "is_shop_admin", False) or user.is_staff)


# ModelViewSet автоматично реалізує стандартні CRUD-дії:
# - list() -> GET /api/categories/ (список усіх категорій)
# - retrieve() -> GET /api/categories/<lookup>/ (одна категорія)
# - create() -> POST /api/categories/ (створення категорії)
# - update() / partial_update() -> PUT / PATCH /api/categories/<lookup>/ (оновлення)
# - destroy() -> DELETE /api/categories/<lookup>/ (видалення)
class CategoryViewSet(viewsets.ModelViewSet):
    # Базовий набір записів з бази даних, відсортований за назвою категорії в алфавітному порядку
    queryset = Category.objects.all().order_by("name")
    # Яким серіалізатором перетворювати дані категорії
    serializer_class = CategorySerializer
    # Підключаємо наш кастомний клас прав доступу
    permission_classes = [IsAdminOrReadOnly]
    # За замовчуванням DRF шукає окремий об'єкт по 'pk' (ID).
    # Вказавши lookup_field = "slug", ми кажемо шукати категорію за її слагом у URL (наприклад, /api/categories/electronics/).
    lookup_field = "slug"


# ViewSet для товарів інтернет-магазину
class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]

    # Замість статичного атрибута queryset перевизначаємо метод get_queryset(),
    # щоб динамічно формувати SQL-запит залежно від ролі користувача та query-параметрів в URL
    def get_queryset(self):
        # select_related("category") робить SQL JOIN із таблицею категорій одним запитом,
        # щоб при серіалізації кожного товару Django не робив окремий запит у БД за категорією (захист від N+1).
        queryset = Product.objects.select_related("category").all()

        # Перевіряємо, чи поточний запит робить адміністратор
        user = self.request.user
        is_admin = bool(
            user
            and user.is_authenticated
            and (getattr(user, "is_shop_admin", False) or user.is_staff)
        )

        # Звичайним покупцям і гостям показуємо лише активні товари (is_active=True),
        # приховані/архівні товари (is_active=False) бачить тільки адміністратор
        if not is_admin:
            queryset = queryset.filter(is_active=True)

        # Перевіряємо, чи передано в URL параметр фільтрації за слагом категорії, наприклад: /api/products/?category=phones
        category_slug = self.request.query_params.get("category")
        if category_slug:
            # Фільтруємо товари через зв'язок ForeignKey: product -> category -> slug
            queryset = queryset.filter(category__slug=category_slug)

        # Додатково підтримуємо фільтрацію за числовим ID категорії: /api/products/?category_id=3
        category_id = self.request.query_params.get("category_id")
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # Повертаємо сформований QuerySet (він «лінивий» і виконається в MySQL лише коли знадобляться дані)
        return queryset

# В'юха для отримання списку коментарів конкретного товару (GET) та додавання нового (POST):
# маршрут виглядатиме як /api/products/<product_id>/comments/
class ProductCommentListCreateView(views.APIView):
  """GET: список коментарів до товару; POST: створення нового коментаря від авторизованого юзера."""

  # get_permissions() дозволяє задати різні права залежно від HTTP-методу поточного запиту:
  # переглядати коментарі (GET) можуть усі (AllowAny), а залишати коментарі (POST) — лише авторизовані (IsAuthenticated).
  def get_permissions(self):
    if self.request.method == "POST":
      return [permissions.IsAuthenticated()]
    return [permissions.AllowAny()]

  # Обробник GET-запиту: приймає request та product_id (захоплене число з URL)
  def get(self, request, product_id):
    # Перевіряємо, чи існує товар із таким id; якщо ні — одразу повернемо 404 Not Found
    product = get_object_or_404(Product, id=product_id)

    # Фільтруємо коментарі саме для цього товару (product=product),
    # select_related("author") підтягує дані автора одним SQL JOIN без N+1 запитів,
    # а order_by("-created_at") виводить найсвіжіші коментарі спочатку (приберіть "-", якщо потрібні від старих до нових).
    comments = (
        Comment.objects.filter(product=product)
        .select_related("author")
        .order_by("-created_at")
    )

    # Перетворюємо QuerySet з кількох коментарів у список JSON-об'єктів (обов'язково вказуємо many=True)
    serializer = CommentSerializer(comments, many=True)
    # Повертаємо дані з HTTP-статусом 200 OK
    return Response(serializer.data, status=status.HTTP_200_OK)

  # Обробник POST-запиту: створює новий коментар до товару product_id від поточного користувача request.user
  def post(self, request, product_id):
    # Знаходимо цільовий товар; якщо його не існує — повертаємо 404
    product = get_object_or_404(Product, id=product_id)

    # Передаємо вхідні дані (наприклад, {"text": "Чудовий товар", "rating": 5}) у серіалізатор
    serializer = CommentSerializer(data=request.data)
    # Перевіряємо валідність даних; при помилці raise_exception=True автоматично поверне 400 Bad Request
    serializer.is_valid(raise_exception=True)

    # Зберігаємо новий об'єкт Comment у БД, явно передаючи product (з URL) та author (авторизованого користувача).
    # Саме тому ці поля були у read_only_fields — ми підставляємо їх тут безпечно на сервері.
    serializer.save(product=product, author=request.user)

    # Повертаємо створений коментар (вже з id, author_username та created_at) зі статусом 201 Created
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# В'юха для роботи з конкретним коментарем товару:
# маршрут виглядатиме як /api/products/<product_id>/comments/<comment_id>/
class ProductCommentDetailView(views.APIView):
  """DELETE: видалення коментаря автором або адміністратором."""

  # Тільки автентифікований користувач може звертатися до видалення коментаря
  permission_classes = [permissions.IsAuthenticated]

  # Обробник DELETE-запиту: приймає request, product_id та comment_id з URL
  def delete(self, request, product_id, comment_id):
    # Шукаємо коментар з id=comment_id, який належить саме товару product_id
    # (це не дасть видалити коментар від іншого товару, навіть якщо вказати чужий product_id в URL)
    comment = get_object_or_404(
        Comment, id=comment_id, product_id=product_id
    )

    # Дістаємо поточного користувача з запиту
    user = request.user
    # Перевіряємо, чи має користувач права адміністратора (кастомна властивість is_shop_admin або стандартний is_staff)
    is_admin = bool(getattr(user, "is_shop_admin", False) or user.is_staff)

    # Якщо користувач НЕ є автором цього коментаря і НЕ є адміністратором — забороняємо видалення
    if comment.author != user and not is_admin:
      # Повертаємо 403 Forbidden (автентифікований, але недостатньо прав над цим ресурсом)
      return Response(
          {"detail": "Ви можете видаляти лише власні коментарі."},
          status=status.HTTP_403_FORBIDDEN,
      )

    # Видаляємо запис коментаря з таблиці products_comment у MySQL
    comment.delete()
    # При успішному видаленні за стандартом REST повертаємо порожню відповідь зі статусом 204 No Content
    return Response(status=status.HTTP_204_NO_CONTENT)