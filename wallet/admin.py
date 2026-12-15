from django.contrib import admin

# Register your models here.
from .models import Wallet, CreditTransaction

admin.site.register(Wallet)
admin.site.register(CreditTransaction)