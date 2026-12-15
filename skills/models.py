from django.db import models

# Create your models here.

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db.models import Q
from decimal import Decimal


class Category(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Skill(models.Model):
    DURATION_CHOICES = [
        (30, '30 minutes'),
        (45, '45 minutes'),
        (60, '60 minutes'),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='skills'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='skills'
    )

    title = models.CharField(max_length=150)

    description = models.TextField()

    cash_price_kes = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[
            MinValueValidator(Decimal('0.00'))
        ]
    )

    credit_price = models.PositiveIntegerField(default=0)

    duration_minutes = models.PositiveSmallIntegerField(
        choices=DURATION_CHOICES,
        default=60
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(cash_price_kes__gt=0) |
                    Q(credit_price__gt=0)
                ),
                name='skill_must_have_a_price'
            )
        ]
