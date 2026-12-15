from django.contrib import admin

# Register your models here.
from .models import Category, Skill

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'description'
    )

    search_fields = (
        'name',
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'owner',
        'category',
        'cash_price_kes',
        'credit_price',
        'duration_minutes',
        'is_active',
        'created_at'
    )

    list_filter = (
        'category',
        'is_active',
        'duration_minutes'
    )

    search_fields = (
        'title',
        'description',
        'owner__username'
    )

    list_per_page = 20
