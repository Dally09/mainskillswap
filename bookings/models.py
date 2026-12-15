from django.db import models
from django.conf import settings
from django.db.models import Q, F


class InstructorAvailability(models.Model):
    WEEKDAYS = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]

    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='availability_windows'
    )

    weekday = models.PositiveSmallIntegerField(
        choices=WEEKDAYS
    )

    start_time = models.TimeField()

    end_time = models.TimeField()

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"{self.instructor.username} - "
            f"{self.get_weekday_display()} "
            f"({self.start_time} - {self.end_time})"
        )

    class Meta:
        ordering = [
            'weekday',
            'start_time'
        ]

        constraints = [

            models.CheckConstraint(
                condition=Q(end_time__gt=F('start_time')),
                name='availability_end_after_start'
            ),

            models.UniqueConstraint(
                fields=[
                    'instructor',
                    'weekday',
                    'start_time',
                    'end_time'
                ],
                name='unique_instructor_availability'
            ),

        ]


class Booking(models.Model):
    PAYMENT_CHOICES = [
        ('CASH', 'M-Pesa'),
        ('CREDITS', 'SkillSwap Credits'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('AWAITING_PAYMENT', 'Awaiting Payment'),
        ('CONFIRMED', 'Confirmed'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
    ]

    learner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='bookings_as_learner'
    )

    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='bookings_as_instructor'
    )

    skill = models.ForeignKey(
        'skills.Skill',
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    scheduled_for = models.DateTimeField()

    # Stores the end time for reliable overlap checking.
    # Nullable to accommodate bookings created before this field.
    ends_at = models.DateTimeField(
        null=True,
        blank=True
    )

    duration_minutes = models.PositiveSmallIntegerField(
        choices=[
            (30, '30 minutes'),
            (45, '45 minutes'),
            (60, '60 minutes'),
        ]
    )

    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_CHOICES
    )

    price_kes = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    credit_cost = models.PositiveIntegerField(
        default=0
    )

    instructor_credit_reward = models.PositiveIntegerField(
        default=0
    )

    learner_message = models.TextField(
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return (
            f"{self.learner.username} booked "
            f"{self.skill.title}"
        )

    class Meta:
        ordering = ['-created_at']

        constraints = [

            models.CheckConstraint(
                condition=~Q(
                    learner=F('instructor')
                ),
                name='learner_cannot_book_self'
            ),

            models.CheckConstraint(
                condition=(
                        Q(ends_at__isnull=True) |
                        Q(ends_at__gt=F('scheduled_for'))
                ),
                name='booking_end_after_start'
            ),

        ]

        indexes = [
            models.Index(
                fields=['instructor', 'scheduled_for', 'status']
            ),

            models.Index(
                fields=['learner', 'scheduled_for']
            ),
        ]
