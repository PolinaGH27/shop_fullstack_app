from django.contrib import admin

# Імпортуємо моделі кімнати чату та повідомлення з поточного додатка chat
from .models import ChatRoom, Message


# TabularInline дозволяє бачити та додавати повідомлення прямо на сторінці кімнати чату
class MessageInline(admin.TabularInline):
  model = Message
  # Не створює додаткових порожніх рядків за замовчуванням
  extra = 0


# Реєструємо модель ChatRoom в адмінці
@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
  # Колонки у списку чатів: ID кімнати, покупець, закріплений адмін, статус відкритості та час останньої активності
  list_display = ("id", "customer", "admin", "is_open", "updated_at")
  # Фільтр за тим, чи відкритий чат (is_open)
  list_filter = ("is_open",)
  # Виводимо всі повідомлення кімнати прямо всередині її картки
  inlines = [MessageInline]


# Окремо реєструємо модель Message для швидкого перегляду та фільтрації всіх повідомлень
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
  # Показуємо кімнату, відправника, текст повідомлення, статус прочитання та час відправлення
  list_display = ("room", "sender", "text", "is_read", "created_at")
  # Фільтри за статусом прочитання та датою створення
  list_filter = ("is_read", "created_at")