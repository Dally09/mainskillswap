from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_records(sender, instance, created, **kwargs):
    if created and not kwargs.get('raw', False):
        from accounts.models import Profile
        from wallet.models import Wallet

        Profile.objects.get_or_create(
            user=instance
        )

        Wallet.objects.get_or_create(
            user=instance
        )
