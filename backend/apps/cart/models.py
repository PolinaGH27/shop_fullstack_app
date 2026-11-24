from django.db import models

# Create your models here.
# Імпортуємо Decimal, щоб коректно рахувати суми у гривнях/копійках без втрати точності
from decimal import Decimal
from django.conf import settings
from django.db import models
# Імпортуємо модель Product з додатка products, щоб пов'язати позицію кошика з товаром
from apps.products.models import Product


# Модель кошика покупця
class Cart(models.Model):
    # OneToOneField означає «один користувач — один кошик» (зв'язок 1 до 1)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,  # При видаленні користувача видаляється і його кошик
        related_name="cart",       # Дозволяє звернутися напряму: user.cart
        verbose_name="Користувач",
    )
    # Час останньої зміни вмісту кошика
    updated_at = models.DateTimeField(auto_now=True)

    # Обчислювана властивість для підрахунку загальної вартості всіх товарів у кошику
    @property
    def total_price(self) -> Decimal:
        # select_related("product") підтягує пов'язані товари одним SQL-запитом (захист від N+1 запитів)
        # sum(..., Decimal("0.00")) підсумовує вартість усіх позицій, починаючи з точного нуля Decimal
        return sum(
            (item.subtotal for item in self.items.select_related("product")),
            Decimal("0.00"),
        )

    def __str__(self) -> str:
        return f"Кошик: {self.user}"


# Модель окремої позиції всередині кошика (який товар і в якій кількості поклали)
class CartItem(models.Model):
    # До якого кошика належить ця позиція
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,  # Якщо видалити кошик, видаляться всі його позиції
        related_name="items",      # Дозволяє перебрати товари в кошику: cart.items.all()
        verbose_name="Кошик",
    )
    # Який саме товар додано
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,  # Якщо товар видалено з каталогу, прибирається позиція з кошика
        related_name="cart_items",
        verbose_name="Товар",
    )
    # Кількість одиниць цього товару в кошику (мінімум 1)
    quantity = models.PositiveIntegerField(default=1, verbose_name="Кількість")

    class Meta:
        # Обмеження на рівні бази даних: в одному кошику не може бути двох окремих рядків для одного товару
        constraints = [
            models.UniqueConstraint(fields=["cart", "product"], name="unique_product_in_cart")
        ]

    # Властивість для підрахунку вартості конкретної позиції (ціна товару * кількість)
    @property
    def subtotal(self) -> Decimal:
        return self.product.price * self.quantity

    def __str__(self) -> str:
        return f"{self.product.title} x {self.quantity}"