from django.db import models

# Create your models here.
from django.conf import settings
from django.core.validators import MinValueValidator


class Wallet(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wallet'
    )

    balance = models.PositiveBigIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Wallet"


class CreditTransaction(models.Model):
    TRANSACTION_TYPES = [
        ('EARN', 'Credits Earned'),
        ('SPEND', 'Credits Spent'),
        ('REFUND', 'Credits Refunded'),
        ('ADJUSTMENT', 'Administrative Adjustment'),
    ]

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.PROTECT,
        related_name='transactions'
    )

    booking = models.ForeignKey(
        'bookings.Booking',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='credit_transactions'
    )

    transaction_type = models.CharField(
        max_length=15,
        choices=TRANSACTION_TYPES
    )

    amount = models.PositiveBigIntegerField(
        validators=[MinValueValidator(1)]
    )

    description = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.UniqueConstraint(
                fields=[
                    'wallet',
                    'booking',
                    'transaction_type'
                ],
                condition=models.Q(booking__isnull=False),
                name='unique_booking_credit_transaction'
            )
        ]

    def __str__(self):
        return f"{self.transaction_type}: {self.amount} credits"
