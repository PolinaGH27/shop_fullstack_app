from django.db import models

# Create your models here.
from django.conf import settings
from django.db import models


# Модель кімнати / діалогу між покупцем та підтримкою/адміністратором
class ChatRoom(models.Model):
    # Покупець, який звернувся в чат
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,       # Якщо видалити покупця, видаляється його кімната чату
        related_name="support_rooms",  # Дозволяє отримати чати покупця: user.support_rooms.all()
        verbose_name="Покупець",
    )
    # Адміністратор, який веде діалог (може бути порожнім, поки чат ще ніхто не взяв у роботу)
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,     # Якщо видалити адміна, чат не зникне, а поле admin стане NULL
        null=True,
        blank=True,
        related_name="assigned_rooms", # Дозволяє отримати закріплені за адміном чати
        verbose_name="Адміністратор",
    )
    # Показує, чи відкритий діалог (False — якщо звернення закрите/вирішене)
    is_open = models.BooleanField(default=True, verbose_name="Активний чат")
    # Дата й час створення кімнати
    created_at = models.DateTimeField(auto_now_add=True)
    # Оновлюється при зміні кімнати (зручно оновлювати при кожному новому повідомленні)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Чат з підтримкою"
        verbose_name_plural = "Чати з підтримкою"
        # У списку чатів (особливо для адміна) спочатку будуть ті, де нещодавно була активність
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return f"Чат #{self.pk} — {self.customer}"


# Модель окремого повідомлення в межах кімнати чату
class Message(models.Model):
    # До якої кімнати належить повідомлення
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,  # При видаленні кімнати видаляються всі її повідомлення
        related_name="messages",   # Дозволяє отримати історію повідомлень: room.messages.all()
        verbose_name="Кімната",
    )
    # Хто написав повідомлення (покупець або адміністратор)
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages",
        verbose_name="Відправник",
    )
    # Текст повідомлення
    text = models.TextField(verbose_name="Повідомлення")
    # Статус прочитання (корисно для лічильника непрочитаних повідомлень на фронтенді)
    is_read = models.BooleanField(default=False, verbose_name="Прочитано")
    # Час відправлення повідомлення
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Повідомлення"
        verbose_name_plural = "Повідомлення"
        # Повідомлення в чаті мають іти хронологічно: від найстаріших зверху до найновіших унизу
        ordering = ["created_at"]

    def __str__(self) -> str:
        # Показує відправника та перші 30 символів тексту, щоб не перевантажувати відображення
        return f"{self.sender}: {self.text[:30]}"