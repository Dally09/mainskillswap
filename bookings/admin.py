from django.contrib import admin

from .models import Booking, InstructorAvailability


@admin.register(InstructorAvailability)
class InstructorAvailabilityAdmin(admin.ModelAdmin):

    list_display = (
        'instructor',
        'weekday',
        'start_time',
        'end_time',
        'is_active'
    )

    list_filter = (
        'weekday',
        'is_active'
    )

    search_fields = (
        'instructor__username',
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'learner',
        'instructor',
        'skill',
        'scheduled_for',
        'status',
        'payment_method'
    )

    list_filter = (
        'status',
        'payment_method',
        'scheduled_for'
    )

    search_fields = (
        'learner__username',
        'instructor__username',
        'skill__title'
    )

    readonly_fields = (
        'created_at',
        'updated_at'
    )

    list_per_page = 20